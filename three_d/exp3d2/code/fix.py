"""Fixes the text and the code of experiment 3D-2 by digest, before any training and any test eye.

fix.py write     -> protocol/fixed.json: the time, and the SHA-256 of protocol/protocol.md, of every file
                    of code/, of the frozen copy of the package (its .py files, by a sorted list of their
                    digests) and of the training and development data
fix.py check     what differs now from what was fixed"""

from __future__ import annotations

import hashlib
import json
import sys
import time

from data import DATA, HERE

FIXED = HERE / "protocol" / "fixed.json"


def sha(file) -> str:
    h = hashlib.sha256()
    with open(file, "rb") as f:
        while part := f.read(1 << 24):
            h.update(part)
    return h.hexdigest()


def digests() -> dict:
    package = HERE / "pkg" / "src"
    lines = "\n".join(f"{sha(f)}  {f.relative_to(package)}" for f in sorted(package.rglob("*.py")))
    sets = [f for f in sorted(DATA.glob("*.npy")) if f.name.startswith(("train_", "dev_"))]
    return {
        "protocol": sha(HERE / "protocol" / "protocol.md"),
        "code": {f.name: sha(f) for f in sorted((HERE / "code").glob("*.py"))},
        "package": hashlib.sha256(lines.encode()).hexdigest(),
        "data": {f.name: sha(f) for f in sets},
    }


if __name__ == "__main__":
    now = digests()
    if sys.argv[1] == "write":
        if FIXED.exists():
            sys.exit(f"{FIXED} is there: what is fixed is not fixed again")
        when = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        FIXED.write_text(json.dumps({"fixed at": when, **now}, indent=1) + "\n")
        print(FIXED.read_text())
    else:
        then = json.loads(FIXED.read_text())
        flat = lambda d: {**{k: d[k] for k in ("protocol", "package")}, **d["code"], **d["data"]}
        a, b = flat(then), flat(now)
        other = [k for k in sorted({*a, *b}) if a.get(k) != b.get(k)]
        print("as it was fixed" if not other else f"other than fixed: {other}")
