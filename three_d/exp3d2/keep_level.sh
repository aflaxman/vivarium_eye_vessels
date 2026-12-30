#!/bin/bash
# Holds the share of the machine that the trainings get at the level in runs/level (nice of their sessions, 0 to 19), looked at every 30 s.
cd "$(dirname "$0")"
while pgrep -f "code/net.py train" > /dev/null; do
  for p in $(pgrep -f "code/net.py train"); do cat runs/level > /proc/$p/autogroup 2>/dev/null; done
  sleep 30
done
