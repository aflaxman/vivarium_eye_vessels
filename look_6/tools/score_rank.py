"""score_rank.py KEY.json READERS.json... : who came first, by eye and by reader, the mean marks, and what was said. READERS.json is a journal of a run (one record a line) or a list of answers."""
import json, sys, itertools
from collections import defaultdict
key = {(k["reader"], k["eye_number"], k["letter"]): (k["eye"], k["version"]) for k in json.load(open(sys.argv[1]))}
got = []
for l in open(sys.argv[2]):
    r = json.loads(l)
    if r.get("type") == "result":
        v = r["result"]; v = json.loads(v) if isinstance(v, str) else v
        if isinstance(v, dict) and "eyes" in v: got.append(v)
first, by_eye, by_reader, marks, said = defaultdict(int), defaultdict(lambda: defaultdict(int)), {}, defaultdict(lambda: defaultdict(list)), []
for v in got:
    n = int(v["reader_number"]); of = defaultdict(int)
    for e in v["eyes"]:
        order = [key[n, int(e["eye"]), q.strip().upper()] for q in e["from_most_to_least_like_the_real_ones"]]
        assert len({o[0] for o in order}) == 1 and len(set(order)) == len(order)
        first[order[0][1]] += 1; by_eye[order[0][0]][order[0][1]] += 1; of[order[0][1]] += 1
        for m in e.get("marks", []):
            for k, x in m.items():
                if k != "version": marks[k][key[n, int(e["eye"]), m["version"]][1]].append(x)
        said.append((order[0][0], n, [q[1] for q in order], e["how_clear"], e["why"]))
    by_reader[n] = dict(of)
print(len(got), "readers;", "first:", dict(first))
print("by eye:", {e: dict(v) for e, v in sorted(by_eye.items())}); print("by reader:", by_reader)
print("clear:", {c: sum(q[3] == c for q in said) for c in ("clear", "fairly clear", "nearly a guess")})
for k, of in marks.items(): print(f"{k:14s}", "  ".join(f"{v} {sum(x) / len(x):.2f}" for v, x in sorted(of.items())))
if "-q" not in sys.argv:
    for q in sorted(said, key=lambda q: (q[0], q[1])): print(q[0], "R" + str(q[1]), ">".join(q[2]), "|", q[3], "|", q[4][:330])
    for v in got: print("READER", v["reader_number"], "|", v["what_to_change_first"][:1500], "|", v["refused_by_a_safeguard"][:80])
