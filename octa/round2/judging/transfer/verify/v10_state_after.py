"""What has changed since the checksums of 22:17 (out/state_before/*.md5) in the folders that this verification read.

For every list: the files whose bytes changed, the files that are gone, and the files that are new in the folders that the list covers.
Writes out/state_after.json and out/state_after.txt.  Reads only; nothing outside verify/ is written.
"""

from __future__ import annotations

import calendar
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

OCTA = Path(__file__).resolve().parents[4]
V = Path(__file__).resolve().parent
BEFORE = V / "out" / "state_before"

ROOTS = {
    "harness_code": ["eval/code"],
    "harness_records": ["eval/runs", "eval/runs_dev", "eval/weights"],
    "render": ["round2/judging/render"],
    "sets": ["round2/judging/sets"],
    "transfer": ["round2/judging/transfer"],
}
BEGAN = "2026-12-03 22:13:00"
READ_FROM = [
    "round2/fitted",
    "round2/lobules",
    "round2/sprouts",
    "round2/judging/sets",
    "round2/judging/render",
    "round2/judging/transfer",
    "round3/render_v1",
    "pilot",
    "design/kit",
    "design/units",
    "eval/code",
    "eval/runs",
    "../wt/engine_pin",
]
NOT_MINE_TO_COUNT = ("round2/judging/transfer/verify/", "round2/judging/transfer/verify.md")


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def listed(name: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in (BEFORE / f"{name}.md5").read_text().splitlines():
        if not line.strip():
            continue
        digest, path = line.split(None, 1)
        out[path.strip()] = digest
    return out


def files_now(roots: list[str], single: set[str]) -> set[str]:
    found: set[str] = set()
    for root in roots:
        base = OCTA / root
        for directory, _, names in os.walk(base):
            for n in names:
                rel = str((Path(directory) / n).relative_to(OCTA))
                if rel.startswith(NOT_MINE_TO_COUNT):
                    continue
                found.add(rel)
    for rel in single:
        if (OCTA / rel).is_file():
            found.add(rel)
    return found


def stamp(rel: str) -> str:
    p = OCTA / rel
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(p.stat().st_mtime)) if p.exists() else "gone"


def main() -> None:
    result: dict[str, dict] = {}
    lines: list[str] = []
    now = subprocess.run(["date", "-u"], capture_output=True, text=True).stdout.strip()
    lines.append(f"state compared with the checksums of 22:17 at {now}")
    for name, roots in ROOTS.items():
        before = listed(name)
        in_roots = {p for p in before if any(p.startswith(r + "/") for r in roots)}
        single = set(before) - in_roots
        now_files = files_now(roots, single)
        changed = sorted(p for p in before if p in now_files and md5(OCTA / p) != before[p])
        gone = sorted(p for p in before if p not in now_files)
        not_listed = sorted(now_files - set(before))
        made = (BEFORE / f"{name}.md5").stat().st_mtime
        new = [p for p in not_listed if (OCTA / p).stat().st_mtime >= made - 60]
        older = len(not_listed) - len(new)
        result[name] = {
            "listed": len(before),
            "now": len(now_files),
            "same": len(before) - len(changed) - len(gone),
            "changed": [{"path": p, "modified_utc": stamp(p)} for p in changed],
            "gone": gone,
            "new": [{"path": p, "modified_utc": stamp(p)} for p in new],
            "list_made_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(made)),
            "older_files_that_the_list_did_not_hold": older,
        }
        lines.append(
            f"{name}: {len(before)} listed, {result[name]['same']} the same bytes, {len(changed)} changed, "
            f"{len(gone)} gone, {len(new)} written since the list was made; {older} older files in sub-folders that the list did not hold"
        )
        for p in changed:
            lines.append(f"  changed  {stamp(p)}  {p}")
        for p in gone:
            lines.append(f"  gone     {p}")
        for p in new:
            lines.append(f"  new      {stamp(p)}  {p}")
    began = calendar.timegm(time.strptime(BEGAN, "%Y-%m-%d %H:%M:%S"))
    by_time: dict[str, int] = {}
    for rel in READ_FROM:
        base = (OCTA / rel).resolve()
        count = 0
        for directory, _, names in os.walk(base):
            if str(Path(directory)).startswith(str(V)):
                continue
            for n in names:
                q = Path(directory) / n
                if q.is_file() and not q.is_symlink() and q.stat().st_mtime >= began and q != OCTA / "round2/judging/transfer/verify.md":
                    count += 1
        by_time[rel] = count if base.is_dir() else -1
        lines.append(f"files written since {BEGAN[11:16]} under {rel}: {by_time[rel]}")
    result["files_written_since_i_began"] = {"began_utc": BEGAN, "folders": by_time}
    result["compared_at_utc"] = now
    (V / "out" / "state_after.json").write_text(json.dumps(result, indent=1))
    (V / "out" / "state_after.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
