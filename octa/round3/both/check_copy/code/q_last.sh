#!/bin/bash
# last queue: order G on the three eyes in which F breaks (my counters), and the search for the constructed case on a third eye (the fresh one)
. $(dirname $0)/qlib.sh
G='{"bed0_order": "first", "bed0_in_graph": "may_go"}'
probe G_6803_3 501 6803 0 0 3 "$G"; a4 G_6803_3; drop G_6803_3
probe G_6928_m4 502 6928 0.5 0 4 "$G"; a4 G_6928_m4; drop G_6928_m4
probe S_7122_6 503 7122 0 0 6 '{}'
( flock $C/rec/.lock timeout 600 $C/py.sh $C/code/cc_search2.py $C/nets/S_7122_6 0.1 2.4 > $C/rec/search2_A_7122_6.jsonl 2>> $C/rec/search.err )
( flock $C/rec/.lock timeout 600 $C/py.sh $C/code/cc_search.py $C/nets/S_7122_6 0.2 1.2 > $C/rec/search_A_7122_6.jsonl 2>> $C/rec/search.err )
drop S_7122_6
probe G_6701_6 504 6701 0 0 6 "$G"; a4 G_6701_6; drop G_6701_6
echo "q_last done $(date -u +%H:%M:%S)" >> $C/rec/build.out
