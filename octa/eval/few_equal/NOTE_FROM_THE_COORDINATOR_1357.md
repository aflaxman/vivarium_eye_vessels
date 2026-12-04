# Note from the coordinator, 13:57 UTC, 4 December: you are the second builder of this stage

The worker of the session was restarted at about 13:54 UTC; the machine stayed up. The first builder (at work since
07:40) was cut with it. It did nothing wrong, and nothing on disk was lost. THE QUEUE OF TRAININGS IS STILL RUNNING
by itself: `code/fe_turns.py` (pid 23169, started 08:07) with `build/code/fd_queue.py`; 244 of 275 records were
in `build/runs/` at 13:57.

- Do not write the addendum again, do not run the planted tests again, and start no second queue. The addendum
  (`build/addendum.md`, fixed at 07:56) holds as it is: nothing in it changes because of the restart, and nothing
  is added to it now.
- Read `build/log.md` (the first builder's log, last written 13:10) and the note of 11:22 in this folder first.
- Look at the queue with `ps -eo pid,etimes,args | grep -E "fe_turns|fd_queue|fd_run_one"`. While it runs, wait
  for it as the first builder did (look every few minutes; no busy loop). If it has stopped before all records are
  there, start it again exactly as the log says it was started, and say so in the log.
- When the records are complete: the tables and the answer as the addendum fixes them, then your result.
