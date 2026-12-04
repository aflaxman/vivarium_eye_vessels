#!/bin/bash
# check_copy: one compute at a time: every command of mine goes through this lock, as the queue's steps do
exec flock /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/check_copy/rec/.lock bash -c "ulimit -v 4000000; $*"
