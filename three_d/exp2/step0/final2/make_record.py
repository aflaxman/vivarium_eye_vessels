"""Write the record of the mend: the difference, the changed passages and ``apply.json``.

It reads what ``apply.py`` and ``hold.py`` wrote beside it (the text, ``changes.json``,
``filled_in.json``, ``held.json``), the text as the two checks read it, and the words of
``record_said.py``. Outside this folder it reads two files: ``../final/text_of_step_0.md``,
for the difference, and ``../final/apply.json``, for the six entries of the register. It
writes ``difference.txt``, ``changed_passages.md`` and ``apply.json`` into this folder. The
arithmetic of the hours and of the disk is worked out here, row by row. Its time is read from
the clock.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # with -I the folder of a script is not on the path

import record_said as said  # noqa: E402

STEP = HERE.parent
OLD = STEP / "final" / "text_of_step_0.md"
NEW = HERE / "text_of_step_0.md"
SHA_OLD = "ab5621cad6a14e7f58e21568000c1698e18df04a16a990601843b566d59efa38"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def as_it_stands(words: str, filled: dict) -> str:
    """New words with what the command that wrote the text read from the clock."""
    for name in ("WRITTEN", "FREE_GB", "FREE_TIME"):
        words = words.replace(f"@@{name}@@", filled[name])
    return words


def hours(seconds: float) -> float:
    return round(seconds / 3600.0, 3)


def row(part: str, arithmetic: str, low: float, high: float, text: tuple[float, float], changed: str) -> dict:
    return {
        "part": part,
        "arithmetic": arithmetic,
        "seconds": [round(low, 1), round(high, 1)],
        "hours_by_this_arithmetic": [hours(low), hours(high)],
        "the_text_has": list(text),
        "what_changed": changed,
    }


def the_hours() -> tuple[dict, dict]:
    first_scan, further = (3.9, 11.3), (1.8, 3.1)
    rows = [
        row(
            "growing the eyes, twice",
            "(44 growths of the 22 eyes + 24 of the twelve networks with every row drawn) x "
            "20 to 30 s",
            68 * 20.0,
            68 * 30.0,
            (0.38, 0.57),
            "nothing",
        ),
        row(
            "the truth of the fields",
            "(22 + 12) x 14.7 to 23.3 s",
            34 * 14.7,
            34 * 23.3,
            (0.14, 0.22),
            "nothing",
        ),
        row(
            "the volumes",
            "22 first scans x 3.9 to 11.3 s + 114 further scans x 1.8 to 3.1 s",
            22 * first_scan[0] + 114 * further[0],
            22 * first_scan[1] + 114 * further[1],
            (0.08, 0.17),
            "nothing",
        ),
        row(
            "the checks: every scan made again in memory, and checked",
            "142 scans made again (22 first scans; 120 further scans, the six of the control "
            "among them) + 142 checks x 1.6 s + the three calls beside checks.run on the 24 "
            "asked scans, counted as 24 checks more",
            22 * first_scan[0] + 120 * further[0] + (142 + 24) * 1.6,
            22 * first_scan[1] + 120 * further[1] + (142 + 24) * 1.6,
            (0.16, 0.25),
            "nothing: builder 13 gives a difference of the bytes a line in 7.4, and the bytes "
            "were held against the cached volume before",
        ),
        row(
            "the counts, with the second making of two masks",
            "(22 + 12) x 10 to 20 s, an estimate that nobody has timed",
            34 * 10.0,
            34 * 20.0,
            (0.09, 0.19),
            "nothing",
        ),
        row(
            "the rehearsal",
            "runs A and C at nice 5: (200 + 100 + 200) steps x 0.26 to 0.34 s; run B at nice "
            "15: 200 steps x 0.37 to 1.94 s; two looks of the first scorer x 90 to 123 s",
            500 * 0.26 + 200 * 0.37 + 2 * 90.0,
            500 * 0.34 + 200 * 1.94 + 2 * (2 * 30.0 + 16 * 3.92),
            (0.11, 0.26),
            "nothing; the two calls of the second scorer for these looks are counted in the "
            "row of its scenes. The upper end of the text holds about two minutes of room, as "
            "before",
        ),
        row(
            "the short run",
            "8,000 steps: a run of 8,000 steps of 3D-1 took 2,161 to 2,482 s",
            2161.0,
            2482.0,
            (0.60, 0.69),
            "nothing",
        ),
        row(
            "the long run",
            "16,000 steps: twice that; worked out, not measured",
            2 * 2161.0,
            2 * 2482.0,
            (1.20, 1.38),
            "nothing",
        ),
        row(
            "the looks and the ends",
            "17 x (thresholds on 12 scans: 2 x 25 to 30 s; 16 volumes scored: 16 x 2.5 to "
            "3.92 s)",
            17 * (2 * 25.0 + 16 * 2.5),
            17 * (2 * 30.0 + 16 * 3.92),
            (0.45, 0.61),
            "nothing; the row of the text holds about five seconds a look of room, as before",
        ),
        row(
            "the scenes of the second scorer (new)",
            "19 calls of second_step0.py with --cells (17 for the looks and the ends, 2 for "
            "the looks of the rehearsal) x 4 scenes of the development eyes x 3.9 to 11.3 s, "
            "the seconds of a first scan of a field as 10.1 has them for the volumes",
            19 * 4 * first_scan[0],
            19 * 4 * first_scan[1],
            (0.08, 0.24),
            "new with ruling 24: the second scorer makes 'the scan could show' itself at "
            "every call. No call with --cells was timed by itself; the seconds of a first "
            "scan are an estimate for a scene: they hold one scan and what the maker keeps "
            "once for a field, and not the building of the scene (second builder 21; ruling "
            "37)",
        ),
        row(
            "the scoring of the second scorer, the moves, the gate in its three calls, the result",
            "the estimate that the text had for 'the second scorer, the moves, the gate' (180 "
            "to 468 s) + the third call of the gate (its digests, its search of point 12, its "
            "list of processes: 5 to 30 s) + what the result holds again (5 to 25 s) + the "
            "three ties and what the runner holds before each of about 120 jobs (5 to 10 s). "
            "Nothing of it was timed",
            180.0 + 15.0,
            468.0 + 65.0,
            (0.05, 0.15),
            "rulings 25 and 26: a third call of the gate; the result holds points 10 and 12 "
            "once more; the program of the moves holds the ties; the runner holds the disk "
            "and takes a digest before every job",
        ),
    ]
    low = sum(r["the_text_has"][0] for r in rows)
    high = sum(r["the_text_has"][1] for r in rows)
    seconds = [sum(r["seconds"][0] for r in rows), sum(r["seconds"][1] for r in rows)]
    machine = {
        "sources": [
            "three_d/exp1/harness/runs/queue.log, read for the seconds of the second scorer "
            "alone (43 s on its threshold fields and 102 s on all its test volumes, each with "
            "--cells, --volumes and --tubes: no time of a scene by itself)",
            "three_d/exp2_options/memo/cost.json (seconds_from_the_log)",
            "the package note, 1.2 and 3.3 (growth, truth, first and further scans)",
            "the rows of 10.1 as the text had them, and their arithmetic in final/apply.json",
        ],
        "part_by_part": rows,
        "sum_of_the_rows_as_the_text_has_them": [round(low, 2), round(high, 2)],
        "sum_by_this_arithmetic": [hours(seconds[0]), hours(seconds[1])],
        "the_text_says": "3.3 to 4.7 machine hours",
        "the_text_had": "3.3 to 4.5 (3.26 to 4.47 by its rows)",
        "why_it_differs": "the scenes of the second scorer, 0.08 to 0.24 h (ruling 24), and "
        "up to 0.02 h for the third call of the gate and what is held after it (ruling 25)",
        "where_the_head_line_changed": [
            "10.1, the row of the sum",
            "10.1, what the owner is told",
            "the page for the owner",
        ],
        "what_else_of_the_rulings_costs_time": "nothing that can be counted: the file of the "
        "reading, the fixed words, started.json, the marks, the renamed files and the fourth "
        "list cost no machine time; a look or a call that is cut is made again only if it is "
        "cut; the tests belong to the building of 11.1, which 10.1 does not count",
    }
    scenes_slow = (0.08 * 2.6, 0.24 * 2.8)
    looks_slow = (0.45 * 2.6, 0.61 * 2.8)
    runs_slow = (24000 * 1.67 / 3600.0, 24000 * 1.94 / 3600.0)
    more = (500 * (1.67 - 0.26) / 3600.0, 500 * (1.94 - 0.34) / 3600.0)
    whole = (
        low - 1.80 - 0.45 - 0.08 + runs_slow[0] + looks_slow[0] + scenes_slow[0] + more[0],
        high - 2.07 - 0.61 - 0.24 + runs_slow[1] + looks_slow[1] + scenes_slow[1] + more[1],
    )
    not_slowed = (
        low - 1.80 - 0.45 + runs_slow[0] + looks_slow[0] + more[0],
        high - 2.07 - 0.61 + runs_slow[1] + looks_slow[1] + more[1],
    )
    without = {
        "the_two_runs": {
            "arithmetic": "24,000 steps x 1.67 to 1.94 s, the two slow measurements at nice 15",
            "hours": [round(runs_slow[0], 2), round(runs_slow[1], 2)],
            "the_text_says": "11.1 to 12.9 hours (unchanged)",
        },
        "the_looks": {
            "arithmetic": "0.45 to 0.61 h x 2.6 to 2.8",
            "hours": [round(looks_slow[0], 2), round(looks_slow[1], 2)],
            "the_text_says": "1.2 to 1.7 hours (unchanged)",
        },
        "the_scenes_of_the_second_scorer": {
            "arithmetic": "0.08 to 0.24 h x 2.6 to 2.8, if a scene slows as a scored volume "
            "did in the two slow measurements; an assumption, said so in 10.2",
            "hours": [round(scenes_slow[0], 2), round(scenes_slow[1], 2)],
            "the_text_says": "0.2 to 0.7 hours (new)",
        },
        "the_rehearsal_runs_A_and_C": {
            "arithmetic": "500 steps x (1.67 to 1.94 s less 0.26 to 0.34 s) more",
            "hours_more": [round(more[0], 2), round(more[1], 2)],
        },
        "the_whole_step": {
            "arithmetic": "the sum of 10.1 (3.34 to 4.73) less the two runs (1.80 to 2.07), "
            "the looks (0.45 to 0.61) and the scenes (0.08 to 0.24) at their pace with "
            "priority, plus the two runs, the looks, the scenes and the rehearsal runs A and "
            "C at the slow pace; every other part as in 10.1",
            "hours": [round(whole[0], 2), round(whole[1], 2)],
            "hours_to_one_decimal": [round(whole[0], 1), round(whole[1], 1)],
            "the_text_says": "about 14 to 17 hours of the machine (13.7 to 17.3 by the arithmetic)",
            "the_text_had": "about 13 to 17 (13.5 to 16.7)",
            "with_the_scenes_as_in_10_1": [round(not_slowed[0], 2), round(not_slowed[1], 2)],
        },
    }
    return machine, without


def the_disk(filled: dict, before_kb: int, process_list_bytes: int, measured_at: str) -> dict:
    rows = [
        ("136 volumes", "136 x 1.1 to 1.4 MB", 136 * 1.1, 136 * 1.4, (150, 190), "nothing"),
        ("22 truth files", "22 x 1.3 to 1.5 MB", 22 * 1.3, 22 * 1.5, (29, 33), "nothing"),
        ("the networks of 22 fields", "22 x 7.7 to 9.0 MB", 22 * 7.7, 22 * 9.0, (169, 198), "nothing"),
        (
            "34 sets of weights",
            "34 x 0.36 to 0.45 MB; the two marks of ruling 23 weigh less than 1 kB each",
            34 * 0.36,
            34 * 0.45,
            (12, 15),
            "nothing",
        ),
        (
            "sealed/: the scores, and the marks, counted for four looks of 16 volumes",
            "64 x 0.17 to 0.45 MB of marks and about 1 MB of scores; the 19 files of the "
            "second scorer (16 volumes x 18 names each) are within that 1 MB",
            64 * 0.17 + 1.0,
            64 * 0.45 + 1.0,
            (12, 30),
            "nothing",
        ),
        (
            "copies; scripts; records, logs and lists of opened files",
            "2.3 MB of copies; the rest is an estimate",
            10.0,
            14.0,
            (10, 14),
            "nothing",
        ),
        (
            "what the processes printed (opened/<name>.out); harness/READING.md; started.json "
            "of every start of a training; the marks (new)",
            "about 120 processes x 2 to 20 kB of output (0.24 to 2.4 MB) + the reading (0.01 "
            f"to 0.05 MB) + 6 starts of a training x {process_list_bytes / 1e6:.2f} MB, the "
            f"weight of one list of the machine's processes as ps gave it at {measured_at}, "
            "when this record was written (rehearsal A, B and C twice; the two runs) + the "
            "marks. The text has 0.07 MB for such a list",
            0.24 + 0.01 + 6 * process_list_bytes / 1e6,
            2.4 + 0.05 + 6 * process_list_bytes / 1e6,
            (1, 3),
            "new with rulings 25, 26 and 30; an estimate",
        ),
    ]
    made = [
        {
            "kept": kept,
            "arithmetic": arithmetic,
            "megabytes_by_this_arithmetic": [round(low, 1), round(high, 1)],
            "the_text_has": list(text),
            "what_changed": changed,
        }
        for kept, arithmetic, low, high, text, changed in rows
    ]
    low = sum(r["the_text_has"][0] for r in made)
    high = sum(r["the_text_has"][1] for r in made)
    return {
        "row_by_row": made,
        "sum_of_the_rows_as_the_text_has_them": [low, high],
        "the_text_says": "about 380 to 480 MB kept, as before; the bound of the folder stays 600 MB",
        "the_scratch_place": {
            "the_twelve_networks_while_they_stand": [round(12 * 7.7, 1), round(12 * 9.0, 1)],
            "one_second_growth_at_a_time": [7.7, 9.0],
            "at_most": [round(13 * 7.7, 1), round(13 * 9.0, 1)],
            "the_text_says": "92 to 108 MB for the twelve, 7.7 to 9.0 MB for a second growth, "
            "at most 100 to 117 MB; nothing once the twelve are counted",
        },
        "the_folder_at_its_fullest": {
            "arithmetic": "the 22 networks (169 to 198) + the 136 volumes (150 to 190) + the "
            "22 truth files (29 to 33) + the twelve networks in scratch/ (92 to 108) = 440 to "
            "529 MB; with the copies, scripts, records and printed output that stand by then "
            "(5 to 17 MB) and the files written before the step (about 4 MB) about 450 to 550 "
            "MB",
            "megabytes": [440 + 5 + 4, 529 + 17 + 4],
            "the_text_says": "about 450 to 550 MB: below its bound of 600 MB",
        },
        "the_free_disk": {
            "read": f"{filled['FREE_GB']} GB of 10^9 bytes at {filled['FREE_TIME']}, by "
            "shutil.disk_usage on the step's folder in the command that wrote the text",
            "bytes_over_1e9": filled["free_bytes_over_1e9"],
            "the_floor": "8 GB of 10^9 bytes, as places.free_gb of 3D-1 reads it "
            "(shutil.disk_usage(path).free / 1e9)",
            "the_text_had": "11.5 GB, which was df's count of MiB over 1,000",
        },
        "before_the_step_is_built": {
            "kilobytes_of_the_step_s_folder_now": before_kb,
            "the_text_says": "about 4 MB",
            "the_text_had": "about 2 to 3 MB (ruling 38: looked at once more)",
        },
    }


def main() -> int:
    if sha256_of(OLD) != SHA_OLD:
        raise SystemExit("The text of final/ does not have the digest that the checks read.")
    again = subprocess.run(
        [sys.executable, "-I", "-B", str(HERE / "apply.py"), "--again"],
        capture_output=True,
        text=True,
    )
    if again.returncode != 0:
        raise SystemExit(f"The text cannot be made again: {again.stdout}{again.stderr}")
    held = json.loads((HERE / "held.json").read_text())
    if held["sha256_of_the_text"] != sha256_of(NEW):
        raise SystemExit("hold.py was run on another text: run it again.")
    filled = json.loads((HERE / "filled_in.json").read_text())
    changes = json.loads((HERE / "changes.json").read_text())
    number = {change["label"]: change["number"] for change in changes}

    old_lines = OLD.read_text().split("\n")
    new_lines = NEW.read_text().split("\n")

    # the difference, with three lines of context; -d asks diff for the smallest difference,
    # without which it takes one empty line for changed that the count below finds untouched
    made = subprocess.run(
        ["diff", "-d", "-U", "3", "--label", str(OLD), "--label", str(NEW), str(OLD), str(NEW)],
        capture_output=True,
        text=True,
    )
    if made.returncode != 1:
        raise SystemExit("diff found no difference, or failed.")
    (HERE / "difference.txt").write_text(made.stdout)
    removed = sum(
        1 for line in made.stdout.split("\n") if line.startswith("-") and not line.startswith("---")
    )
    added = sum(
        1 for line in made.stdout.split("\n") if line.startswith("+") and not line.startswith("+++")
    )
    matcher = difflib.SequenceMatcher(a=old_lines, b=new_lines, autojunk=False)
    untouched = sum(block.size for block in matcher.get_matching_blocks())
    # the last element of both lists is the empty text after the last newline
    untouched -= 1
    old_count = len(old_lines) - 1
    if untouched != old_count - removed:
        raise SystemExit(
            f"Two counts of the untouched lines differ: {untouched} and {old_count - removed}."
        )

    # the changed passages
    out = [
        "# The changed passages of the text of step 0",
        "",
        f"From `{OLD}` (SHA-256 `{SHA_OLD}`) to `{NEW}` (SHA-256 `{sha256_of(NEW)}`): "
        f"{len(changes)} named changes, in the order of the text. Each has its number, where it "
        "stands, its old words, its new words and what it is for. A change is a finding (the "
        "words of a check), a ruling (words that a ruling gives), or followed through (a "
        "sentence that taking a finding had made untrue). Where the words of a check were "
        "fitted, the entry says so. The new words stand here as they stand in the text: the "
        "time of writing and the free disk with its time are not typed in the changes "
        "(`@@WRITTEN@@`, `@@FREE_GB@@`, `@@FREE_TIME@@`) but read from the clock by the command "
        "that writes the text.",
        "",
    ]
    for change in changes:
        out += [
            f"## {change['number']}. {change['place']}",
            "",
            f"- **Kind:** {change['kind']}",
            f"- **For:** {change['for']}",
            f"- **What it is for:** {change['why']}",
            f"- **Name of the change:** `{change['label']}` (`{change['file']}`)",
            "",
            "Old words:",
            "",
            "~~~",
            change["old"],
            "~~~",
            "",
            "New words:",
            "",
            "~~~",
            as_it_stands(change["new"], filled),
            "~~~",
            "",
        ]
    (HERE / "changed_passages.md").write_text("\n".join(out))

    # the findings and the rulings, with the numbers of their changes
    used: set[str] = set()
    findings = []
    for check, finding, labels, taken, how in said.FINDINGS:
        used.update(labels)
        findings.append(
            {
                "check": check,
                "finding": finding,
                "changes": sorted(number[label] for label in labels),
                "taken": taken,
                "how_it_reads_now": how,
            }
        )
    if len(findings) != 30:
        raise SystemExit(f"{len(findings)} findings, not thirty.")
    of_the_two_readers = []
    for reader, finding, labels, taken, how in said.FINDINGS_OF_THE_TWO_READERS:
        used.update(labels)
        of_the_two_readers.append(
            {
                "reader": reader,
                "finding": finding,
                "changes": sorted(number[label] for label in labels),
                "taken": taken,
                "how_it_reads_now": how,
            }
        )
    if len(of_the_two_readers) != 30:
        raise SystemExit(f"{len(of_the_two_readers)} findings of the two readers, not thirty.")
    rulings = []
    for ruling, where, labels in said.RULINGS:
        used.update(labels)
        rulings.append(
            {
                "ruling": ruling,
                "where_carried": where,
                "changes": sorted(number[label] for label in labels),
            }
        )
    followed = [
        {
            "sentence_that_became_untrue": " ".join(change["old"].split()),
            "where": change["place"],
            "change": change["number"],
            "why": change["why"],
            "follows": change["for"],
        }
        for change in changes
        if change["kind"] == "followed through"
    ]
    followed += [
        {
            "sentence_that_became_untrue": "The table of 0.4 ended with ruling 21.",
            "where": "0.4, the table of the rulings",
            "change": number["rulings-table"],
            "why": "Twelve rows, 22 to 33, say where each of the third rulings is carried; "
            "the change also carries rulings-check 7 (d) in row 21.",
            "follows": "R22 to R33",
        },
        {
            "sentence_that_became_untrue": "Where the maker refused a network, its pair is "
            "left out, and the sentence gives the number of the ratios that it has in the "
            "place of six (proposal).",
            "where": "5.2, after the fixed sentence",
            "change": number["fixed-sentence-as-far-as-is-known"],
            "why": "The package can refuse a network too (builder 19).",
            "follows": "builder 19; R30",
        },
        {
            "sentence_that_became_untrue": "... threshold for L (proposal: this row and no "
            "other, and the two forms above, which are those of the spreads of a move).",
            "where": "6.5, Shown: the spreads at the two ends",
            "change": number["spread-between-scans-pooled"],
            "why": "The row and the forms are decided, so the mark of a proposal goes, and "
            "14.1 no longer lists them.",
            "follows": "builder 1; R30",
        },
    ]
    not_named = sorted(set(number) - used)
    lonely = [label for label in not_named if next(c for c in changes if c["label"] == label)["kind"] != "followed through"]
    if lonely:
        raise SystemExit(f"A change that is no following through stands under no finding or ruling: {lonely}")

    machine, without = the_hours()
    before_kb = int(
        subprocess.run(["du", "-sk", str(STEP)], capture_output=True, text=True, check=True).stdout.split()[0]
    )
    listed = subprocess.run(
        ["ps", "-eo", "pid,ni,args"], capture_output=True, text=True, check=True
    ).stdout
    measured_at = time.strftime("%H:%M:%S UTC on %-d %B %Y", time.gmtime())
    disk = the_disk(filled, before_kb, len(listed.encode()), measured_at)

    earlier = json.loads((STEP / "final" / "apply.json").read_text())
    seeds = earlier["seeds_for_the_register"]
    new_digest = sha256_of(NEW)
    for entry in seeds:
        if "use" in entry:
            if SHA_OLD not in entry["use"]:
                raise SystemExit("An entry of the register does not name the earlier digest.")
            entry["use"] = entry["use"].replace(SHA_OLD, new_digest)

    words_of_the_page = len(said.PAGE_FOR_THE_OWNER.split())
    if words_of_the_page > 250:
        raise SystemExit(f"The page for the owner has {words_of_the_page} words.")

    record = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "text": str(NEW),
        "sha256_of_the_text_i_started_from": SHA_OLD,
        "sha256_of_the_text": new_digest,
        "words": len(NEW.read_text().split()),
        "lines": len(new_lines) - 1,
        "named_changes": len(changes),
        "lines_untouched": untouched,
        "lines_of_the_old_text": old_count,
        "lines_of_the_old_text_that_changed_or_went": removed,
        "lines_that_are_new_or_changed": added,
        "kinds_of_the_changes": {
            kind: sum(1 for change in changes if change["kind"] == kind)
            for kind in ("finding", "ruling", "followed through")
        },
        "how_the_text_is_made": {
            "the_copy": str(HERE / "text_as_the_two_checks_read_it.md"),
            "the_changes": sorted(path.name for path in HERE.glob("changes_*.txt")),
            "the_script": "apply.py: every change names old words that stand in the text "
            "exactly once when it is applied, and new words; where they do not, the script "
            "stops and writes nothing. It reads no file outside final2 but "
            "final/text_of_step_0.md, against which it holds its copy.",
            "read_from_the_clock_by_the_command_that_wrote_the_text": filled,
            "made_again": again.stdout.strip(),
            "held_against_the_files": {
                "by": "hold.py",
                "written_utc": held["written_utc"],
                "digests_in_the_text": held["digests_in_the_text"],
                "the_four_files_of_rulings": {
                    name: held["digests_held_against_their_files"][name]
                    for name in (
                        "rulings 1 to 15",
                        "rulings 16 to 21",
                        "rulings 22 to 33",
                        "rulings 34 to 38",
                    )
                },
                "the_grower": held["the_grower"],
                "installed_in_opt_vev": held["installed_in_opt_vev"],
                "nothing_of_the_step_is_built": held["nothing_of_the_step_is_built"],
            },
            "running_apply_py_again_without_--again": "gives another time in the text and "
            "so another digest; this file belongs to the digest above",
        },
        "findings": findings,
        "findings_of_the_two_readers": of_the_two_readers,
        "rulings": rulings,
        "followed_through": followed,
        "files_under_exp1_that_the_step_opens_to_read": held[
            "files_under_exp1_that_the_step_opens_to_read"
        ],
        "files_under_exp1_by_section": {
            "count": len(held["files_under_exp1_that_the_step_opens_to_read"]),
            "by_section": held["by_section"],
            "who_opens_them": "the copy script (the role `copy`: the files of 2.2 and 2.3) "
            "and the gate (every digest again: 2.2, 2.3 and 2.5). No other role, and nothing "
            "else under three_d/exp1: not harness/runs/queue.log, harness/timing.json, "
            "harness/README.md or COORDINATOR.md, which were read for the text and are opened "
            "by no process of the step, and not the files that 2.2 and 2.3 name as not copied "
            "(volumes/trial_eyes.py, rules.py, run_queue.py and the others).",
            "held": "11.1, point 3, closes 'under S/three_d/exp1 every path but the files "
            "that 2.2, 2.3 and 2.5 hold by digest, which are opened to read and for nothing "
            "else'. Each of the 61 files stands in a table or a line of those sections with "
            "its SHA-256 (the 43 files of the instrument under one digest), so the sentence "
            "leaves each open to read; and no other file of that folder has a digest there.",
        },
        "worked_out_again": {"hours": machine, "without_priority": without, "disk": disk},
        "after_the_fourth_rulings": said.AFTER_THE_FOURTH_RULINGS,
        "page_for_the_owner": said.PAGE_FOR_THE_OWNER,
        "words_of_the_page_for_the_owner": words_of_the_page,
        "what_changed_in_the_page_for_the_owner": said.WHAT_CHANGED_IN_THE_PAGE,
        "seeds_for_the_register": seeds,
        "seeds_for_the_register_which_changed": "None of the six entries changed in its "
        "numbers, its runs or its words. Each names the SHA-256 of the text under `use`: "
        "that is now the digest of this text, and when the text is fixed, the digest of the "
        "fixed text. No change of this mend touched a seed, a list of eyes or what is done on "
        "an eye; the eight numbers that are set aside are the same eight, and they now also "
        "stand in places_step0.py as a fourth list (11.1, point 3).",
        "questions_for_the_coordinator": said.QUESTIONS,
        "to_fix_the_text": said.TO_FIX,
        "what_was_read_and_run": said.WHAT_WAS_READ_AND_RUN,
        "not_known": said.NOT_KNOWN,
    }
    (HERE / "apply.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    print(
        json.dumps(
            {
                key: record[key]
                for key in (
                    "written_utc",
                    "sha256_of_the_text",
                    "words",
                    "lines",
                    "named_changes",
                    "lines_untouched",
                    "words_of_the_page_for_the_owner",
                )
            }
        )
    )
    print("the sum of the hours by the rows:", machine["sum_of_the_rows_as_the_text_has_them"])
    print("by this arithmetic:", machine["sum_by_this_arithmetic"])
    print("without priority:", without["the_whole_step"]["hours"], without["the_whole_step"]["with_the_scenes_as_in_10_1"])
    print("the disk by the rows:", disk["sum_of_the_rows_as_the_text_has_them"], "| the folder now, kB:", before_kb)
    print("changes under no finding and no ruling (followed through):", not_named)
    return 0


if __name__ == "__main__":
    sys.exit(main())
