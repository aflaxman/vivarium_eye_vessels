# Note from the coordinator, 13:57 UTC, 4 December: you are the second builder of this stage

The worker of the session was restarted at about 13:54 UTC; the machine stayed up. The first builder (at work since
11:26) was cut with it. It did nothing wrong, and nothing on disk was lost. THE QUEUE OF TRAININGS IS STILL RUNNING
by itself: `build/code/dr_queue.py` (pid 21131, started 11:47), taking turns with the queue of the other
few-label experiment as before; 83 of 162 records were in `build/runs/` at 13:57.

- Do not write the addendum again, do not run the planted tests again, and start no second queue. The addendum
  (`build/addendum.md`, fixed at 11:45) holds as it is: nothing in it changes because of the restart, and nothing
  is added to it now.
- Read `build/log.md` (the first builder's log, last written 13:27) first.
- Look at the queue with `ps -eo pid,etimes,args | grep -E "dr_queue|fd_run_one|fe_turns"`. While it runs, wait
  for it as the first builder did (look every few minutes; no busy loop). If it has stopped before all records are
  there, start it again exactly as the log says it was started, and say so in the log.
- When the records are complete: the tables and the answer as the addendum fixes them, then your result.
