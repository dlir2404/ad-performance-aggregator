#!/usr/bin/env bash
# Runs the aggregator several times and records wall time and peak memory.
# Usage: scripts/benchmark.sh <input.csv> [runs] [log file]
set -euo pipefail

input="${1:?usage: scripts/benchmark.sh <input.csv> [runs] [log file]}"
runs="${2:-3}"
log="${3:-benchmarks/benchmark.log}"
output_dir="$(mktemp -d)"
trap 'rm -rf "$output_dir"' EXIT

case "$(uname -s)" in
  Darwin) time_flag="-l" ;;  # reports "maximum resident set size" in bytes
  *) time_flag="-v" ;;       # GNU time: "Maximum resident set size (kbytes)"
esac

mkdir -p "$(dirname "$log")"
{
  echo "date:    $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "machine: $(uname -sm), $(sysctl -n machdep.cpu.brand_string 2>/dev/null || grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
  echo "python:  $(python3 --version)"
  echo "input:   $(basename "$input"), $(wc -c < "$input" | tr -d ' ') bytes"
  for run in $(seq 1 "$runs"); do
    echo
    echo "--- run $run of $runs ---"
    /usr/bin/time "$time_flag" python3 aggregator.py --input "$input" --output "$output_dir" 2>&1 \
      | grep -E "Processed|warning|error|real|maximum resident set size|Maximum resident set size|Elapsed"
  done
} | tee "$log"
