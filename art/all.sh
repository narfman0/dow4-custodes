#!/bin/bash
# all.sh <model>... : full builds one after the other; 16 threads, 6 while somebody uses the machine, waits while a game runs
cd "$(dirname "$0")"
for m in "$@"; do
  while pgrep -fi 'DawnOfWar4\.exe|steamapps/common/.*\.exe' >/dev/null; do sleep 30; done
  echo "== $m $(date +%T)"; THREADS=$([ "$(awk '{print int($1)}' /proc/loadavg)" -gt 14 ] && echo 6 || echo 16) bash b.sh fit_human.py -- $m | grep -E "cut|done|MISSING|Err|line"
done; echo ALL_DONE
