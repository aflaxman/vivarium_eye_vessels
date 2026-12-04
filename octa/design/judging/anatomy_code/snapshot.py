"""Copy the networks of the three designs into the judge's work folder and record what was
copied (size, time of last change, md5), so that every measurement is of one known version.
`snapshot.py check` compares the designers' files with the record without copying."""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

from paths import SOURCES, WORK

SNAP = WORK / "snapshot"
PARTS = ("_nodes.parquet", "_segments.parquet", ".json", "_layers.npz")


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    check = len(sys.argv) > 1 and sys.argv[1] == "check"
    only = sys.argv[2:] if check else sys.argv[1:]
    record_path = SNAP / "record.json"
    record = json.loads(record_path.read_text()) if record_path.exists() else {}
    changed = []
    for design, table in SOURCES.items():
        if only and design not in only:
            continue
        for name, prefix in table.items():
            for part in PARTS:
                source = Path(f"{prefix}{part}")
                if not source.exists():
                    continue
                key = f"{design}/{name}{part}"
                digest = md5(source)
                stat = source.stat()
                entry = {"source": str(source), "md5": digest, "bytes": stat.st_size, "changed": time.strftime("%H:%M:%S", time.gmtime(stat.st_mtime))}
                if check:
                    if record.get(key, {}).get("md5") != digest:
                        changed.append((key, record.get(key, {}).get("changed"), entry["changed"]))
                    continue
                target = SNAP / design / f"{name}{part}"
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
                if md5(target) != digest:
                    raise RuntimeError(f"{source} changed while it was copied")
                record[key] = entry
    if check:
        print("changed since the snapshot:" if changed else "no file changed since the snapshot")
        for row in changed:
            print("  ", *row)
        return
    record["_taken"] = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
    record_path.write_text(json.dumps(record, indent=1) + "\n")
    for key, entry in record.items():
        if key != "_taken":
            print(key, entry["changed"], entry["bytes"], entry["md5"][:8])


if __name__ == "__main__":
    main()
