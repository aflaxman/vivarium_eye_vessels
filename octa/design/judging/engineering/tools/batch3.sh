#!/bin/bash
# Engine untouched; other arithmetic (another CPU path of numpy and of the BLAS); extra checks.
HERE=$(cd "$(dirname "$0")/.." && pwd)
P="$HERE/tools/py.sh"
for D in mesh units growth; do
  LOG=$HERE/$D/logs/batch3.log
  : > $LOG
  run() { echo "### $* $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)" >> $LOG; "$@" >> $LOG 2>&1; echo "### exit $?" >> $LOG; }
  run $P $HERE/tools/untouched.py $D 3011
  run $P $HERE/tools/extra_checks.py $D 3011_fovea3 4242_fovea3 3011_fovea6 3011_disc4p5
  NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR" OPENBLAS_CORETYPE=Haswell run $P $HERE/tools/run_field.py $D 3011 0 0 3 3011_fovea3_avx2
  NPY_DISABLE_CPU_FEATURES="X86_V3 X86_V4 AVX512_ICL AVX512_SPR" OPENBLAS_CORETYPE=Nehalem run $P $HERE/tools/run_field.py $D 3011 0 0 3 3011_fovea3_sse
  run $P $HERE/tools/compare_runs.py $D 3011_fovea3 3011_fovea3_avx2 cpu_avx2
  run $P $HERE/tools/compare_runs.py $D 3011_fovea3 3011_fovea3_sse cpu_sse
  run $P $HERE/tools/compare_fields.py $D 3011_fovea3 3011_fovea3_avx2 cpu_avx2
  run $P $HERE/tools/compare_fields.py $D 3011_fovea3 3011_fovea3_sse cpu_sse
done
echo done >> $HERE/growth/logs/batch3.log
