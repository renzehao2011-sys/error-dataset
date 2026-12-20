#!/bin/sh
# Documentation gate: entry format, severity, IDs, and index sync.
set -e
cd "$(dirname "$0")"
python3 tools/lint_errors.py
