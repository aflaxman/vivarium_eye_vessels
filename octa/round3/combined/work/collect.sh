#!/bin/bash
# collect.sh : the judge's own table (judge/code/collect.py, unchanged) for the round 2 designs (its stored measurements, read through links) and "combined"
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
export PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/engine_pin/src:/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit:$R/judge/code
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/opt/vev/bin/python $R/judge/code/collect.py units lobules sprouts fitted combined > $R/judge/work/collect.out 2>&1 && cp $R/judge/work/table.md $R/measured/judges_table_with_combined.md && cp $R/judge/work/table.json $R/measured/judges_table_with_combined.json && echo "table written: $(wc -l < $R/judge/work/table.md) lines" || tail -5 $R/judge/work/collect.out
