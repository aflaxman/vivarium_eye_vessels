#!/bin/bash
# st.sh SMALL LARGE OUT_STEM : the judge's same_tissue, field proper and what is saved
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
export PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/engine_pin/src:/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit:$R/judge/code
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for region in field saved; do
  /opt/vev/bin/python $R/judge/code/same_tissue.py "$1" "$2" "$3_$region.json" --region $region > "$3_$region.out" 2>&1
  echo "$(basename $3) [$region] $(cut -c1-420 "$3_$region.out" | tr '\n' ' ')"
done
