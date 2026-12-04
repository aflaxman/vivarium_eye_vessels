#!/bin/bash
# The fifth queue: after the fourth is done, the networks under a floor without growth.
cd "$(dirname "$0")"
while [ ! -f ../out/queue.done ]; do sleep 2; done
./run.sh run_networks.py 4 "instruments=D17 fitted|I1 fitted" > ../out/run_networks_4.log 2>&1
touch ../out/queue5.done
