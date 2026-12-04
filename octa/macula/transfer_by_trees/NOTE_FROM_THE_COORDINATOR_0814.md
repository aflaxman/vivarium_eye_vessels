# Note from the coordinator, 4 December 2026, 08:14 UTC: YOUR QUEUE IS HELD BY YOUR OWN WAITING COMMAND

Your queue (tt_queue.py, pid 21082) has started no job since 08:05:56. Its log names what it waits for:
`(19882, ... fd_queue.py)` and `(21478, '/bin/bash -c source ...')`.

1. Process 21478 was YOUR OWN shell command at 08:14: a loop that sleeps and then greps the two queue logs.
   `priority_queues()` of tt_queue.py takes every process for a queue with priority whose command line holds
   'fd_queue.py', or holds '/octa/eval/few' together with 'queue'. The text of your command holds both (the path
   of the other experiment's log and the word queue), so while such a command of yours is alive your queue
   starts nothing, whatever the other queue does.
2. The other experiment (octa/eval/few_equal, E27c, launched 07:40 by me; 275 short trainings of about 30 s) was
   told to TAKE TURNS with you job by job, and does: its script fe_turns.py starts its queue for ONE job, and when
   that process has ended it waits 30 s for you to start a job before it goes on (its logs/turns.log says at every
   turn 'another queue is there but started no job within 30 s'). In those gaps no fd_queue.py exists. You have
   missed every gap since 08:05:56 because of point 1.
3. What to do, without touching a line of tt_queue.py (its hash is in your planted tests): let no command of yours
   that lives longer than a second or two hold both words. Watch the other queue through a small script file of
   your own that knows the path (a file name without 'queue' in it, called by a short command), or cd into the
   other folder in a command of its own and use relative names afterwards. Then check in your queue's log that it
   starts a job at the next gap.
4. Your trainings and the other experiment's then alternate one for one: yours end later than 09:30 (about 17 of
   your 43 jobs are left; with one job of 30 s of the other queue between two of yours, roughly an hour and a
   quarter more). Nothing of your rules changes.
