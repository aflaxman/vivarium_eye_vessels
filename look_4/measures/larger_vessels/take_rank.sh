#!/bin/bash
# take_rank.sh NUMBER RUN_ID : keep a ranking as read, score it
C=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look; D=$C/as_read/rank_test_$1_as_read_$(date -u +%Y%m%dt%H%M%Sz); mkdir "$D" && cp /root/.claude/projects/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/subagents/workflows/$2/journal.jsonl "$D/" && chmod 444 "$D/journal.jsonl" && echo "$D" | sed 's/.*as_read\///' && sha256sum "$D/journal.jsonl" | cut -c1-64
/opt/vev/bin/python -I -B $C/tiles/score_rank.py "$D/journal.jsonl" $C/tiles/rank_$1/key/key.json | cut -c1-${3:-260}
