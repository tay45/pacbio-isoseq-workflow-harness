#!/usr/bin/env python3
"""Check command availability and capture best-effort version information."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


TOOL_CHECKS = {
    "skera": [["skera", "--version"], ["skera", "--help"]],
    "lima": [["lima", "--version"], ["lima", "--help"]],
    "isoseq": [["isoseq", "--version"], ["isoseq", "--help"]],
    "bam2fasta": [["bam2fasta", "--version"], ["bam2fasta", "--help"]],
    "pbmm2": [["pbmm2", "--version"], ["pbmm2", "--help"]],
    "pigeon": [["pigeon", "--version"], ["pigeon", "--help"]],
    "samtools": [["samtools", "--version"], ["samtools", "--help"]],
    "sqanti3_qc.py": [["sqanti3_qc.py", "--help"]],
    "sqanti3_filter.py": [["sqanti3_filter.py", "--help"]],
    "sqanti3_rescue.py": [["sqanti3_rescue.py", "--help"]],
    "chain_samples.py": [["chain_samples.py", "--help"]],
}


DEFAULT_REQUIRED = [
    "lima",
    "isoseq",
    "bam2fasta",
    "pbmm2",
    "pigeon",
]


def capture_version(commands: list[list[str]]) -> str:
    for command in commands:
        try:
            result = subprocess.run(
                command,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
                timeout=15,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        output = (result.stdout or "").strip().splitlines()
        if output:
            return output[0][:300]
    return "available; version not detected"


def check_tool(tool: str) -> dict[str, str | bool]:
    executable = shutil.which(tool)
    if executable is None:
        return {"tool": tool, "available": False, "path": "", "version": ""}
    version = capture_version(TOOL_CHECKS.get(tool, [[tool, "--version"]]))
    return {"tool": tool, "available": True, "path": executable, "version": version}


def write_outputs(results: list[dict[str, str | bool]], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "results": results,
    }
    (output_dir / "dependency_check.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    lines = ["tool\tavailable\tpath\tversion"]
    for item in results:
        lines.append(
            f"{item['tool']}\t{item['available']}\t{item['path']}\t{str(item['version']).replace(chr(9), ' ')}"
        )
    (output_dir / "dependency_check.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check dependencies for the PacBio Iso-Seq harness.")
    parser.add_argument("--output-dir", type=Path, default=Path("dependency_check"), help="Directory for reports.")
    parser.add_argument("--include-sqanti3", action="store_true", help="Include SQANTI3 tools in required checks.")
    parser.add_argument("--include-chain", action="store_true", help="Include cDNA_Cupcake chain_samples.py in required checks.")
    parser.add_argument("--include-skera", action="store_true", help="Include skera in required checks for Kinnex runs.")
    parser.add_argument("--all", action="store_true", help="Check all known tools.")
    args = parser.parse_args()

    required = list(DEFAULT_REQUIRED)
    if args.include_skera:
        required.append("skera")
    if args.include_sqanti3:
        required.extend(["sqanti3_qc.py", "sqanti3_filter.py", "sqanti3_rescue.py"])
    if args.include_chain:
        required.append("chain_samples.py")
    tools = sorted(TOOL_CHECKS) if args.all else required

    results = [check_tool(tool) for tool in tools]
    write_outputs(results, args.output_dir)

    missing = [str(item["tool"]) for item in results if not item["available"]]
    for item in results:
        status = "OK" if item["available"] else "MISSING"
        print(f"{status}\t{item['tool']}\t{item['version']}")
    if missing:
        print(f"Missing required tools: {', '.join(missing)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

