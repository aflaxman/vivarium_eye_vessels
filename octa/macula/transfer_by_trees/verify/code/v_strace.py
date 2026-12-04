"""What did ONE scoring run of mine touch in the folders of the real sets? From the list that strace kept of every
file-name call of the process and its children (strace -f -e trace=%file): the paths under the real data folders,
by kind of call and result. Nothing of a file's content is in such a list. The raw list is deleted afterwards.

    /opt/vev/bin/python -I verify/code/v_strace.py ID [ID ...]  ->  verify/work/v_strace.json
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

SCRATCH = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
V = Path(SCRATCH) / "octa/macula/transfer_by_trees/verify"
ROOTS = {"restricted": SCRATCH + "/octa/restricted", "giarratano": SCRATCH + "/octa/data/giarratano_edinburgh", "octa500": SCRATCH + "/octa/research/repos/octa-frnet/dataset",
         "other data": SCRATCH + "/octa/data"}
LINE = re.compile(r'^(\d+)\s+(\w+)\((.*)\)\s+=\s+(-?\d+|\?)(.*)$')
QUOTED = re.compile(r'"((?:[^"\\]|\\.)*)"')


def test_part(path: str) -> str | None:
    """Why a path is of a test part (or of a set that is no part of the experiment), or None."""
    p = path
    if p.startswith(ROOTS["restricted"]):
        m = re.search(r"/ROSE-1/(SVC|DVC)/train/(img|gt|thin_gt|thick_gt)/(\d\d)\.tif$", p)
        if m and 1 <= int(m.group(3)) <= 30:
            return None
        if re.search(r"/ROSE-1/(SVC|DVC)/train(/(img|gt|thin_gt|thick_gt))?$", p) or p.rstrip("/") in (ROOTS["restricted"], ROOTS["restricted"] + "/rose", ROOTS["restricted"] + "/rose/unpacked",
                                                                                                      ROOTS["restricted"] + "/rose/unpacked/ROSE", ROOTS["restricted"] + "/rose/unpacked/ROSE/ROSE-1",
                                                                                                      ROOTS["restricted"] + "/rose/unpacked/ROSE/ROSE-1/SVC", ROOTS["restricted"] + "/rose/unpacked/ROSE/ROSE-1/DVC"):
            return "a folder on the way to the training folder (looked at, not listed, if the call is a stat or readlink)"
        return "restricted folder: not a training or validation image of ROSE-1"
    if p.startswith(ROOTS["giarratano"]):
        m = re.search(r"/(original_images|segmented_images)/(\d+)\.(tif|png)$", p)
        if m:
            return None if 1 <= int(m.group(2)) <= 30 else "Giarratano region 31 to 55 (test part)"
        return "a folder of Giarratano"
    if p.startswith(ROOTS["octa500"]):
        m = re.search(r"/OCTA500_3M/(train|val|test)/(image|label)/(\d+)\.bmp$", p)
        if m:
            n, part = int(m.group(3)), m.group(1)
            if part == "test" or n >= 10451:
                return "OCTA-500 test folder or an eye from 10451"
            return None
        return "a folder of OCTA-500 or the 6 mm set"
    return None


def main() -> None:
    out = {}
    for job in sys.argv[1:]:
        path = V / "work" / "strace" / f"{job}.txt"
        calls, opened, flagged, lines = Counter(), {}, [], 0
        with open(path, errors="replace") as f:
            for line in f:
                lines += 1
                m = LINE.match(line.strip())
                if not m:
                    continue
                pid, call, args, result, rest = m.groups()
                for q in QUOTED.findall(args):
                    which = next((k for k, r in ROOTS.items() if q.startswith(r)), None)
                    if which is None:
                        continue
                    ok = not result.startswith("-")
                    calls[(which, call, "found" if ok else "not there")] += 1
                    why = test_part(q)
                    is_open = call in ("open", "openat", "openat2", "creat")
                    is_dir_open = is_open and "O_DIRECTORY" in args
                    if is_open and ok:
                        opened[q] = opened.get(q, 0) + 1
                    if why is not None and (is_open or "test" in why or "restricted folder" in why or "31 to 55" in why):
                        flagged.append({"call": call, "path": q.replace(SCRATCH, "..."), "result": result + rest[:40], "why": why, "a_folder_was_opened": bool(is_dir_open)})
        by_set = Counter()
        for q in opened:
            by_set[next(k for k, r in ROOTS.items() if q.startswith(r))] += 1
        names = sorted(q.replace(SCRATCH, "...") for q in opened)
        out[job] = {"lines_of_the_list": lines, "calls_on_paths_of_real_data": {" ".join(k): v for k, v in sorted(calls.items())}, "distinct_files_opened": len(opened), "opened_by_set": dict(by_set),
                    "opened_files": names, "flagged": flagged[:200], "flagged_count": len(flagged),
                    "flagged_kinds": dict(Counter((x["call"], x["why"], x["result"].split()[0] if x["result"] else "") .__str__() for x in flagged))}
        print(f"{job}: {lines} lines; distinct real-data files opened {len(opened)} {dict(by_set)}; calls {out[job]['calls_on_paths_of_real_data']}")
        print(f"   first and last opened: {names[:2]} ... {names[-2:]}")
        print(f"   flagged {len(flagged)}: {out[job]['flagged_kinds']}")
    prev = json.loads((V / "work" / "v_strace.json").read_text()) if (V / "work" / "v_strace.json").exists() else {}
    prev.update(out)
    (V / "work" / "v_strace.json").write_text(json.dumps(prev, indent=1))


if __name__ == "__main__":
    main()
