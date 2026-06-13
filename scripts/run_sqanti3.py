#!/usr/bin/env python3
"""Run SQANTI3 QC, optional ML filtering, optional rescue, and optional chaining."""

from __future__ import annotations

import argparse
import logging
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ModuleNotFoundError:
    yaml = None


LOG = logging.getLogger("run_sqanti3")


def load_yaml(path: Path) -> dict[str, Any]:
    if yaml is None:
        raise RuntimeError("Missing Python dependency: PyYAML. Install it with your environment or `pip install pyyaml`.")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Configuration must be a YAML mapping: {path}")
    return data


def setup_logging(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[logging.FileHandler(output_dir / "run_sqanti3.log"), logging.StreamHandler(sys.stdout)],
    )


def require_tool(tool: str) -> None:
    if shutil.which(tool) is None:
        raise FileNotFoundError(f"Required tool not found on PATH: {tool}")


def require_file(path: Path, label: str) -> None:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Missing {label}: {path}")


def optional_file(value: Any, label: str) -> Path | None:
    if value in [None, "", False]:
        return None
    path = Path(str(value)).expanduser()
    require_file(path, label)
    return path


def run_command(command: list[str], description: str, dry_run: bool, resume_output: Path | None = None) -> None:
    if resume_output and resume_output.exists() and resume_output.stat().st_size > 0:
        LOG.info("Skipping %s; expected output already exists.", description)
        return
    LOG.info("*** %s ***", description)
    LOG.info("Command: %s", " ".join(str(part) for part in command))
    if dry_run:
        return
    result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    if result.stdout:
        LOG.info(result.stdout.rstrip())
    if result.returncode != 0:
        raise RuntimeError(f"{description} failed with exit code {result.returncode}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run SQANTI3 QC and optional post-processing.")
    parser.add_argument("--config", required=True, type=Path, help="Path to config YAML.")
    parser.add_argument("--output-dir", type=Path, help="Override SQANTI3 output directory.")
    parser.add_argument("--threads", type=int, help="Override SQANTI3 CPU count.")
    parser.add_argument("--dry-run", action="store_true", help="Print commands without running them.")
    parser.add_argument("--resume", action="store_true", help="Skip steps with expected outputs present.")
    args = parser.parse_args()

    config = load_yaml(args.config)
    sqanti = config.get("sqanti3", {})
    chain = config.get("chain", {})
    project = config.get("project", {})
    output_dir = args.output_dir or Path(project.get("output_dir", "results")) / "sqanti3"
    output_dir = output_dir.expanduser().resolve()
    setup_logging(output_dir)

    if not bool(sqanti.get("run_sqanti3", True)):
        LOG.info("SQANTI3 is disabled by configuration.")
        return 0

    threads = args.threads or int(project.get("threads", 1))
    out_name = str(sqanti.get("out_name", "sqanti3"))
    input_gtf = Path(str(sqanti["input_gtf"])).expanduser()
    abundance = Path(str(sqanti["abundance"])).expanduser()

    if bool(chain.get("run_chain", False)):
        samples_config = Path(str(chain["samples_config"])).expanduser()
        require_file(samples_config, "samples config YAML")
        sample_config = output_dir / str(chain.get("output_config", "sample.config"))
        chain_command = [
            sys.executable,
            str(Path(__file__).with_name("chain_samples_config.py")),
            "--samples-config",
            str(samples_config),
            "--output-config",
            str(sample_config),
            "--run-chain",
            "--chain-mode",
            str(chain.get("chain_mode", "count_fl")),
        ]
        for extra in chain.get("extra_args", ["--dun-merge-5-shorter"]):
            chain_command.extend(["--extra-arg", str(extra)])
        if args.dry_run:
            chain_command.append("--dry-run")
        run_command(chain_command, "cDNA_Cupcake chain_samples.py", args.dry_run)
        chained_gtf = Path("all_samples.chained.gff")
        chained_abundance = Path("all_samples.chained_count.txt")
        if not args.dry_run:
            require_file(chained_gtf, "chained GFF")
            require_file(chained_abundance, "chained abundance")
        input_gtf = chained_gtf
        abundance = chained_abundance

    require_file(input_gtf, "SQANTI3 input GTF/GFF")
    require_file(abundance, "SQANTI3 abundance file")
    ref_gtf = optional_file(sqanti.get("ref_gtf"), "reference GTF")
    ref_genome = optional_file(sqanti.get("ref_genome"), "reference genome FASTA")
    tappas = optional_file(sqanti.get("tappAS"), "tappAS GFF3")
    if ref_gtf is None or ref_genome is None:
        raise ValueError("sqanti3.ref_gtf and sqanti3.ref_genome are required.")

    require_tool("sqanti3_qc.py")
    qc_command = [
        "sqanti3_qc.py",
        str(input_gtf),
        str(ref_gtf),
        str(ref_genome),
        "-o",
        out_name,
        "-d",
        str(output_dir),
        "-fl",
        str(abundance),
        "--cpus",
        str(threads),
        "-n",
        str(sqanti.get("chunks", 1)),
        "--genename",
        "--isoAnnotLite",
        "--report",
        "both",
    ]
    if tappas:
        qc_command.extend(["--gff3", str(tappas)])
    for key, flag, label in [
        ("cage_peak", "--CAGE_peak", "CAGE peak BED"),
        ("polya_peak", "--polyA_peak", "polyA peak BED"),
        ("polya_motif", "--polyA_motif_list", "polyA motif list"),
        ("coverage", "-c", "coverage file"),
        ("short_reads", "--short_reads", "short-read FOFN"),
    ]:
        value = optional_file(sqanti.get(key), label)
        if value:
            qc_command.extend([flag, str(value)])

    classification = output_dir / f"{out_name}_classification.txt"
    run_command(qc_command, "SQANTI3 QC", args.dry_run, classification if args.resume else None)

    if bool(sqanti.get("run_ml_filter", False)):
        require_tool("sqanti3_filter.py")
        ml_command = [
            "sqanti3_filter.py",
            "ml",
            str(classification),
            "--isoAnnotGFF3",
            str(output_dir / f"{out_name}.gff3"),
            "--gtf",
            str(output_dir / f"{out_name}_corrected.gtf"),
            "--faa",
            str(output_dir / f"{out_name}_corrected.faa"),
            "-o",
            f"{out_name}_ML",
            "-d",
            str(output_dir),
        ]
        option_map = [
            ("percent_training", "-t"),
            ("tp", "-p"),
            ("tn", "-n"),
            ("threshold", "-j"),
            ("remove_columns", "-r"),
            ("intrapriming", "-i"),
            ("max_class_size", "-z"),
        ]
        for key, flag in option_map:
            value = sqanti.get(key)
            if value not in [None, "", False]:
                ml_command.extend([flag, str(value)])
        if bool(sqanti.get("force_fsm_in", False)):
            ml_command.extend(["-f", "True"])
        if bool(sqanti.get("filter_mono_exonic", False)):
            ml_command.append("-e")
        if bool(sqanti.get("intermediate_files", False)):
            ml_command.append("--intermediate_files")
        run_command(ml_command, "SQANTI3 ML filter", args.dry_run)

    if bool(sqanti.get("run_rescue", False)):
        require_tool("sqanti3_rescue.py")
        ref_classif = optional_file(sqanti.get("ref_classif"), "reference classification")
        randomforest = optional_file(sqanti.get("randomforest"), "RandomForest model")
        if ref_classif is None:
            raise ValueError("sqanti3.ref_classif is required when rescue is enabled.")
        rescue_command = [
            "sqanti3_rescue.py",
            "ml",
            str(output_dir / f"{out_name}_ML_MLresult_classification.txt"),
            "--isoforms",
            str(output_dir / f"{out_name}_corrected.fasta"),
            "--gtf",
            str(output_dir / f"{out_name}_ML.filtered.gtf"),
            "-g",
            str(ref_gtf),
            "-f",
            str(ref_genome),
            "-k",
            str(ref_classif),
            "-o",
            f"{out_name}_rescue",
            "-d",
            str(output_dir),
        ]
        if sqanti.get("rescue_mono_exonic"):
            rescue_command.extend(["-e", str(sqanti["rescue_mono_exonic"])])
        if sqanti.get("mode"):
            rescue_command.extend(["--mode", str(sqanti["mode"])])
        if randomforest:
            rescue_command.extend(["-r", str(randomforest)])
        if sqanti.get("threshold") not in [None, ""]:
            rescue_command.extend(["-j", str(sqanti["threshold"])])
        run_command(rescue_command, "SQANTI3 rescue", args.dry_run)

    LOG.info("SQANTI3 workflow completed. Output directory: %s", output_dir)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        LOG.error("%s", exc)
        raise SystemExit(1)
