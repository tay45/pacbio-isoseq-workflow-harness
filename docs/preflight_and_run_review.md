# Preflight And Run Review

This page describes optional public-facing helper scripts that improve reproducibility and reviewability without changing the scientific workflow.

## Dependency Preflight

Run a dependency check before launching the analysis:

```bash
python scripts/check_dependencies.py \
  --output-dir /path/to/project/preflight \
  --include-skera \
  --include-sqanti3 \
  --include-chain
```

For conventional Iso-Seq runs without Kinnex splitting, SQANTI3, or chaining, omit the optional flags.

Outputs:

- `dependency_check.tsv`
- `dependency_check.json`

These reports capture command availability and best-effort version information for review.

## Output Manifest

After a run completes, generate a manifest and checklist:

```bash
python scripts/summarize_outputs.py \
  --output-dir /path/to/project/isoseq_results \
  --hashes
```

Outputs:

- `output_manifest.tsv`
- `run_summary.json`
- `run_review_checklist.md`

The optional `--hashes` flag records SHA-256 hashes, which can help with reproducibility and handoff.

## Analysis Behavior

These helpers do not alter analysis results. They only inspect tools or summarize files already produced by the workflow.

