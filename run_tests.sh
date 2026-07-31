#!/usr/bin/env bash
set -e

# Run pytest
if command -v pytest >/dev/null 2>&1; then
  pytest "$@"
else
  echo "pytest not found. Install dependencies: pip install pytest"
  exit 1
fi
