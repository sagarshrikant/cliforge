#!/bin/sh
# INFRASTRUCTURE test of scripts/check_trace.py (no trace link).
# usage: run_case.sh CASE_DIR EXPECTED_EXIT PATTERN
set -u
case_dir=$1
want=$2
pattern=$3
here=$(cd "$(dirname "$0")" && pwd)

out=$(python3 "$here/../../scripts/check_trace.py" "$case_dir/needs.json" "$case_dir/tests" 2>&1)
got=$?

if [ "$got" -ne "$want" ]; then
    echo "expected exit $want, got $got"
    echo "$out"
    exit 1
fi
if ! echo "$out" | grep -q -- "$pattern"; then
    echo "pattern '$pattern' not found in output:"
    echo "$out"
    exit 1
fi
