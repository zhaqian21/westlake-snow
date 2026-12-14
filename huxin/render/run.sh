#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
cd "$(dirname "$0")"
bl=${BLENDER:-./tools/blender-4.5.6-linux-x64/blender}
if [[ ! -x "$bl" ]]; then bl=$(command -v blender); fi
lanes=${LANES:-1}
if ! [[ "$lanes" =~ ^[1-9][0-9]*$ ]] || ((lanes>12)); then echo 'Use 1 to 12 lanes'; exit 3; fi
nt=${THREADS:-$(( $(nproc) / lanes ))}
if ((nt<1)); then nt=1; fi
if ((lanes<1||lanes>12)); then echo 'Invalid lane count'; exit 3; fi
mkdir -p logs
stamp=$(date -u +%Y%m%d-%H%M%S)-$$
echo "START $(date -u) lanes=$lanes threads=$nt batch=$stamp"
if command -v nvidia-smi >/dev/null; then
 nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,memory.total,power.draw --format=csv,noheader,nounits -l 2 > "logs/load-$stamp.csv" &
 meter=$!
 trap 'kill "$meter" 2>/dev/null || true' EXIT
fi
pids=()
for ((i=0;i<lanes;i++)); do
 "$bl" -b --factory-startup Film.blend -t "$nt" --python-exit-code 3 -P frames.py -- --lanes "$lanes" --lane "$i" "$@" >"logs/$stamp-$i.log" 2>&1 &
 pids+=($!)
done
fail=0
for pid in "${pids[@]}"; do
 if ! wait "$pid"; then fail=1; fi
done
for ((i=0;i<lanes;i++)); do tail -n 5 "logs/$stamp-$i.log"; done
if ((fail)); then echo FAILED; exit 1; fi
echo "END $(date -u)"

