"""Tables of the digest comparisons: pinned engine against the patched copy at its defaults (every eye), and
the best variant in two processes with different PYTHONHASHSEED.  -> work/off_identity.md, work/off_identity.json"""
import json

from common import EYES, WORK
from compare_digests import compare

rows, out = [], {}
extra_seen = set()
for eye in EYES:
    try:
        r = compare(eye, "pin_base", "base")
    except FileNotFoundError:
        continue
    meta = json.loads((WORK / "digests" / f"{eye}__base.json").read_text())["meta"]
    s, n = r["state"], r["nodes"]
    extra_seen |= set(s["only_b"])
    real_diff = [k for k in s["differ"] if not k.endswith("#keys")]
    out[eye] = dict(state=s, nodes=n, meta=meta, differing_leaves_other_than_key_lists=real_diff)
    rows.append(
        f"| {eye} | {meta['seed']} | {meta['sites']} | {meta['steps']} | {meta['nodes']} | {s['leaves_a']} | {s['equal']} | "
        f"{s['arrays_equal']} | {len(real_diff)} | {len(s['only_a'])} | {len(s['only_b'])} | {n['equal']} of {n['leaves_a']} | {len(n['differ']) + len(n['only_a']) + len(n['only_b'])} | {meta['shared_edges_left']} |"
    )
text = [
    "# Pinned engine against the patched copy with every new parameter at its default",
    "",
    "Leaves are the entries of the growth state (arrays by type, shape and bytes; floats in hexadecimal; the",
    "random generator by its whole state) and of the node table (index, columns, attrs).",
    "",
    "| eye | seed | sites | steps | nodes | leaves of the pinned state | equal in the patched | of them arrays | differ (other than lists of keys) | only pinned | only patched | node table: equal leaves | node table: differ | shared edges left |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    *rows,
    "",
    "Leaves that only the patched state has: " + ", ".join(sorted(extra_seen)),
    "",
    "# The best variant in two fresh processes (PYTHONHASHSEED 101, with my wrapper round _refine; 20261203, without)",
    "",
    "| eye | leaves of the state | equal | node table: equal leaves | differ |",
    "|---|---|---|---|---|",
]
for eye in EYES:
    try:
        r = compare(eye, "best", "best_plain")
    except FileNotFoundError:
        continue
    s, n = r["state"], r["nodes"]
    out.setdefault(eye, {})["two_processes"] = dict(state=s, nodes=n)
    text.append(f"| {eye} | {s['leaves_a']} | {s['equal']} | {n['equal']} of {n['leaves_a']} | {len(s['differ']) + len(n['differ']) + len(s['only_a']) + len(s['only_b'])} |")
(WORK / "off_identity.md").write_text("\n".join(text) + "\n")
(WORK / "off_identity.json").write_text(json.dumps(out, indent=1))
print("\n".join(text))
