#!/bin/bash
# The planted cases and the blind return again, on the layouts with lumens from ridge widths.
cd "$(dirname "$0")"
./run.sh run_planted.py giarratano hand_w > ../out/planted__giarratano__hand_w.log 2>&1
./run.sh tell_apart.py giarratano hand_w > /dev/null 2>&1
echo done > ../out/queue6a.done
./run.sh blind.py giarratano hand_w wide > ../out/blind__giarratano__hand_w.log 2>&1
echo done > ../out/queue6b.done
./run.sh run_planted.py octagon self_w limit=6 seeds=1 > ../out/planted__octagon__self_w.log 2>&1
./run.sh tell_apart.py octagon self_w > /dev/null 2>&1
echo done > ../out/queue6c.done
