"""What a staged copy holds that an earlier, reviewed copy did not hold with the same bytes.

Usage: delta.py REVIEWED_MANIFEST NEW_MANIFEST OUT_DIR
Writes delta_new.txt (paths the reviewed copy did not have), delta_changed.txt (paths whose bytes differ)
and delta_gone.txt (paths of the reviewed copy that are no longer there).
"""
import sys
from pathlib import Path

old = {line.split("\t")[0]: line.rstrip("\n").split("\t")[2] for line in open(sys.argv[1])}
new = {line.split("\t")[0]: line.rstrip("\n").split("\t")[2] for line in open(sys.argv[2])}
out = Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
added = sorted(set(new) - set(old))
changed = sorted(p for p in new if p in old and new[p] != old[p])
gone = sorted(set(old) - set(new))
(out / "delta_new.txt").write_text("".join(f"{p}\n" for p in added))
(out / "delta_changed.txt").write_text("".join(f"{p}\n" for p in changed))
(out / "delta_gone.txt").write_text("".join(f"{p}\n" for p in gone))
print(f"new {len(added)}, changed {len(changed)}, gone {len(gone)}, same bytes {len(new) - len(added) - len(changed)}")
