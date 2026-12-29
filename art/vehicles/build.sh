#!/bin/bash
# build.sh [model]...: runs on 9900x in ~/.cache/custodes/veh (copy this folder there); all four take about 5 minutes. Result in veh/, copy to ../out by hand.
cd "$(dirname "$0")"; export THREADS=${THREADS:-5}
for m in ${@:-praetor caladius pallas coronus}; do
    if ps -eo args | grep -q '[D]awnOfWar4.exe'; then echo "game is running, stopped before $m"; exit 9; fi
    bash b.sh vehicle.py -- $m | grep -vE baked
done
