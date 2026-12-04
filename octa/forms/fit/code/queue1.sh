#!/bin/bash
# The design runs, one after the other (regions first: they are cheap and carry the planted tests of the fit).
cd "$(dirname "$0")"
R=../../../restricted/forms/fit
./run.sh run_design.py giarratano hand_w n=21 m=12 mln=8 > ../out/design__giarratano__hand_w.log 2>&1
echo done > ../out/queue1a.done
./run.sh run_design.py rose1 self_w n=10 m=8 mln=5 > $R/design__rose1__self_w.log 2>&1
echo done > ../out/queue1b.done
./run.sh run_design.py octagon self_w n=10 m=8 mln=5 > ../out/design__octagon__self_w.log 2>&1
echo done > ../out/queue1c.done
