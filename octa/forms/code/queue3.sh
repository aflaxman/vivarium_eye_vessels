#!/bin/bash
cd "$(dirname "$0")"
while [ ! -f ../out/queue2.done ]; do sleep 5; done
./run.sh edge_check.py > ../out/edge_check.log 2>&1
echo done > ../out/queue3.done
