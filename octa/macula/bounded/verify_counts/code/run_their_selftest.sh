#!/bin/bash
# a COPY of the colleague's self-test and measure.py (work/theirs_code), run with my copy of the colleague's engine;
# it reads the colleague's work/measure and the check's files and writes nothing
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts/work/theirs_code
export PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts/eng/bounded/src:/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit
exec nice -n 15 /opt/vev/bin/python selftest.py
