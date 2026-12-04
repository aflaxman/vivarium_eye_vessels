"""Assemble the tree of the archive branch from a staged copy and the extras.

Usage: assemble.py STAGE_PARENT EXTRA_DIR BACKUP_DIR FINAL_DIR SNAPSHOT_TIME
STAGE_PARENT holds octa/ and the lists that stage.py wrote. SNAPSHOT_TIME is written into the README as
given (read it from the clock when the staging starts). FINAL_DIR is made new.
"""
import shutil
import sys
from pathlib import Path

stage, extra, backup, final = (Path(arg).resolve() for arg in sys.argv[1:5])
snapshot = sys.argv[5]
if final.exists():
    shutil.rmtree(final)
final.mkdir(parents=True)
shutil.copytree(stage / "octa", final / "octa")
for name in ("MANIFEST.tsv", "LEFT_OUT.md", "LEFT_OUT_BY_CONTENT.tsv"):
    shutil.copy2(stage / name, final / name)
(final / "staging").mkdir()
for name in ("stage.py", "extra_deny.txt", "extra_allow.txt", "cuts.tsv", "assemble.py", "delta.py"):
    shutil.copy2(backup / name, final / "staging" / name)
for name in ("names_replaced.tsv", "addresses_removed.tsv", "passages_cut.tsv", "LISTED.tsv"):
    shutil.copy2(stage / name, final / "staging" / name)
shutil.copytree(extra / "package_side_branches", final / "package_side_branches")
rows = [line.split("\t") for line in (stage / "MANIFEST.tsv").read_text().splitlines()]
readme = (extra / "README.md").read_text()
for mark, value in (("SNAPSHOT_TIME", snapshot), ("FILE_COUNT", f"{len(rows):,}"),
                    ("SIZE_MB", f"{sum(int(row[1]) for row in rows) / 1e6:.0f}")):
    assert readme.count(mark) == 1, mark
    readme = readme.replace(mark, value)
(final / "README.md").write_text(readme)
files = [p for p in final.rglob("*") if p.is_file()]
print(f"{len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB in {final}")
