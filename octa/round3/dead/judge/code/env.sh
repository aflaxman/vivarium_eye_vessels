# environment of every process of the judge of stage "dead" (source it). One process at a time (flock), nice 15, one thread,
# ( ulimit -v 4000000; timeout 900 ... ) round every compute.
export W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export J=$W/octa/round3/dead/judge
export ENGINE=$W/wt/engine_pin/src
export KIT=$W/octa/design/kit
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PY=/opt/vev/bin/python
waitmem() {  # not started while less than 2.5 GB of memory is available (up to 5 minutes)
  local n=0
  while [ "$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)" -lt 2500 ]; do sleep 10; n=$((n+1)); [ $n -ge 30 ] && break; done
  return 0
}
# jrun PATHDIR script.py args...   (PATHDIR: code for builds, code_b for the judges' measures)
jrun() {
  local dir=$1; shift
  waitmem
  ( ulimit -v 4000000; PYTHONPATH=$ENGINE:$KIT:$J/$dir flock "$J/work/.lock" timeout 900 nice -n 15 "$PY" "$@" )
}
