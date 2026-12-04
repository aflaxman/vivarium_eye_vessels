"""What the files named in a strace log of one training say: which files of the real sets were touched and how, and
which files were opened for writing. No PyTorch.

    python3 v_strace_read.py LOG  ->  prints, and writes verify/work/v_strace_<log name>.json
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent
OCTA = VERIFY.parents[2]
LINE = re.compile(r'^(\d+)\s+(\w+)\((.*)$')
QUOTED = re.compile(r'"((?:[^"\\]|\\.)*)"')


def main() -> int:
    log = Path(sys.argv[1])
    octa500_3m = str(OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M")
    octa500_6m = str(OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_6M")
    restricted = str(OCTA / "restricted")
    giarratano = str(OCTA / "data" / "giarratano_edinburgh")
    calls = Counter()
    by_area: dict = defaultdict(Counter)
    opened_3m: dict = defaultdict(set)
    statted_3m: dict = defaultdict(set)
    listed = []
    written = []
    renamed = []
    weights_read = set()
    cwd_relative = Counter()
    unfinished = 0
    for raw in log.read_text(errors="replace").splitlines():
        if "<unfinished ...>" in raw:
            unfinished += 1
        m = LINE.match(raw)
        if not m:
            continue
        call, rest = m.group(2), m.group(3)
        calls[call] += 1
        paths = QUOTED.findall(rest)
        if call in ("getdents", "getdents64"):
            continue
        failed = "= -1 " in rest
        for p in paths[:2] if call in ("rename", "renameat", "renameat2", "link", "linkat", "symlink") else paths[:1]:
            area = ("OCTA500_3M" if p.startswith(octa500_3m) else "OCTA500_6M" if p.startswith(octa500_6m) else "restricted" if p.startswith(restricted)
                    else "giarratano" if p.startswith(giarratano) else None)
            if area:
                by_area[area][call + (" (failed)" if failed else "")] += 1
            if area == "OCTA500_3M":
                rel = Path(p).relative_to(octa500_3m).parts
                key = "/".join(rel[:2]) if len(rel) >= 2 else "/".join(rel) or "."
                number = Path(p).stem
                if call in ("open", "openat", "openat2") and not failed:
                    opened_3m[key].add(number)
                else:
                    statted_3m[key + (" (failed)" if failed else "")].add(number)
            if p.endswith((".pt", ".pth", ".ckpt", ".safetensors")):
                weights_read.add((call, p, "failed" if failed else "ok"))
        if call in ("open", "openat", "openat2") and paths and not failed and re.search(r"O_WRONLY|O_RDWR|O_CREAT|O_TRUNC|O_APPEND", rest):
            written.append(paths[0])
        if call in ("rename", "renameat", "renameat2") and len(paths) >= 2:
            renamed.append(paths[:2])
        if call in ("open", "openat", "openat2") and "O_DIRECTORY" in rest and paths and not failed:
            listed.append(paths[0])
    doc = {
        "log": str(log), "lines_with_a_call": sum(calls.values()), "calls": dict(calls), "unfinished_lines": unfinished,
        "by_area": {k: dict(v) for k, v in by_area.items()},
        "OCTA500_3M_opened": {k: {"n": len(v), "first": min(v), "last": max(v)} for k, v in sorted(opened_3m.items())},
        "OCTA500_3M_asked_for_but_not_opened": {k: {"n": len(v), "first": min(v), "last": max(v)} for k, v in sorted(statted_3m.items())},
        "directories_opened": sorted(set(listed)), "opened_for_writing": sorted(set(written)), "renamed": renamed, "network_files": sorted(weights_read),
    }
    (VERIFY / "work" / f"v_strace_{log.stem}.json").write_text(json.dumps(doc, indent=1))
    print(json.dumps({k: v for k, v in doc.items() if k not in ("calls", "directories_opened")}, indent=1))
    dirs = doc["directories_opened"]
    real = [d for d in dirs if any(d.startswith(a) for a in (octa500_3m, octa500_6m, restricted, giarratano))]
    print("directories opened (to list):", len(dirs), "; of them inside the folders of real sets:", real)
    print("directories opened under octa/ (not the venv, not python):", [d for d in dirs if str(OCTA) in d and "/venv/" not in d][:40])
    return 0


if __name__ == "__main__":
    sys.exit(main())
