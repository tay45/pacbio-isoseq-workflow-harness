#!/usr/bin/env python3
"""Run a configurable PacBio Iso-Seq / Kinnex Iso-Seq workflow."""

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


LOG = logging.getLogger("run_isoseq")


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
    log_path = output_dir / "run_isoseq.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[logging.FileHandler(log_path), logging.StreamHandler(sys.stdout)],
    )


def require_tool(tool: str) -> None:
    if shutil.which(tool) is None:
        raise FileNotFoundError(
            f"Required tool not found on PATH: {tool}. Load modules, activate an environment, "
            "or install the tool before running this harness."
        )


def require_file(path: Path, label: str) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Missing {label}: {path}")
    if not path.is_file():
        raise FileNotFoundError(f"{label} is not a file: {path}")


def expected(path: Path, resume: bool) -> bool:
    return resume and path.exists() and path.stat().st_size > 0


def run_command(
    command: list[str],
    description: str,
    expected_outputs: list[Path] | None = None,
    dry_run: bool = False,
    resume: bool = False,
    cwd: Path | None = None,
) -> None:
    expected_outputs = expected_outputs or []
    if expected_outputs and all(expected(path, resume) for path in expected_outputs):
        LOG.info("Skipping %s; expected output already exists.", description)
        return

    LOG.info("*** %s ***", description)
    LOG.info("Command: %s", " ".join(str(part) for part in command))
    if dry_run:
        return

    result = subprocess.run(
        command,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.stdout:
        LOG.info(result.stdout.rstrip())
    if result.returncode != 0:
        raise RuntimeError(f"{description} failed with exit code {result.returncode}")

    for output in expected_outputs:
        if not output.exists():
            raise FileNotFoundError(f"{description} did not create expected output: {output}")


def first_existing(patterns: list[str], directory: Path, exclude: set[str] | None = None) -> Path | None:
    exclude = exclude or set()
    for pattern in patterns:
        for candidate in sorted(directory.glob(pattern)):
            if candidate.name not in exclude and candidate.is_file():
                return candidate
    return None


def rename_lima_output(output_dir: Path, target: Path, dry_run: bool, resume: bool) -> None:
    if expected(target, resume):
        LOG.info("Skipping lima output rename; %s already exists.", target.name)
        return
    source = first_existing(["isoseq.*.bam"], output_dir, {"isoseq.unbarcoded.bam", target.name})
    if source is None:
        raise FileNotFoundError(
            "No barcoded lima BAM was found. Check lima logs and primer/barcode configuration."
        )
    source_pbi = Path(f"{source}.pbi")
    target_pbi = Path(f"{target}.pbi")
    LOG.info("Renaming lima output %s to %s", source.name, target.name)
    if dry_run:
        return
    source.replace(target)
    if source_pbi.exists():
        source_pbi.replace(target_pbi)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run PacBio Iso-Seq / Kinnex Iso-Seq processing.")
    parser.add_argument("--config", required=True, type=Path, help="Path to config YAML.")
    parser.add_argument("--output-dir", type=Path, help="Override output directory from config.")
    parser.add_argument("--threads", type=int, help="Override thread count from config.")
    parser.add_argument("--dry-run", action="store_true", help="Print commands without running them.")
    parser.add_argument("--resume", action="store_true", help="Skip steps with expected outputs present.")
    args = parser.parse_args()

    config = load_yaml(args.config)
    project = config.get("project", {})
    inputs = config.get("inputs", {})
    isoseq = config.get("isoseq", {})
    pigeon = config.get("pigeon", {})

    output_dir = args.output_dir or Path(project.get("output_dir", "isoseq_results"))
    output_dir = output_dir.expanduser().resolve()
    threads = args.threads or int(project.get("threads", 8))
    setup_logging(output_dir)

    hifi_bam = Path(inputs["hifi_bam"]).expanduser()
    cdna_primers = Path(inputs["cdna_primers"]).expanduser()
    reference_fasta = Path(inputs["reference_fasta"]).expanduser()
    annotation_gtf = Path(inputs["annotation_gtf"]).expanduser()
    fragment_adapters = Path(inputs.get("fragment_adapters", "")).expanduser()

    for label, path in [
        ("HiFi BAM", hifi_bam),
        ("cDNA primers FASTA", cdna_primers),
        ("reference FASTA", reference_fasta),
        ("annotation GTF", annotation_gtf),
    ]:
        require_file(path, label)

    run_skera = bool(isoseq.get("run_skera_split", False))
    if run_skera:
        require_file(fragment_adapters, "fragment adapter FASTA")

    required_tools = ["lima", "isoseq", "bam2fasta", "pbmm2"]
    if run_skera:
        required_tools.append("skera")
    if any(bool(pigeon.get(flag, True)) for flag in ["run_prepare", "run_classify", "run_filter", "run_report"]):
        required_tools.append("pigeon")
    for tool in required_tools:
        require_tool(tool)

    prefix = str(isoseq.get("output_prefix", "isoseq"))
    segmented_bam = output_dir / "segmented.consensusreadset.bam"
    lima_prefix = output_dir / f"{prefix}.bam"
    lima_bam = output_dir / f"{prefix}.lima.bam"
    refined_bam = output_dir / f"{prefix}.lima.refine.bam"
    cluster_bam = output_dir / f"{prefix}.lima.refine.cluster2.bam"
    fasta_prefix = output_dir / f"{prefix}.lima.refine.cluster2"
    mapped_bam = output_dir / f"{prefix}.lima.refine.cluster2.mapped.bam"
    collapse_gff = output_dir / f"{prefix}.lima.refine.cluster2.mapped.collapse_isoforms.gff"
    sorted_gff = output_dir / f"{prefix}.lima.refine.cluster2.mapped.collapse_isoforms.sorted.gff"
    sorted_gtf_candidates = [
        annotation_gtf.with_suffix(".sorted.gtf"),
        output_dir / annotation_gtf.with_suffix(".sorted.gtf").name,
    ]
    flnc_count = output_dir / f"{prefix}.lima.refine.cluster2.mapped.collapse_isoforms.flnc_count.txt"
    classification = output_dir / "isoseq_classify_classification.txt"
    filtered_classification = output_dir / "isoseq_classify_classification.filtered_lite_classification.txt"
    saturation = output_dir / "isoseq_saturation.txt"

    if run_skera:
        run_command(
            [
                "skera",
                "split",
                "--log-level",
                "INFO",
                "--log-file",
                "skera.log",
                "--alarms",
                "alarms.json",
                "-j",
                str(threads),
                str(hifi_bam),
                str(fragment_adapters),
                str(segmented_bam),
            ],
            "skera split",
            [segmented_bam],
            args.dry_run,
            args.resume,
            output_dir,
        )
        demux_input = segmented_bam
    else:
        demux_input = hifi_bam
        LOG.info("Skipping skera split; using HiFi BAM directly.")

    run_command(
        [
            "lima",
            "-j",
            str(threads),
            "--log-level",
            "INFO",
            "--log-file",
            "lima-isoseq.log",
            "--isoseq",
            "--peek-guess",
            "--ignore-biosamples",
            "--overwrite-biosample-names",
            "--alarms",
            "alarms.json",
            "--dump-removed",
            str(demux_input),
            str(cdna_primers),
            str(lima_prefix),
        ],
        "lima demultiplexing",
        [],
        args.dry_run,
        args.resume,
        output_dir,
    )
    rename_lima_output(output_dir, lima_bam, args.dry_run, args.resume)

    refine_cmd = [
        "isoseq",
        "refine",
        "--log-level",
        "INFO",
        "-j",
        str(threads),
        "--alarms",
        "alarms.json",
    ]
    if bool(isoseq.get("require_polya", True)):
        refine_cmd.append("--require-polya")
    refine_cmd.extend(
        [
            str(lima_bam),
            str(cdna_primers),
            str(refined_bam),
            str(output_dir / "lima.refine.filter_summary.json"),
            str(output_dir / "lima.refine.report.csv"),
        ]
    )
    run_command(refine_cmd, "isoseq refine", [refined_bam], args.dry_run, args.resume, output_dir)

    run_command(
        [
            "isoseq",
            "cluster2",
            "--alarms",
            "alarms.json",
            "--log-level",
            "INFO",
            "--log-file",
            "isoseq_cluster2.log",
            "-j",
            str(threads),
            str(refined_bam),
            str(cluster_bam),
        ],
        "isoseq cluster2",
        [cluster_bam],
        args.dry_run,
        args.resume,
        output_dir,
    )

    run_command(
        [
            "bam2fasta",
            "--num-threads",
            str(threads),
            "--alarms",
            "alarms.json",
            "--allow-exceptions-passthrough",
            "--with-biosample-prefix",
            "-u",
            "--output",
            str(fasta_prefix),
            str(cluster_bam),
        ],
        "bam2fasta",
        [],
        args.dry_run,
        args.resume,
        output_dir,
    )

    run_command(
        [
            "pbmm2",
            "align",
            str(reference_fasta),
            str(cluster_bam),
            str(mapped_bam),
            "--sort",
            "--min-gap-comp-id-perc",
            str(isoseq.get("min_gap_comp_id_perc", 95.0)),
            "--min-length",
            str(isoseq.get("min_length", 50)),
            "--sample",
            "",
            "--report-json",
            str(output_dir / "mapping_stats.report.json"),
            "--preset",
            "ISOSEQ",
            "-j",
            str(threads),
            "--log-level",
            "DEBUG",
            "--log-file",
            "pbmm2.log",
            "--alarms",
            "alarms.json",
        ],
        "pbmm2 align",
        [mapped_bam],
        args.dry_run,
        args.resume,
        output_dir,
    )

    collapse_cmd = [
        "isoseq",
        "collapse",
        "--log-level",
        "INFO",
        "--alarms",
        "alarms.json",
        "-j",
        str(threads),
    ]
    if bool(isoseq.get("do_not_collapse_extra_5_exons", True)):
        collapse_cmd.append("--do-not-collapse-extra-5exons")
    collapse_cmd.extend(
        [
            "--min-aln-coverage",
            str(isoseq.get("min_aln_coverage", 0.99)),
            "--min-aln-identity",
            str(isoseq.get("min_aln_identity", 0.95)),
            "--max-fuzzy-junction",
            str(isoseq.get("max_fuzzy_junction", 5)),
            str(mapped_bam),
            str(collapse_gff),
        ]
    )
    run_command(collapse_cmd, "isoseq collapse", [collapse_gff], args.dry_run, args.resume, output_dir)

    if bool(pigeon.get("run_prepare", True)):
        run_command(
            ["pigeon", "prepare", "--log-level", "INFO", "--log-file", "pigeon_prepare.log", str(collapse_gff), str(annotation_gtf), str(reference_fasta)],
            "pigeon prepare",
            [],
            args.dry_run,
            args.resume,
            output_dir,
        )

    if bool(pigeon.get("run_classify", True)):
        sorted_gtf = next((path for path in sorted_gtf_candidates if path.exists()), sorted_gtf_candidates[0])
        if not args.dry_run:
            if not sorted_gff.exists():
                raise FileNotFoundError(f"Expected sorted GFF after pigeon prepare: {sorted_gff}")
            if not sorted_gtf.exists():
                candidates = ", ".join(str(path) for path in sorted_gtf_candidates)
                raise FileNotFoundError(f"Expected sorted GTF after pigeon prepare. Checked: {candidates}")
        run_command(
            [
                "pigeon",
                "classify",
                "--log-level",
                "INFO",
                "--log-file",
                "pigeon-classify.log",
                "-j",
                str(threads),
                "--out-dir",
                str(output_dir),
                "--out-prefix",
                "isoseq_classify",
                "--flnc",
                str(flnc_count),
                str(sorted_gff),
                str(sorted_gtf),
                str(reference_fasta),
            ],
            "pigeon classify",
            [classification],
            args.dry_run,
            args.resume,
            output_dir,
        )

    if bool(pigeon.get("run_filter", True)):
        run_command(
            [
                "pigeon",
                "filter",
                "--log-level",
                "INFO",
                "--log-file",
                "pigeon-filter.log",
                "--isoforms",
                str(sorted_gff),
                str(classification),
            ],
            "pigeon filter",
            [filtered_classification],
            args.dry_run,
            args.resume,
            output_dir,
        )

    if bool(pigeon.get("run_report", True)):
        run_command(
            [
                "pigeon",
                "report",
                "--log-level",
                "INFO",
                "--log-file",
                "pigeon-report.log",
                str(filtered_classification),
                str(saturation),
            ],
            "pigeon report",
            [],
            args.dry_run,
            args.resume,
            output_dir,
        )

    LOG.info("Pipeline completed successfully. Output directory: %s", output_dir)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        LOG.error("%s", exc)
        raise SystemExit(1)
