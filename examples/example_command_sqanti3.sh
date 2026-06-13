#!/usr/bin/env bash
set -euo pipefail

python scripts/run_sqanti3.py \
  --config configs/config.example.yaml \
  --output-dir /path/to/project/sqanti3_results \
  --threads 8

