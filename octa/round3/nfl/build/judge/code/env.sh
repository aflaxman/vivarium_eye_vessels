# environment of every process of the anatomy judge B of round 3 (source it); the round 2 judge's file with J set to this folder
export W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
export J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/judging/anatomy_b
export ENGINE=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/engine_pin/src
export KIT=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PY=/opt/vev/bin/python
# The machine is shared: five jobs of other experiments run at nice 15 on four cores (load 5 at the start), so
# "load under 4" never comes. By the coordinator's note of 16:39 every process of this judge runs with
# nice -n 15, and this judge runs at most two at a time (one lock for the anatomy queue, one for the pictures).
# A process is not started while the load is 9 or more (wait up to 5 minutes), or while less than 2.5 GB of
# memory is available.
waitload() {
  local n=0
  while awk '{exit !($1 >= 9.0)}' /proc/loadavg || [ "$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)" -lt 2500 ]; do
    sleep 10; n=$((n+1))
    if [ $n -ge 30 ]; then echo "$(date -u +%H:%M:%S) gave up waiting after 5 min, load $(cut -d' ' -f1-3 /proc/loadavg)" >> "$J/work/waitload.log"; break; fi
  done
  return 0
}
