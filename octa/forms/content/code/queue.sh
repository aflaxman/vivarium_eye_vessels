#!/bin/bash
# The queue of stage 3: one job after the other (one computation at a time).
cd "$(dirname "$0")"
while kill -0 17900 2>/dev/null; do sleep 2; done
./run.sh run_regions.py truths > ../out/run_regions_truths.log 2>&1
./run.sh thin.py test > ../out/test_thin.log 2>&1
./run.sh run_networks.py 1 > ../out/run_networks_1.log 2>&1
./run.sh run_regions.py extra > ../out/run_regions_extra.log 2>&1
./run.sh run_networks.py 2 > ../out/run_networks_2.log 2>&1
./run.sh run_networks.py 3 eyes=6001,6002 > ../out/run_networks_3.log 2>&1
touch ../out/queue.done
