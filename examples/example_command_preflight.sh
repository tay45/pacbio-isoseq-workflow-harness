#!/usr/bin/env bash
set -euo pipefail

python scripts/check_dependencies.py \
  --output-dir /path/to/project/preflight \
  --include-skera \
  --include-sqanti3 \
  --include-chain

