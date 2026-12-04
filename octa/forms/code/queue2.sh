#!/bin/bash
# The second queue of stage 1, one job after the other (waits for the first looks to end).
cd "$(dirname "$0")"
while pgrep -f "first_look.py (giarratano|octagon)" > /dev/null; do sleep 5; done
./run.sh run_planted.py giarratano hand only=blur+,no_speckle > ../out/planted_extra__giarratano.log 2>&1
./run.sh run_planted.py octagon self limit=6 seeds=1 only=blur+,no_speckle > ../out/planted_extra__octagon.log 2>&1
./run.sh tell_apart.py giarratano hand > /dev/null 2>&1
./run.sh tell_apart.py octagon self > /dev/null 2>&1
./run.sh run_real.py rose1 > ../out/real__rose1.log 2>&1
./run.sh first_look.py rose1 hand limit=6 seeds=1 > ../out/first_look__rose1__hand.log 2>&1
./run.sh first_look.py rose1 self limit=6 seeds=1 > ../out/first_look__rose1__self.log 2>&1
./run.sh first_look.py table > ../out/first_look_table.log 2>&1
./run.sh first_look.py sheet > ../out/first_look_sheet.log 2>&1
./run.sh blind.py giarratano hand > ../out/blind__giarratano__hand.log 2>&1
echo done > ../out/queue2.done
