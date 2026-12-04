#!/bin/bash
# COPIES of the colleague's grow.py and measure.py as they now stand (work/theirs/code; paths changed to write
# into work/theirs), on one development eye: do they give the colleague's stored records of that eye?
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts/work/theirs/code
export PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts/eng/bounded/src:/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit
nice -n 15 /opt/vev/bin/python grow.py $1 U S S0 Bm B0 Bs && nice -n 15 /opt/vev/bin/python measure.py $1 U S S0 Bm B0 Bs
