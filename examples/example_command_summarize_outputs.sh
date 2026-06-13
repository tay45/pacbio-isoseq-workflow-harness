#!/usr/bin/env bash
set -euo pipefail

python scripts/summarize_outputs.py \
  --output-dir /path/to/project/isoseq_results \
  --hashes

