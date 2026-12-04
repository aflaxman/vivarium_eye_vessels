"""Do two folders of networks hold the same bytes? For every name with a build record in both (or files in both): the md5 sums of
the node table, the segment table and the layer file, computed from the files where they are there, else read from the record.

    python cmp_bytes.py DIR_A DIR_B [NAME ...]"""
import hashlib, json, sys
from pathlib import Path

TAILS = ("_nodes.parquet", "_segments.parquet", "_layers.npz")


def sums(folder: Path, name: str) -> dict:
    out = {}
    record = folder / f"{name}.build.json"
    stored = json.loads(record.read_text())["md5"] if record.exists() else {}
    for tail in TAILS:
        path = folder / f"{name}{tail}"
        out[tail] = hashlib.md5(path.read_bytes()).hexdigest() if path.exists() else stored.get(tail)
    return out


a, b = Path(sys.argv[1]), Path(sys.argv[2])
names = sys.argv[3:] or sorted({p.name[: -len(".build.json")] for p in a.glob("*.build.json")} & {p.name[: -len(".build.json")] for p in b.glob("*.build.json")})
same = 0
for name in names:
    sa, sb = sums(a, name), sums(b, name)
    equal = {tail: sa[tail] is not None and sa[tail] == sb[tail] for tail in TAILS}
    same += all(equal.values())
    print(name, " ".join(f"{tail[1:].split('.')[0]}:{'same' if ok else 'DIFFERENT'}" for tail, ok in equal.items()))
print(f"{same} of {len(names)} with the same bytes in all three files")
