# Note from the coordinator, 05:15 UTC, 4 December: a process of 12 GB was killed by the kernel at 05:06

At 05:06:14 UTC the kernel killed a Python process that held 12.3 GB (pid 19849). It was a child of a run that
tests changed copies of the code (mutants): one changed rule let a loop allocate without end. Nothing else died,
but every job on the machine was squeezed for some seconds, and all commands of this session share one memory
limit of about 15 GB.

For everybody, from now on:
1. A run that executes CHANGED code (mutants, deliberately broken rules, a rule switched off) runs each case in a
   process of its own under a memory limit and a time limit, set in the shell that starts it, for example
   `( ulimit -v 6000000; timeout 300 python -m pytest ... )`. A case that hits a limit counts as caught, and the
   report says that it was a limit and not a test that caught it.
2. Any process stays under about 2 GB (the rule you were given). A field or a set that needs more is built in
   pieces. If you see a process of yours above 4 GB, stop it yourself and say so in your log.
3. If a job of yours died at 05:06 without a reason in its own log, this was the reason: run it again.
