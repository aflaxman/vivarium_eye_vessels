"""My builds against the delivered networks, file by file (md5). python jb_bytes.py OUT.json"""
import hashlib, json, sys
from pathlib import Path
J = Path(__file__).resolve().parent.parent
B = J.parent / "build" / "networks"
pairs = {f"eye{e}_3mm_fovea": f"{e}_fovea3" for e in range(6001, 6009)}
pairs.update({f"eye{e}_4p5mm_disc": f"{e}_disc45" for e in range(6001, 6005)})
pairs.update({"eye6001_6mm_fovea": "6001_fovea6", "eye6005_6mm_fovea": "6005_fovea6"})
listed = {}
for line in (B / "MD5SUMS.txt").read_text().splitlines():
    if line.strip():
        h, f = line.split(); listed[f] = h
md5 = lambda p: hashlib.md5(Path(p).read_bytes()).hexdigest()
rows, same = [], 0
for theirs, mine in sorted(pairs.items()):
    row = {"delivered": theirs, "mine": mine, "files": {}}
    ok = True
    for suffix in ("_nodes.parquet", "_segments.parquet", "_layers.npz"):
        d = md5(B / f"{theirs}{suffix}"); m_ = md5(J / "nets" / "nfl2" / f"{mine}{suffix}")
        row["files"][suffix] = dict(delivered=d, mine=m_, in_their_list=listed.get(f"{theirs}{suffix}"), same=d == m_, list_same=listed.get(f"{theirs}{suffix}") == d)
        ok &= d == m_ and listed.get(f"{theirs}{suffix}") == d
    rec_t = json.loads((B / f"{theirs}.build.json").read_text()); rec_m = json.loads((J / "nets" / "nfl2" / f"{mine}.build.json").read_text())
    row["hash_seeds"] = dict(delivered=rec_t.get("pythonhashseed"), mine=rec_m.get("pythonhashseed"))
    row["same_bytes"] = ok; same += ok; rows.append(row)
    print(theirs, "same bytes" if ok else "DIFFERENT", row["hash_seeds"])
out = dict(pairs=len(rows), same=same, rows=rows)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
print(same, "of", len(rows), "the same bytes in nodes, segments and layers")
