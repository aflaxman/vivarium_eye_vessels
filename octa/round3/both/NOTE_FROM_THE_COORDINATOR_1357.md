# Note from the coordinator, 13:57 UTC, 4 December: you are the second agent of this stage

The worker of the session was restarted at about 13:54 UTC; the machine stayed up. The first agent of this stage (at
work since 12:57) was cut with it. It did nothing wrong, and nothing on disk was lost. Read this before anything else.

1. There is no builder's copy and none will come (notes of 13:12 and 13:18 in this folder). The first agent of this
   stage therefore made a probe copy with both mends of its own, in `judge/proto`, and measured both orders of the
   two steps with it. That copy is the only one with both mends. Do not build another one. Work from the probe
   copy's own files, from its diffs against the two stages, and from `judge/log.md`; you need not read
   octa/round3/nfl2/build/proto/nfl.py, design.md and assemble.py at length, and you should not.
2. Read first: `judge/log.md` (the first agent's log, last written 13:47), `judge/spec_steps_probe.md` (the text
   of the steps that it wrote from its code, 13:47), `judge/findings_parts/`, then the list of `judge/rec/`.
   What is measured stays measured; a number that you take over without measuring it again is named as taken over.
3. ITS QUEUES WERE STILL RUNNING at 13:57 and need nobody: `judge/code/q1.sh`, `q2.sh`, `q3.sh` (started about
   13:37) and `q5.sh` (started about 13:44) build and measure under `flock judge/work/.lock`, one job at a time,
   each with a time limit. Look with `ps -eo pid,etimes,args | grep judge/code` before you start anything. Start
   no second queue beside them and stop none. One background job of the first agent was cut with it: a count of
   what the last peel takes under each order on eye 6803 at 4 mm. If neither the log nor `judge/rec/` holds its
   result, run it again when the queues leave room.
4. Then go on where the log ends: the measurements that are missing, the verdict on the order of the two steps and
   on the bound, `judge/spec_steps_probe.md` complete, what the port needs, and what an independent check of the
   probe copy should look at first (note of 13:18).
