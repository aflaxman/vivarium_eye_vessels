"""Assemble the tree of the archive branch from a staged copy and the extras (second snapshot).

Usage: assemble.py STAGE_PARENT EXTRA_DIR WORK_DIR PUBLISHED_DIR FINAL_DIR SNAPSHOT_TIME
STAGE_PARENT holds octa/ and the lists that stage.py and after_stage.py wrote. EXTRA_DIR holds README.md with
its marks and package_side_branches/. WORK_DIR holds the scripts and lists of this round. PUBLISHED_DIR is the
tree of the first snapshot as it was pushed. SNAPSHOT_TIME is written into the README as given (read from the
clock when the staging starts). FINAL_DIR is made new. The script ends without a tree if the README names a
path that the tree does not hold or if a mark is left in it.
"""
import re
import shutil
import sys
from pathlib import Path

stage, extra, work, published, final = (Path(arg).resolve() for arg in sys.argv[1:6])
snapshot = sys.argv[6]
if final.exists():
    shutil.rmtree(final)
final.mkdir(parents=True)
shutil.copytree(stage / "octa", final / "octa")
for name in ("MANIFEST.tsv", "LEFT_OUT_BY_CONTENT.tsv"):
    shutil.copy2(stage / name, final / name)
(final / "staging").mkdir()
for name in ("stage.py", "after_stage.py", "assemble.py", "delta.py", "extra_deny.txt", "extra_allow.txt", "cuts.tsv",
             "runs_md_cuts.tsv"):
    shutil.copy2(work / name, final / "staging" / name)
shutil.copy2(published / "staging" / "finalize.py", final / "staging" / "finalize.py")
for name in ("names_replaced.tsv", "addresses_removed.tsv", "passages_cut.tsv", "LISTED.tsv", "OVERLAID.tsv"):
    shutil.copy2(stage / name, final / "staging" / name)
carried = [line for line in (stage / "CARRIED_OVER.tsv").read_text().splitlines() if line]
(final / "staging" / "carried_over_from_the_first_snapshot.txt").write_text("".join(f"octa/{rel}\n" for rel in carried))
first_mends = dict(line.split("\t", 1) for line in
                   (published / "staging" / "mended_after_the_last_check.tsv").read_text().splitlines() if line)
missing = [rel for rel in carried if "octa/" + rel not in first_mends]
assert not missing, f"carried over but not in the first round's list of mends: {missing[:5]}"
(final / "staging" / "mended_in_the_first_snapshot.tsv").write_text(
    "".join(f"octa/{rel}\t{first_mends['octa/' + rel]}\n" for rel in carried))
mended = [line.split("\t", 1) for line in (stage / "MENDED.tsv").read_text().splitlines() if line]
(final / "staging" / "mended_when_staged.tsv").write_text("".join(f"octa/{rel}\t{why}\n" for rel, why in mended))
shutil.copytree(extra / "package_side_branches", final / "package_side_branches")

rows = [line.split("\t") for line in (stage / "MANIFEST.tsv").read_text().splitlines()]
now = {row[0]: row[2] for row in rows}
before = {line.split("\t")[0]: line.rstrip("\n").split("\t")[2] for line in open(published / "MANIFEST.tsv")}
new = sum(1 for path in now if path not in before)
changed = sum(1 for path in now if path in before and now[path] != before[path])
gone = sum(1 for path in before if path not in now)
small = ("coord_checks/", "proto/", "recount/", "scout/", "tools_depth_flow/", "tools_imaging/", "updates/")
cuts = [line.split("\t") for line in (work / "runs_md_cuts.tsv").read_text().splitlines()[1:]]
passages = sum(1 for row in cuts if row[0].startswith("a passage left out"))
headings = sum(1 for row in cuts if row[0].startswith("a heading shortened"))
rose_one = sum(1 for _, why in mended if "single picture of ROSE" in why)

gone_names = sorted(path for path in before if path not in now)
assert gone == 1 and gone_names == ["grader/runs/out/results.json"], gone_names  # the sentence below is of this file
gone_sentence = ("One file of the first snapshot is no longer here: a table of results of the experiment on what\n"
                 "graders mark, which has grown beyond the size that the rules let in.")
left_out = (stage / "LEFT_OUT.md").read_text()
left_out += (
    "\nSecond snapshot. The table above and the three lines under it are what the staging script counted when this "
    "copy was made. Among the files 'named by the review' are the ten that the last check of the first snapshot "
    "took out, ten files of the new material (`staging/extra_deny.txt`) and files that are no part of this work, "
    "which a list that is not published names. After the staging "
    f"{len(carried)} files that have not changed since the first snapshot took the bytes they have there, as the "
    "first round mended them (`staging/carried_over_from_the_first_snapshot.txt`, "
    f"`staging/mended_in_the_first_snapshot.tsv`), and {len(mended)} files that are new or have changed were mended "
    "by pattern (`staging/mended_when_staged.tsv`); the count of kept files and megabytes above is that of the copy "
    "as it is. The 2 passages are those that the staging script cut from the checked inventory. Passages of the "
    "table of runs (`octa/tools/wf/RUNS.md`) on a matter that is no part of this work are left out: "
    f"{passages} passages, each marked by one line, and {headings} headings were shortened "
    "(`staging/runs_md_cuts.tsv`); that file was cut before the staging.\n")
(final / "LEFT_OUT.md").write_text(left_out)

readme = (extra / "README.md").read_text()
for mark, value in (
        ("SNAPSHOT_TIME", snapshot), ("FILE_COUNT", f"{len(rows):,}"),
        ("SIZE_MB", f"{sum(int(row[1]) for row in rows) / 1e6:.0f}"),
        ("DELTA_ALL", f"{len(rows):,}"), ("DELTA_SAME", f"{len(rows) - new - changed:,}"), ("DELTA_NEW", f"{new:,}"),
        ("DELTA_CHANGED", f"{changed:,}"), ("DELTA_GONE", gone_sentence),
        ("SMALL_COUNT", str(sum(1 for path in now if path.startswith(small)))),
        ("ROSE_ONE_COUNT", str(rose_one)), ("CARRIED_COUNT", str(len(carried))), ("MENDED_COUNT", str(len(mended)))):
    assert readme.count(mark) == 1, mark
    readme = readme.replace(mark, value)
assert not re.search(r"\b[A-Z]+_[A-Z_]+\b", re.sub(r"`[^`]*`", "", readme)), "a mark is left in the README"
(final / "README.md").write_text(readme)
named = sorted(set(re.findall(r"`((?:octa|staging|package_side_branches)/[^`*<> ]*|MANIFEST\.tsv|LEFT_OUT\.md|LEFT_OUT_BY_CONTENT\.tsv)`", readme)))
absent = [path for path in named if not (final / path).exists()]
if absent:
    shutil.rmtree(final)
    raise SystemExit(f"the README names what the tree does not hold: {absent}")
files = [p for p in final.rglob("*") if p.is_file()]
print(f"{len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB in {final}")
print(f"octa/: {len(rows)} files; against the first snapshot: new {new}, changed {changed}, gone {gone}; "
      f"README names {len(named)} paths, all there")
