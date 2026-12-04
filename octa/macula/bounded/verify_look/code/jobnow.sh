#!/bin/bash
# code/jobnow.sh NAME 'command ...'   -> a job that the runner takes NEXT (its name sorts before the waiting ones)
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_look
stamp=$(date -u +%H%M%S)
tmp=$V/work/jobs/.${stamp}_$1.tmp
printf 'cd %s\n%s\n' "$V" "$2" > $tmp
mv $tmp $V/work/jobs/0000_${stamp}_$1.sh
echo "queued next: 0000_${stamp}_$1.sh"
