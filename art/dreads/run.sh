#!/bin/bash
# run.sh <script.py> <args>...: sync this folder to the build machine ($KITHOST), wait while a game runs, run in ~/.cache/custodes/dread, fetch pictures
H=${KITHOST:?ssh name of the build machine}; R=.cache/custodes/dread; L=~/.cache/dow4-build/custodes/dread; mkdir -p $L
ssh $H "mkdir -p $R/out"; rsync -a --exclude __pycache__ "$(dirname "$(readlink -f "$0")")"/ $H:$R/
ssh $H "cd $R; while ps -eo args | grep -q '[D]awnOfWar4.exe'; do echo waiting for the game; sleep 60; done; uptime | sed 's/.*load/load/'; THREADS=${THREADS:-5} BOX='$BOX' STEP='$STEP' SPAN='$SPAN' CZ='$CZ' COLS='$COLS' KITS='$KITS' bash b.sh $1 -- ${*:2}"
rsync -a --include '*.png' --exclude '*' $H:$R/out/ $L/
