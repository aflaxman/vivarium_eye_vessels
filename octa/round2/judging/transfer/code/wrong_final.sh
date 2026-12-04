#!/bin/bash
# What the networks get wrong, for the best and the worst inner set and the best set's twin with the other label.
# To be run through run_alone.sh (the queue held by PAUSE), because rescore.py and wrong.py load PyTorch:
#   1. rescore.py --missing and report.py, so that the last training has its reading and the ranking is current;
#   2. the best and the worst inner set by the Dice at the graders' fraction (means over their trainings), from results.json;
#      the twin of the best set is the same pictures with the other large-vessel label;
#   3. wrong.py on those sets, both seeds; report.py again.
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
T=$O/round2/judging/transfer
PY=$O/eval/venv/bin/python
cd "$T" || exit 2
"$PY" -I code/rescore.py --missing || exit 3
"$PY" -I code/report.py || exit 4
TAGS=$("$PY" -I -c "
import json
d = json.load(open('results.json'))
r = d['inner_sets_ranked']
both = [x for x in r if len(x['seeds']) >= 2] or r
best, worst = both[0]['tag'], both[-1]['tag']
twin = best[:-len('_large2')] if best.endswith('_large2') else best + '_large2'
have = {x['tag'] for x in r}
print(','.join([best, worst] + ([twin] if twin in have and twin not in (best, worst) else [])))
")
echo "inner sets ranked by the Dice at the graders' fraction; chosen: $TAGS"
"$PY" -I code/wrong.py --tags "$TAGS" --seeds 0,1 || exit 5
"$PY" -I code/report.py
