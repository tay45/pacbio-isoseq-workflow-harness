#!/usr/bin/env python3
"""Create an output manifest and run-review checklist for a completed harness run."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


EXPECTED_PATTERNS = [
    ("segmented_bam", "segmented.consensusreadset.bam"),
    ("lima_bam", "*.lima.bam"),
    ("refined_flnc_bam", "*.lima.refine.bam"),
    ("clustered_bam", "*.lima.refine.cluster2.bam"),
    ("mapped_bam", "*.mapped.bam"),
    ("mapping_report", "mapping_stats.report.json"),
    ("collapsed_gff", "*.collapse_isoforms.gff"),
    ("collapsed_sorted_gff", "*.collapse_isoforms.sorted.gff"),
    ("flnc_count", "*.flnc_count.txt"),
    ("pigeon_classification", "isoseq_classify_classification.txt"),
    ("pigeon_filtered_classification", "isoseq_classify_classification.filtered_lite_classification.txt"),
    ("pigeon_saturation", "isoseq_saturation.txt"),
    ("sqanti3_classification", "*_classification.txt"),
    ("sqanti3_corrected_gtf", "*_corrected.gtf"),
    ("sqanti3_report", "*.html"),
    ("log", "*.log"),
]


REVIEW_ITEMS = [
    "Confirm input HiFi BAM and reference files match the intended project.",
    "Review dependency_check.tsv if a preflight check was run.",
    "Review lima output and removed-read logs for primer/barcode behavior.",
    "Review isoseq refine summary for FLNC yield.",
    "Review clustering output and transcript counts.",
    "Review mapping_stats.report.json for mapping rate and alignment quality.",
    "Review collapsed isoform count and abundance distribution.",
    "Review Pigeon classification and filtered classification outputs.",
    "Review SQANTI3 FSM/ISM/NIC/NNC categories if SQANTI3 was run.",
    "Document any parameter changes from the example configuration.",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_files(output_dir: Path, include_hashes: bool) -> list[dict[str, str | int]]:
    seen: set[Path] = set()
    records: list[dict[str, str | int]] = []
    for label, pattern in EXPECTED_PATTERNS:
        for path in sorted(output_dir.glob(pattern)):
            if not path.is_file() or path in seen:
                continue
            seen.add(path)
            record: dict[str, str | int] = {
                "label": label,
                "path": str(path.relative_to(output_dir)),
                "size_bytes": path.stat().st_size,
            }
            if include_hashes:
                record["sha256"] = sha256(path)
            records.append(record)
    for path in sorted(output_dir.rglob("*")):
        if path.is_file() and path not in seen:
            record = {
                "label": "other",
                "path": str(path.relative_to(output_dir)),
                "size_bytes": path.stat().st_size,
            }
            if include_hashes:
                record["sha256"] = sha256(path)
            records.append(record)
    return records


def write_manifest(records: list[dict[str, str | int]], output_path: Path) -> None:
    columns = ["label", "path", "size_bytes", "sha256"]
    lines = ["\t".join(columns)]
    for record in records:
        lines.append("\t".join(str(record.get(column, "")) for column in columns))
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_review_checklist(output_path: Path) -> None:
    lines = [
        "# Run Review Checklist",
        "",
        "Use this checklist as a research-use review aid. It does not provide diagnostic, clinical, treatment, or patient-care interpretation.",
        "",
    ]
    lines.extend(f"- [ ] {item}" for item in REVIEW_ITEMS)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarize harness outputs for review and handoff.")
    parser.add_argument("--output-dir", required=True, type=Path, help="Completed run output directory.")
    parser.add_argument("--manifest", type=Path, help="Output manifest TSV path.")
    parser.add_argument("--summary-json", type=Path, help="Output summary JSON path.")
    parser.add_argument("--review-checklist", type=Path, help="Output review checklist Markdown path.")
    parser.add_argument("--hashes", action="store_true", help="Include SHA-256 hashes in manifest and summary.")
    args = parser.parse_args()

    output_dir = args.output_dir.expanduser().resolve()
    if not output_dir.exists() or not output_dir.is_dir():
        raise SystemExit(f"Output directory does not exist: {output_dir}")

    manifest = args.manifest or output_dir / "output_manifest.tsv"
    summary_json = args.summary_json or output_dir / "run_summary.json"
    review_checklist = args.review_checklist or output_dir / "run_review_checklist.md"

    records = collect_files(output_dir, args.hashes)
    write_manifest(records, manifest)
    write_review_checklist(review_checklist)

    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "output_dir": str(output_dir),
        "file_count": len(records),
        "files": records,
    }
    summary_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {manifest}")
    print(f"Wrote {summary_json}")
    print(f"Wrote {review_checklist}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
