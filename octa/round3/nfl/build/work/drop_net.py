"""drop_net.py PREFIX: delete the four files of one test network (nodes, segments, layers, description) and nothing else.
Only a network under this stage's work/q is deleted; the build record (PREFIX.build.json, .out, .err) stays."""
import os, sys
HOME = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/build/work/q/"
prefix = os.path.abspath(sys.argv[1])
assert prefix.startswith(HOME) and len(prefix) > len(HOME) and "/" not in prefix[len(HOME):], prefix
for tail in ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json"):
    if os.path.isfile(prefix + tail):
        os.remove(prefix + tail)
