# Note from the coordinator, 22:46 UTC, 3 December: memory

Two python processes of this session were killed by the memory limit of the machine's group, the second at about
22:46 UTC: pid 23768, 13.1 GB, and the run after it (`work/through.py work/tmp/new6001 ...`) stood at 9.9 GB half a
minute after its start. The limit holds for ALL work of the session together (about 15 GB), and seven other runs share
it; a training of another experiment is among them and must not be lost.

- Keep every process of yours below 4 GB. Look at the peak (`/usr/bin/time -v` or `resource.getrusage`) before a
  script is run on a whole field.
- `through.py` builds something dense over all pairs (the crossing search of every piece of the bed against every
  piece near the field, or the graph distances of dijkstra from many sources at once). Do it in pieces: candidate
  pairs from a KD-tree or a grid of cells and a few thousand pieces at a time; dijkstra with `limit=` and a few
  hundred sources at a time, keeping only the pairs asked for; float32 and int32 where they are exact enough.
- Do not start the same run again unchanged after "Killed".
