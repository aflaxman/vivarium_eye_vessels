"""Assemble the tree of the archive branch from the two staged copies and the extras (third snapshot).

Usage: assemble.py STAGE_OCTA STAGE_THREE_D EXTRA_DIR WORK_DIR PUBLISHED_DIR FINAL_DIR SNAPSHOT_TIME COUNTS_FILE
STAGE_OCTA holds octa/ and STAGE_THREE_D holds three_d/, each with the lists that stage.py and after_stage.py
wrote. EXTRA_DIR holds README.md with its marks. WORK_DIR holds the scripts and lists of this round (lists/,
scans/). PUBLISHED_DIR is the tree of the second snapshot as it was pushed. SNAPSHOT_TIME is written into the
README as given (read from the clock when the staging starts). COUNTS_FILE: name<TAB>number per line, counts that
were made before the staging (the passages cut from the table of runs, the files left out for numbers under the
notice). FINAL_DIR is made new. The script ends without a tree if the README names a path that the tree does not
hold or if a mark is left in it.
"""
import re
import shutil
import sys
from pathlib import Path

stage, stage_3d, extra, work, published, final = (Path(arg).resolve() for arg in sys.argv[1:7])
snapshot = sys.argv[7]
counts = dict(line.split("\t") for line in Path(sys.argv[8]).read_text().splitlines() if line.strip())
if final.exists():
    shutil.rmtree(final)
final.mkdir(parents=True)
shutil.copytree(stage / "octa", final / "octa")
shutil.copytree(stage_3d / "three_d", final / "three_d")
shutil.copy2(stage / "MANIFEST.tsv", final / "MANIFEST.tsv")
shutil.copy2(stage / "LEFT_OUT_BY_CONTENT.tsv", final / "LEFT_OUT_BY_CONTENT.tsv")
shutil.copy2(stage_3d / "MANIFEST.tsv", final / "MANIFEST_three_d.tsv")
shutil.copy2(stage_3d / "LEFT_OUT_BY_CONTENT.tsv", final / "LEFT_OUT_BY_CONTENT_three_d.tsv")
staging = final / "staging"
(staging / "scans").mkdir(parents=True)
for name in ("stage.py", "after_stage.py", "assemble.py", "delta.py", "delta_tree.py", "extra_deny.txt",
             "extra_allow.txt", "cuts.tsv", "runs_md_cuts.tsv"):
    shutil.copy2(work / name, staging / name)
for name in ("prune_names.txt", "octa_add_paths.txt", "octa_held.txt", "three_d_only.txt", "three_d_prune_paths.txt",
             "three_d_not_newer.txt", "three_d_deny.txt", "three_d_allow.txt", "three_d_add_paths.txt"):
    shutil.copy2(work / "lists" / name, staging / name)
for name in ("notice_numbers.py", "notice_as_the_presets.py", "notice_words.py", "notice_words_of_the_text.py"):
    shutil.copy2(work / "scans" / name, staging / "scans" / name)
# what the second snapshot recorded of itself and of the first stays as it is
for name in ("finalize.py", "carried_over_from_the_first_snapshot.txt", "mended_in_the_first_snapshot.tsv",
             "left_out_after_the_check.txt"):
    shutil.copy2(published / "staging" / name, staging / name)
shutil.copy2(published / "staging" / "mended_when_staged.tsv", staging / "mended_in_the_second_snapshot.tsv")
lists = ("names_replaced.tsv", "addresses_removed.tsv", "passages_cut.tsv", "LISTED.tsv", "OVERLAID.tsv", "NOT_ENTERED.tsv")
for name in lists:
    shutil.copy2(stage / name, staging / name)
    shutil.copy2(stage_3d / name, staging / ("three_d_" + name))


def lines_of(path: Path) -> list[str]:
    return [line for line in path.read_text().splitlines() if line.strip()]


carried = lines_of(stage / "CARRIED_OVER.tsv")
held = lines_of(stage / "HELD.tsv")
mended = [line.split("\t", 1) for line in lines_of(stage / "MENDED.tsv")]
mended_3d = [line.split("\t", 1) for line in lines_of(stage_3d / "MENDED.tsv")]
assert not lines_of(stage_3d / "CARRIED_OVER.tsv") and not lines_of(stage_3d / "HELD.tsv")
earlier = {line.split("\t", 1)[0] for name in ("mended_in_the_first_snapshot.tsv", "mended_in_the_second_snapshot.tsv")
           for line in lines_of(staging / name)}
missing = [rel for rel in carried if "octa/" + rel not in earlier]
assert not missing, f"carried over but in no list of mends of an earlier round: {missing[:5]}"
(staging / "carried_over_from_the_earlier_snapshots.txt").write_text("".join(f"octa/{rel}\n" for rel in carried))
(staging / "held_as_in_the_second_snapshot.txt").write_text("".join(f"octa/{rel}\n" for rel in held))
(staging / "mended_when_staged.tsv").write_text("".join(f"octa/{rel}\t{why}\n" for rel, why in mended)
                                               + "".join(f"three_d/{rel}\t{why}\n" for rel, why in mended_3d))
shutil.copytree(published / "package_side_branches", final / "package_side_branches")

rows = [line.split("\t") for line in (stage / "MANIFEST.tsv").read_text().splitlines()]
rows_3d = [line.split("\t") for line in (stage_3d / "MANIFEST.tsv").read_text().splitlines()]
now = {row[0]: row[2] for row in rows}
before = {line.split("\t")[0]: line.rstrip("\n").split("\t")[2] for line in open(published / "MANIFEST.tsv")}
new = sum(1 for path in now if path not in before)
changed = sum(1 for path in now if path in before and now[path] != before[path])
gone_names = sorted(path for path in before if path not in now)
if gone_names:
    gone_sentence = (f"{len(gone_names)} files of the second snapshot are no longer here: "
                     + ", ".join(f"`octa/{name}`" for name in gone_names[:6]) + (" and others" if len(gone_names) > 6 else "")
                     + " (they have grown beyond the size that the rules let in, or are no longer in the source).")
else:
    gone_sentence = "No file of the second snapshot is gone."
small = ("coord_checks/", "proto/", "recount/", "scout/", "tools_depth_flow/", "tools_imaging/", "updates/")


def as_part(text: str, folder: str) -> str:
    """The count lines of a second folder in other words, so that the tool for removals finds those of octa/ once."""
    text = text.replace("Kept: ", f"Kept of `{folder}/`: ")
    text = text.replace("Addresses of persons were replaced", f"In `{folder}/` addresses of persons were replaced")
    text = text.replace("Names of scans and subjects", f"In `{folder}/` names of scans and subjects")
    text = text.replace("Passages written for the owner", f"In `{folder}/` passages written for the owner")
    text = text.replace("`LEFT_OUT_BY_CONTENT.tsv` names", f"`LEFT_OUT_BY_CONTENT_{folder}.tsv` names")
    return text.replace("(`NOT_ENTERED.tsv`)", f"(`staging/{folder}_NOT_ENTERED.tsv`)")


left_out = ("## `octa/`\n\n" + (stage / "LEFT_OUT.md").read_text().replace("(`NOT_ENTERED.tsv`)", "(`staging/NOT_ENTERED.tsv`)")
            + "\n## `three_d/`\n\n" + as_part((stage_3d / "LEFT_OUT.md").read_text(), "three_d"))
left_out += (
    "\n## The third snapshot\n\n"
    "The two tables above and the lines under each are what the staging script counted when this copy was made; the "
    "counts of kept files and megabytes are those of the copy as it is. Folders named `cache` and the closed folders "
    "of the 3D work were not entered in this round, so what they hold is in no row. Among the files of `octa/` 'named "
    "by the review' are those that the checks of the first and of the second snapshot took out, the files of this "
    "round that `staging/extra_deny.txt` names, and files that are no part of this work, which a list that is not "
    f"published names. After the staging {len(carried)} files of `octa/` that have not changed since the second "
    "snapshot took the bytes they have there, as an earlier round mended them "
    "(`staging/carried_over_from_the_earlier_snapshots.txt`; why: `staging/mended_in_the_first_snapshot.tsv`, "
    f"`staging/mended_in_the_second_snapshot.tsv`), {len(mended) + len(mended_3d)} files that are new or have changed "
    f"were mended by pattern (`staging/mended_when_staged.tsv`: {len(mended)} of `octa/`, {len(mended_3d)} of `three_d/`), "
    f"and {len(held)} file that has changed stays as the second snapshot has it "
    "(`staging/held_as_in_the_second_snapshot.txt`). The 2 passages are those that the staging script cut from the "
    "checked inventory.\n\n"
    "Passages of the table of runs (`octa/tools/wf/RUNS.md`) are left out. The first part of the table is the file "
    "of the second snapshot, in which 17 passages on a matter that is no part of this work and parts of 3 headings "
    f"are left out, as that snapshot said. From what was written since, {counts['runs_passages']} passages on private "
    "questions of the owner are left out, each replaced by one line, and "
    f"{counts['runs_headings']} heading is shorter; {counts['runs_notice']} more passages, which gave numbers under the "
    "notice named below, carry a mark of their own (`staging/runs_md_cuts.tsv` gives the counts). The table of runs "
    "was cut before the staging, by a script that is not published.\n\n"
    "Left out for numbers of three device presets that carry a notice of their own in the package (the notice stands "
    "in `src/vivarium_eye_vessels/octa/presets_noncommercial_notice.txt` on the development branch): files that are "
    "new or have changed since the second snapshot and write such a number out as a preset's, or that repeat the "
    "words of the notice.\n\n"
    f"- Of `octa/`, {counts['notice_octa']} files: seven dated copies of the third instrument specification "
    "(`octa/design/instrument_v3/instrument_spec_v3_before_*.md` of 4 and 5 December from 20:11 UTC on); the present "
    "form of that specification itself, which stays as the second snapshot has it; and the scripts of the work that "
    "put those presets under their notice (`staging/extra_deny.txt` names them). The eleven tables and logs of "
    "`octa/forms/` that the checks of the second snapshot held back are still out (below).\n"
    f"- Of `three_d/`, {counts['notice_three_d']} files (`staging/three_d_deny.txt` names them): the printed output of "
    "four probes of a volume; the protocol of the first 3D experiment (`exp1/protocol/protocol.md`, with its state "
    "before a reader's findings), its first addendum and the working parts of that addendum, which are left out as "
    "one folder, also those in which the searches found no such number; the description of the "
    "maker of the volumes, the test of its constants and the script that wrote its numbers out, as they stand, as "
    "they stood before the first addendum and in the copies with one planted fault each; four more files of the "
    "follow-up and of the maker's results; three records of the gate, which quote the protocol; and one reading of "
    "the package for the specification of the truth in depth, which also quotes the notice.\n"
    "- How they were found: four searches (`staging/scans/notice_*.py`) read every new or changed file line by line "
    "against the numbers of the three presets, which they take from the package's module when they run: a line that "
    "names a preset and holds one of its numbers; a line with the name of a field and its number, in a file that "
    "names a preset; a line that says 'preset' and holds a number of the preset that the file names; a number of "
    "three digits or more whose evidence names one of the two data sets, beside a word of its field; and runs of six "
    "words of the notice. The lines found were read; files whose lines were other numbers (times, sizes, margins) "
    "are in the copy. A number that stands far from the name of its preset and of its field, or that is said in "
    "other words, is not found by these searches.\n"
    "- Mended instead of left out: in the forms of the capillary specification that are new or have changed "
    "(`octa/design/v3/`), one row of a table, which the earlier forms of that file in this copy still hold; and in "
    "documents of `three_d/`, a sentence of the notice where they quote it (`staging/mended_when_staged.tsv`).\n\n"
    "Of `three_d/`, by decision of the coordinator of the project, these places are not in the copy, and the staging "
    "script did not enter them (`staging/three_d_prune_paths.txt`, `staging/prune_names.txt`, "
    "`staging/three_d_NOT_ENTERED.tsv`): what was made of the raw OCT volume (`depth_forms`); the closed and kept "
    "folders of the first experiment (`exp1_kept`, `exp1_moved_out`); the copy of the instrument's source that it "
    "froze (`exp1/src_octa`), which holds numbers under the notice; inside its harness the caches of volumes, the "
    "trial runs, a folder kept for the record and every folder of what a network answered (`answers_own`, "
    "`test_answers_own`); the folder of its runs, of which only the log of the queue, the record `trained_out.json` "
    "and the log of each run are taken, each by its path (`staging/three_d_add_paths.txt`); the build of the first "
    "step of the second experiment (`exp2/step0_build`) and every folder named `sealed`; the work on the literature "
    "log, which is a private document, and what was fetched for it (`litlog`, `lit_tasks`, `lit_data`); and pictures. "
    "Of the first step of the second experiment only what was not written after the digest of its fixed text is "
    "taken (`staging/three_d_not_newer.txt`). Named in `staging/three_d_deny.txt` and left out as well: one log of a "
    "trial of the rules of the first experiment and three files of the options for a second one, which the "
    "coordinator named; the pages, records and licence texts that a check of sources fetched; and the files with "
    "numbers under the notice. Three files at the top of `three_d/` are no part of the copy: a page of a host that "
    "was saved empty and two files of results that a run returned, which hold what searches of the literature "
    "found. Network weights, arrays and pictures are left out by their kind, as in `octa/`.\n\n"
    "Of `octa/`, new in this round's deny list beside the files named above: the texts of the licences of a data "
    "record with the note beside them (`octa/licences/`), which are third-party text; and what a run that began "
    "while this snapshot was being staged had written by then (`octa/fit9/`, the scoping of the fit of the device "
    "presets), whose first files give numbers of presets under the notice and of fits on real data sets.\n")
earlier_text = (published / "LEFT_OUT.md").read_text()
start = earlier_text.index("After the checks of the second snapshot.")
left_out += ("\n## The second snapshot (what its own account said after its checks)\n\n"
             + earlier_text[start:].replace("`staging/mended_when_staged.tsv`", "`staging/mended_in_the_second_snapshot.tsv`")
             .replace("the count of kept files above is without them", "the counts of kept files are without them"))
(final / "LEFT_OUT.md").write_text(left_out)

readme = (extra / "README.md").read_text()
for mark, value, times in (
        ("SNAPSHOT_TIME", snapshot, 1), ("OCTA_COUNT", f"{len(rows):,}", 2),
        ("OCTA_MB", f"{sum(int(row[1]) for row in rows) / 1e6:.0f}", 1),
        ("THREE_D_COUNT", f"{len(rows_3d):,}", 2), ("THREE_D_MB", f"{sum(int(row[1]) for row in rows_3d) / 1e6:.0f}", 1),
        ("DELTA_SAME", f"{len(rows) - new - changed:,}", 1), ("DELTA_NEW", f"{new:,}", 1),
        ("DELTA_CHANGED", f"{changed:,}", 1), ("DELTA_GONE_SENTENCE", gone_sentence, 1),
        ("SMALL_COUNT", str(sum(1 for path in now if path.startswith(small))), 1),
        ("CARRIED_COUNT", str(len(carried)), 1), ("MENDED_COUNT", str(len(mended) + len(mended_3d)), 1),
        ("NOTICE_OCTA", counts["notice_octa"], 1), ("NOTICE_THREE_D", counts["notice_three_d"], 1),
        ("RUNS_PASSAGES", counts["runs_passages"], 1), ("RUNS_NOTICE", counts["runs_notice"], 1)):
    assert readme.count(mark) == times, (mark, readme.count(mark))
    readme = readme.replace(mark, value)
assert not re.search(r"\b[A-Z]+_[A-Z_]+\b", re.sub(r"`[^`]*`", "", readme)), "a mark is left in the README"
(final / "README.md").write_text(readme)
texts = readme + left_out
named = sorted(set(re.findall(
    r"`((?:octa|three_d|staging|package_side_branches)/[^`*<> ]*|MANIFEST(?:_three_d)?\.tsv|LEFT_OUT\.md"
    r"|LEFT_OUT_BY_CONTENT(?:_three_d)?\.tsv)`", texts)))
absent = [path for path in named if not (final / path).exists()
          and path not in ("octa/licences/", "octa/fit9/") and not path.startswith(("octa/forms/fit/out/", "octa/forms/verify/out/check_cost", "octa/eval/e35_design/scout/machine_after"))]
if absent:
    raise SystemExit(f"the README or LEFT_OUT.md names what the tree does not hold: {absent}")
files = [p for p in final.rglob("*") if p.is_file()]
print(f"{len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB in {final}")
print(f"octa/: {len(rows)} files; against the second snapshot: new {new}, changed {changed}, gone {len(gone_names)} {gone_names[:8]}; "
      f"three_d/: {len(rows_3d)} files; the two texts name {len(named)} paths")
