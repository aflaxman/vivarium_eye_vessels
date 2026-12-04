#!/bin/bash
# The third queue of stage 3: the networks first, then the extras of the regions; one job after the other.
cd "$(dirname "$0")"
./run.sh run_networks.py 1 > ../out/run_networks_1.log 2>&1
./run.sh run_networks.py 2 > ../out/run_networks_2.log 2>&1
./run.sh run_regions.py extra > ../out/run_regions_extra.log 2>&1
./run.sh run_networks.py 3 eyes=6001,6002 > ../out/run_networks_3.log 2>&1
touch ../out/queue.done
