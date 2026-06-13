#!/usr/bin/env python3
"""Create a cDNA_Cupcake sample config and optionally run chain_samples.py."""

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


LOG = logging.getLogger("chain_samples_config")


def load_yaml(path: Path) -> dict[str, Any]:
    if yaml is None:
        raise RuntimeError("Missing Python dependency: PyYAML. Install it with your environment or `pip install pyyaml`.")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError(f"YAML must be a mapping: {path}")
    return data


def find_one(directory: Path, pattern: str, label: str) -> str:
    matches = sorted(path for path in directory.glob(pattern) if path.is_file())
    if not matches:
        raise FileNotFoundError(f"Could not find {label} matching {pattern} in {directory}")
    return matches[0].name


def create_sample_config(samples: list[dict[str, Any]], output_path: Path) -> Path:
    if not samples:
        raise ValueError("No samples were provided.")

    first_dir = Path(samples[0]["path"]).expanduser()
    group_name = find_one(first_dir, "*.group.txt", "collapsed group file")
    gff_name = find_one(first_dir, "*.gff", "collapsed GFF file")
    count_name = find_one(first_dir, "*.abundance.txt", "collapsed abundance file")
    fastq_matches = sorted(path for path in first_dir.glob("*.fastq") if path.is_file())

    lines: list[str] = []
    for sample in samples:
        name = str(sample["name"])
        sample_dir = Path(sample["path"]).expanduser()
        if not sample_dir.exists():
            raise FileNotFoundError(f"Sample directory does not exist for {name}: {sample_dir}")
        for pattern, label in [
            (group_name, "collapsed group file"),
            (gff_name, "collapsed GFF file"),
            (count_name, "collapsed abundance file"),
        ]:
            if not (sample_dir / pattern).exists():
                raise FileNotFoundError(f"Missing {label} for {name}: {sample_dir / pattern}")
        lines.append(f"SAMPLE={name};{sample_dir}")

    lines.extend(
        [
            f"GROUP_FILENAME={group_name}",
            f"GFF_FILENAME={gff_name}",
            f"COUNT_FILENAME={count_name}",
        ]
    )
    if fastq_matches:
        lines.append(f"FASTQ_FILENAME={fastq_matches[0].name}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    LOG.info("Created sample config: %s", output_path)
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare cDNA_Cupcake chain_samples.py config.")
    parser.add_argument("--samples-config", required=True, type=Path, help="YAML file with sample names and paths.")
    parser.add_argument("--output-config", default="sample.config", type=Path, help="Output sample.config path.")
    parser.add_argument("--run-chain", action="store_true", help="Run chain_samples.py after writing the config.")
    parser.add_argument("--chain-mode", default="count_fl", help="chain_samples.py mode.")
    parser.add_argument("--extra-arg", action="append", default=["--dun-merge-5-shorter"], help="Extra chain_samples.py argument.")
    parser.add_argument("--dry-run", action="store_true", help="Print chain command without running it.")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    data = load_yaml(args.samples_config)
    sample_config = create_sample_config(data.get("samples", []), args.output_config)

    if args.run_chain:
        if shutil.which("chain_samples.py") is None:
            raise FileNotFoundError("Required tool not found on PATH: chain_samples.py")
        command = ["chain_samples.py", str(sample_config), args.chain_mode, *args.extra_arg]
        LOG.info("Command: %s", " ".join(command))
        if not args.dry_run:
            subprocess.run(command, check=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        LOG.error("%s", exc)
        raise SystemExit(1)
