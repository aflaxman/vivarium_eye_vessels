# environment of every process of the anatomy judge A of round 3 (source it); the round 2 judge's file with J set to this folder
export W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
export J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/judging/anatomy_a
export ENGINE=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/engine_pin/src
export KIT=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PY=/opt/vev/bin/python
# round 3: the machine is shared (four cores); nothing heavy is started while the load of the OTHER jobs is 4 or
# more. The 1-minute load average holds this judge's own last process for about a minute after it ended, so the
# limit is 4.0 when this judge has been idle and 5.0 when one of its processes ended less than 90 s ago (its own
# 1.0 is then still in the average). A wait of more than 30 minutes is given up and written to work/waitload.log.
waitload() {
  local n=0 limit=4.0 last=0 now
  now=$(date +%s); [ -f "$J/work/.last_end" ] && last=$(stat -c %Y "$J/work/.last_end")
  [ $((now - last)) -lt 90 ] && limit=5.0
  while awk -v l=$limit '{exit !($1 >= l)}' /proc/loadavg; do
    sleep 10; n=$((n+1))
    now=$(date +%s); limit=4.0; [ $((now - last)) -lt 90 ] && limit=5.0
    if [ $n -ge 180 ]; then echo "$(date -u +%H:%M:%S) gave up waiting after 30 min, load $(cut -d' ' -f1-3 /proc/loadavg)" >> "$J/work/waitload.log"; break; fi
  done
  [ $n -ge 6 ] && echo "$(date -u +%H:%M:%S) waited $((n*10)) s for the load" >> "$J/work/waitload.log"
  return 0
}
