#!/bin/bash
# after1.sh : what needs only the delivered networks (runs beside the last stages of final2.sh as the one second process, nice 15):
# the flow diagnosis, the direction behind the ring by the one code, the places and ways and the probe of the note of 14:21
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
say() { echo "$(date -u +%H:%M:%S) $*"; }
nice -n 15 /opt/vev/bin/python work/flow_diag.py > work/flow_diag.out 2>&1; say "flow diagnosis: $(tail -c 300 work/flow_diag.out | tr '\n' ' ' | cut -c1-120)"
nice -n 15 ./py.sh work/ringdir_final.py > measured/ringdir.out 2>&1; say "ringdir: $(tail -1 measured/ringdir.out | cut -c1-300)"
nice -n 15 ./py.sh work/probe.py $PWD/work/probe/eye6001 > work/probe2.out 2>&1; say "probe: $(tail -2 work/probe2.out | cut -c1-200 | tr '\n' ' ')"
nice -n 15 ./py.sh work/lookr.py render probe under15=work/probe/eye6001_under15 under20=work/probe/eye6001_under20; say "probe rendered"
nice -n 15 ./py.sh work/lookr.py measure probe
say "AFTER1 DONE"
