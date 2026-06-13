#!/usr/bin/env bash
set -euo pipefail

python scripts/run_isoseq.py \
  --config configs/config.example.yaml \
  --output-dir /path/to/project/isoseq_results \
  --threads 8

