#!/bin/bash
# Second batch of the independent check: the colleagues' own code path for four cells, under my watch of every file opened.
# One training at a time (the queue's lock; each process waits while another has PyTorch loaded); nice 5.
# Between two of my trainings the batch waits until another queue that is waiting has had its turn (it polls every 3 s).
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
cd $S/eval/few_dev/verify || exit 1
PY=$S/eval/venv/bin/python
for cell in "giarratano 1 0 scratch" "octa500_3m 1 1 scratch" "rose1_svc 1 0 g1s_units_svc" "rose1_dvc 1 1 g1_units_dvc"; do
  nice -n 5 $PY -I -B code/v_their_cell.py $cell
  echo "$(date -u +%H:%M:%S) gap of 10 s for a waiting queue"
  nice -n 15 $PY -I -c "import time; time.sleep(10)"
done
echo "$(date -u +%H:%M:%S) batch 2 ended"
