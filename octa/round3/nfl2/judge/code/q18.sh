#!/bin/bash
# Q18: the PROBE of the text taken apart: only the order of the ears through a node as 1.10 item 3 words it (probe_text3); the tie's
# lumen against a join stays the code's. Do the two disc fields still have the delivered bytes?
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q18.log
bld probe_text3 603 6001 4.5 6001_disc45 --centre 4.379850336481855 0.5168442525091866
bld probe_text3 604 6002 4.5 6002_disc45 --centre 4.583872236645949 0.6728996794113589
bld probe_text3 605 6005 6.0 6005_fovea6
drop probe_text3/6001_disc45 probe_text3/6002_disc45 probe_text3/6005_fovea6
echo "$(date -u +%H:%M:%S) Q18 done" >> $LOG
