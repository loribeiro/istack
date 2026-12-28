#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/../.."
(cd .opus-runs/abc && shasum -a 256 -c SHA256SUMS >/dev/null)
python3 -Bu experiments/pstack/paired.py --live --candidate --budget 15
