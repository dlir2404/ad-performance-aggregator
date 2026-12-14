#!/usr/bin/env bash
# Runs the aggregator several times and records wall time and peak memory.
# Usage: scripts/benchmark.sh <input.csv> [runs] [log file]
# Can be run from any directory; the log path is relative to the repository root.
set -euo pipefail

usage="usage: scripts/benchmark.sh <input.csv> [runs] [log file]"
input="${1:?$usage}"
runs="${2:-3}"
log="${3:-benchmarks/benchmark.log}"

if [[ ! -f "$input" ]]; then
  echo "error: input file not found: $input" >&2
  exit 1
fi
input="$(cd "$(dirname "$input")" && pwd)/$(basename "$input")"
cd "$(dirname "$0")/.."

output_dir="$(mktemp -d)"
trap 'rm -rf "$output_dir"' EXIT

case "$(uname -s)" in
  Darwin) time_flag="-l" ;;  # reports "maximum resident set size" in bytes
  *) time_flag="-v" ;;       # GNU time: "Maximum resident set size (kbytes)"
esac

mkdir -p "$(dirname "$log")"
{
  echo "date:    $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  cpu="$(sysctl -n machdep.cpu.brand_string 2>/dev/null || grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
  echo "machine: $(uname -sm), $cpu"
  echo "python:  $(python3 --version)"
  echo "input:   $(basename "$input"), $(wc -c < "$input" | tr -d ' ') bytes"
  for run in $(seq 1 "$runs"); do
    echo
    echo "--- run $run of $runs ---"
    if ! result="$(/usr/bin/time "$time_flag" python3 aggregator.py --input "$input" --output "$output_dir" 2>&1)"; then
      echo "$result"
      echo "error: run $run failed" >&2
      exit 1
    fi
    # Missing lines (e.g. a different time(1) output format) must not stop the benchmark.
    grep -E "Processed|warning|real|maximum resident set size|Maximum resident set size|Elapsed" <<< "$result" || true
  done
} | tee "$log"
