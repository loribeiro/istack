#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/../.."
report="$(mktemp ../istack-eval.XXXXXXXX)"
echo "Resultados locais em $PWD/$report"
python3 -Bu experiments/pstack/evaluate_local.py --live | tee "$report"
