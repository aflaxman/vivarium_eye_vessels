# Note from the coordinator, 13:57 UTC, 4 December: you are the second judge of this stage

The worker of the session was restarted at about 13:54 UTC. The machine stayed up. The first judge of this stage
(at work since 11:56) was cut with it; it did nothing wrong, and nothing on disk was lost. You have the same task,
and you do not start it again from nothing:

- Read `judge/log.md` first (the first judge's own log, last written 13:36), then the list of `judge/` (code/,
  code_b/, rec/, nets/, cache/, pictures/, proto_0/, proto_m/, work/). What is measured stays measured; a number
  that you take over from the log without measuring it again is named as taken over.
- ITS QUEUE WAS STILL RUNNING at 13:57 and needs nobody: `code/chain3.sh` (pid 3346) runs
  `judge/code/qB.sh 6701 6801 6803 6702 6802 6804` (pid 7998), which builds and measures under
  `flock judge/work/.lock` with a time limit for every job. Look with
  `ps -eo pid,etimes,args | grep judge/code` before you start anything. Start no second queue beside it and do
  not stop it. If it has ended when you look, the records under `judge/rec/` say how far it came.
- The notes of 10:35, 11:16, 12:09, 12:34 and 12:49 in this folder hold as they did.
- Then go on where the log ends: what is still to be measured, the verdict, the result.
