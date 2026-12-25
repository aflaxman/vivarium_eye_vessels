#!/bin/bash
# mk_rank_h.sh NUMBER SEED READERS NAME=FOLDER/PREFIX ... : a ranking kit of the sheets of the six places where lines gather most; the key goes to T alone
cd /dev/shm/look2; N=$1; S=$2; R=$3; shift 3; T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles
/usr/bin/python3 -I -B - "$T" "$N" "$S" "$R" "${EYES:-2001,2005,6001}" "$@" <<'PY'
import json,sys
from pathlib import Path
T,N,S,R,E=sys.argv[1:6]; of=dict(a.split("=") for a in sys.argv[6:]); s=json.loads((Path(T)/"spec_whole_15.json").read_text())
json.dump({"seed":int(S),"readers":int(R),"greys":s["greys"],"real":s["real"],"eyes":{e:{v:f"/dev/shm/look2/{p}_{e}_superficial.png" for v,p in of.items()} for e in E.split(",")}},open(Path(T)/f"spec_rank_{N}.json","w"),indent=1)
PY
/opt/vev/bin/python -B $T/make_rank_outer.py $T/spec_rank_$N.json /dev/shm/look2/kits/rank_$N; mkdir -p $T/rank_$N/key; mv /dev/shm/look2/kits/rank_$N/key/key.json $T/rank_$N/key/
