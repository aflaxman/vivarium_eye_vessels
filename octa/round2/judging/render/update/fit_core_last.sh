#!/bin/bash
# The last cells of the joint fit (PLEX Elite, one pair, one constant below) and the choice made again for the
# other two devices under the rule for the pairs (no cell to compute).
cd "$(dirname "$0")"
WAIT_MINUTES=1 ./run.sh fit_core_plex_3mm fit_core.py plex_3mm pairs=1 b=0.34 cv=0.30
WAIT_MINUTES=1 ./run.sh fit_core_triton_3mm fit_core.py triton_3mm b=0.40 cv=0.41
WAIT_MINUTES=1 ./run.sh fit_core_angiovue_3mm fit_core.py angiovue_3mm b=0.14 cv=0.60
