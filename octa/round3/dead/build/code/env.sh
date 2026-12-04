# environment of every process of the stage "dead" (source it)
export S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/dead/build
export ENGINE=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/engine_pin/src
export KIT=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit
export JB=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/judging/anatomy_b/code
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PY=/opt/vev/bin/python
# one process of this stage at a time: everything heavy goes through run1 (a lock), nice 15, 4 GB of address space, 15 minutes
run1() {  # run1 PROTO script.py [args]   (PROTO: proto0 the prototype as it is, proto the mended copy)
  local proto=$1; shift
  ( ulimit -v 4000000; PYTHONPATH=$ENGINE:$KIT:$B/$proto:$B/code flock $B/work/.lock timeout ${TIMEOUT:-900} nice -n 15 $PY "$@" )
}
