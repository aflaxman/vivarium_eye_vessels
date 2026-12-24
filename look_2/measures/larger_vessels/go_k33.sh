#!/bin/bash
cd /dev/shm/look2; [ -d k33 ] && mv k33 k33_first
/opt/vev/bin/python -I -B - <<'PY'
import json
L="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"
f=f"{L}/design33.json"; d=json.load(open(f)); v=d["vary"]
v["c:display.background_most"]=["lin",0.85,0.20,0.4,1.7]; v["c:display.local_background.0"][2]=0.05; v["c:display.white"][2]=0.025
json.dump(d,open(f,"w"),indent=1); print({k:q for k,q in v.items() if k.startswith("c:")})
PY
L=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p
for w in 0 1 2; do OMP_NUM_THREADS=1 nohup nice -n 5 /opt/vev/bin/python -B cam33.py $L/design33.json c33 6001,12,2003,2006,2008,2001,2004,2002 k33 0 180 $w 3 > k33_$w.log 2>&1 & done
OMP_NUM_THREADS=1 nohup nice -n 5 /opt/vev/bin/python -B measure_runs.py k33 0 1 --stay 300 > m33_0.log 2>&1 &
