#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
cd "$(dirname "$0")"
bl=${BLENDER:-./tools/blender-4.5.6-linux-x64/blender}
if [ ! -x "$bl" ]; then bl=$(command -v blender); fi
lanes=${LANES:-4}
nt=$(( $(nproc) / lanes ))
if [ "$nt" -lt 1 ]; then nt=1; fi
mkdir -p logs frames
stamp=$(date -u +%Y%m%d-%H%M%S)
echo "START $(date -u)  lanes=$lanes  cpu threads/worker=$nt  batch=$stamp"
if command -v nvidia-smi >/dev/null; then
  nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,power.draw --format=csv,noheader,nounits -l 2 > "logs/load-$stamp.csv" &
  meter=$!
  trap 'kill "$meter" 2>/dev/null || true' EXIT
fi
pids=()
for ((i=0;i<lanes;i++)); do
 "$bl" -b WestLake.blend -t "$nt" --python-exit-code 3 -P render.py -- --lanes "$lanes" --index "$i" "$@" > "logs/$stamp-$i.log" 2>&1 &
 pids+=($!)
done
fail=0
for pid in "${pids[@]}"; do
 if ! wait "$pid"; then fail=1; fi
done
if [ "$fail" -eq 1 ]; then echo 'Render failed, inspect the lane logs.'; exit 1; fi
echo "END $(date -u)"
