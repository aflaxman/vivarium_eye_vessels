"""Hold my digests (whole runs, work/digests/SEED__V.json) against the ones the colleague stored
(build/work/digests/SEED__V__snap.json: their copy-and-close of a kept state), leaf by leaf.

My node table is network.vessel_network(state, seed), which is geometry.vessel_nodes(state) with the
provenance under attrs["metadata"]; theirs is geometry.vessel_nodes(state). So the leaves of THEIR node table
are looked up in mine; the list of the keys of attrs differs by that one name and is not counted.

    python code/compare_digests.py [SEED ...]     -> work/digests_against_build.md
"""
import json
import sys

from common import BUILD, ORDER, WORK

seeds = [int(a) for a in sys.argv[1:]]
lines = ["| eye | variant | leaves of their node table that are equal in mine | leaves of the state: equal / mine / theirs | leaves that differ |", "|---|---|---|---|---|"]
all_equal, rows = True, 0
for seed in seeds:
    for name in ORDER:
        mine_path = WORK / "digests" / f"{seed}__{name}.json"
        theirs_path = BUILD / "work" / "digests" / f"{seed}__{name}__snap.json"
        if not mine_path.exists() or not theirs_path.exists():
            continue
        mine, theirs = json.loads(mine_path.read_text()), json.loads(theirs_path.read_text())
        their_nodes = {k: v for k, v in theirs["nodes"].items() if k != "/@attrs/#keys"}
        n_equal = sum(1 for k, v in their_nodes.items() if mine["nodes"].get(k) == v)
        s_equal = sum(1 for k, v in mine["state"].items() if theirs["state"].get(k) == v)
        differ = [k for k, v in their_nodes.items() if mine["nodes"].get(k) != v] + [k for k, v in mine["state"].items() if theirs["state"].get(k) != v]
        differ += [k for k in theirs["state"] if k not in mine["state"]]
        only_mine = sorted({k.split("/")[2] for k in mine["nodes"] if k not in theirs["nodes"] and k.startswith("/@attrs/")})
        assert only_mine in ([], ["metadata"]), only_mine
        if differ:
            all_equal = False
        rows += 1
        lines.append(f"| {seed} | {name} | {n_equal} of {len(their_nodes)} | {s_equal} / {len(mine['state'])} / {len(theirs['state'])} | {', '.join(differ[:6]) or 'none'} |")
lines.append("")
lines.append(f"rows: {rows}; every leaf equal in every row: {all_equal}")
(WORK / "digests_against_build.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
