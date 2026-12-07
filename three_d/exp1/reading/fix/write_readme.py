"""Write ``reading/README.md`` from what stands: the digest file as it was written, the
digests of the two makings and of the helper, and what was found on the made-up cases
(``gathered.json``). Every number in the text is read from a file, none is typed."""

from __future__ import annotations

import json
import re
import sys

import tools

TARGET = tools.EXPERIMENT / "harness" / "reading.sha256"
TEXT = """# The reading of the scores of experiment 3D-1, stage S

The training harness of experiment 3D-1 trains the arms and scores them. This folder holds
the READING: the code that takes the scores of the arms and seeds and says, for every row of
the table in section 5 of the protocol (S1, S2, S2x, S3, S4, S4-K, S5), the word "pass",
"fail" or "not decided", with everything that the texts ask beside it. The rule is section 5
of the protocol (version 2) as addendum 1 (A.9, A.10, A.15, section C) and addendum 2 (its
head, 1.5, 3, 4, 6.3) have it. Where the texts are silent the harder reading is taken, by
which a hoped-for word is harder to earn; amendment A26 of the coordinator
(`../COORDINATOR.md`) decided those places, and `SILENCES.md` in this folder lists them for
the report.

**The reading is fixed.** `../harness/reading.sha256` was written at {written} (UTC). The
queue starts no job on the test eyes without that file (`run_queue.step_9_refusal`), so the
queue scored no run on a test eye before the reading stood. Its own SHA-256 is

    {sha_of_the_file}

**Neither making and no record is changed from now on**: no line of `a/`, of `b/`, of
`records/` and of `../protocol/power_of_the_rule.py`. The harness computes the SHA-256 of
every named file again before every job on the test eyes, when it freezes the scores and
before it runs a making; a file that is another one stops the queue and the printing of
scores. A fault that is found after a score was seen is not mended in silence: the report
gives the word by the code as fixed and beside it the word by the mended code (addendum 2,
section 4, point 3).

## The two makings

The reading was made into code twice, as addendum 2, section 4, point 1, asks: by two makers
who share no code and do not read each other's. What was seen of that when the reading was
fixed stands in `SILENCES.md`, place 64.

| | file | SHA-256 |
|---|---|---|
| making 1 | `reading/a/read.py` | `{sha_a}` |
| making 2 | `reading/b/read.py` | `{sha_b}` |
| the helper that both call | `protocol/power_of_the_rule.py` | `{sha_helper}` |

Each making is one file. Neither imports or reads a file beside it. Both load the frozen
helper from its place and call its function `caught_nine_in_ten(spread, margin, n)` as it
stands, once for each distinct (spread, margin, n).

How a making is called. By the harness (`../harness/print_scores.py`), never by hand on the
records of the queue:

    /opt/vev/bin/python -B <its file> --runs <the runs directory> --out <a file>

in a process of its own that is started in the folder of its file, at nice 15 with two
threads, with an hour of time, with the instrument's Python and without PyTorch. It ends with
exit code 0 and writes into `--out` one JSON object with the seven rows. Every row has the
key `word`; what stands beside it is listed in `records/FORMAT.md` (the differences with
their d_i, mean and standard deviation, the outcome of every test, the guards, the two
readings of a tie, the sentences, what a "no" would have caught). A row that cannot be read
has `word: null` and `not_read_because`.

What a making opens: in the runs directory `scores.json`, `scores_step_11.json` (only while
`STEP_11_ENDED` stands), `rules/rules.json`, `trained_out.json` and `test_eyes_begun.json`;
and the helper. It writes the file of `--out` and nothing else. Nothing in it is random. The
only margins in it are the protocol's: 0.05, 0.02 and, for the rate e, 0.

Which rows call for seeds 3 and 4: in each row `seeds_3_and_4` holds `called`, `arms` and
`trained`. The coordinator starts step 11 of the queue (`run_queue.py --step-11 <readings>`)
for the rows whose `called` is true, all of them in one call (`../COORDINATOR.md`, A27).

## The made-up records

`records/` holds what both makings were tried on: records with the names of a real record and
planted numbers, never a score of a method on an eye.

- `make_records.py`: the generator (`make_records.py CASE OUT`, `--all OUT`, `--list`). It
  writes the runs directory of a case, the same bytes every time.
- `write_cases.py`, `cases.json`: the {cases} cases. `digests_of_the_cases.json`: one digest
  for the runs directory of each.
- `answers/`: for every case the answer by construction (`<case>.json`), worked from the
  sentences of the texts by `answers/work.py`, with the reasons in `answers/WORKED.md`.
- `FORMAT.md`: the names of what a making reads and gives. `SILENCES.md`: the 50 places where
  the texts did not decide. `CHANGED_BY_A26.md`: what amendment A26 changed.
- `test_records.py`, `conftest.py`: the tests of the records.

## What the digests cover, and in what order

`../harness/reading.sha256` names {named} files, each once, by its path below `three_d/exp1`.
First the two lines `making 1: reading/a/read.py` and `making 2: reading/b/read.py`. Then, each
part in the order of its paths:

1. every file of `reading/a` ({in_a} files): `read.py`, `test_read.py`, `conftest.py`,
   `try_the_cases.py`, `SILENCES.md`, and `out/`, the {out_a} outputs that its maker kept of
   its own tries;
2. every file of `reading/b` ({in_b} files): `read.py`, `test_read.py`, `SILENCES.md`, and
   `out/` with {out_b} outputs;
3. `protocol/power_of_the_rule.py`, the frozen helper (`../COORDINATOR.md`, A26, point 15);
4. every file of `reading/records` ({in_records} files).

The kept outputs in `out/` are of the cases that stood before the last comparison; each has
the bytes that its making gives now. The cases that the last comparison added have no file
there ({without_output}). No making reads `out/`.

Not named: this file, `SILENCES.md` of this folder, `fix/`, `compare/`, the folders of the
mends and `../COORDINATOR.md`. The protocol and its two addenda have digest files of their
own.

To hold the file by hand, from `three_d/exp1`:

    grep -E '^[0-9a-f]{{64}}  ' harness/reading.sha256 | sha256sum -c --quiet

The harness's own question is `places.reading_refusal()`. When the file was written it
answered: `{answer}` (`None` means that the file is taken).

## How the reading was held before it was fixed

Everything of this is in `fix/` (`fix/gathered.json` has the counts).

- From clean copies of both makings and of the generator, every one of the {cases} cases was
  made anew and read by both makings. The two wrote the same bytes in all {same_bytes}
  cases, so the same words, sentences and outcomes, and the same numbers. Both give every
  answer by construction.
- The tests of making 1 ({tests_a}), of making 2 ({tests_b}) and of the records
  ({tests_records}) pass from the clean copies.
- `fix/test_a_making_leaves_everything_as_it_was.py` (`../COORDINATOR.md`, A25, point 2): for
  each making where it stands and every case, run as the harness runs a making, the exit code
  is 0 and every file of the made-up runs directory, of `a/`, of `b/`, of `records/` and
  beside the helper has the SHA-256 that it had before; the making made its one file.
- The same bytes every time: each making wrote the same bytes when its clean copy read a case
  in one process, when it was run where it stands as the harness runs it, and, for {twice}
  cases, when its clean copy was run twice more as the harness runs it.

Before that the two makings were held against each other in five rounds (`compare/`), with
planted faults, and mended from the lists of each round (`mend_*`).

## After the queue has ended: the blind comparison

Addendum 2, section 4, point 5. Until the file `QUEUE_ENDED` stands in the runs directory,
nobody opens the scores. Then the coordinator runs `print_scores.py` in `../harness`, as the
harness's README, section 2, has it:

    PY -B print_scores.py

1. It refuses unless the queue has ended, the freeze says that the two scorers agree,
   `reading.sha256` is the file whose digest the freeze took, and every file that it names
   has the SHA-256 that it names.
2. It runs making 1 and then making 2 itself, as above. What they wrote goes to
   `makings/making_1.json` and `makings/making_2.json` of the runs directory; what they
   printed goes to a log beside and is shown to nobody.
3. First it prints only this: for each row, whether the two makings agree in every word and
   in every number to 1e-9, and where they differ the names of what differs, never a value.
4. Where every row agrees, the scores and the words follow in the same step.
5. Where a row differs, nothing else is printed. The coordinator decides in writing which
   making holds, from the names of what differs and from made-up records alone, and then runs
   `print_scores.py --holds 1|2 --decision FILE`.

From then on everything is open and nothing is changed: no threshold, no number of a rule, no
margin, no line of either making. Where a row calls for seeds 3 and 4, the coordinator starts
step 11 of the queue (`PY -B run_queue.py --step-11 <readings>`); the five-seed numbers are
read by the two makings as they are fixed here.

One place is known where the two makings part, and it cannot arise under the harness: a file
in the helper's place that gives its function only when it is asked (`SILENCES.md`, place
50). The frozen helper is held by its digest and has a plain function.
"""


def main() -> int:
    text = TARGET.read_text()
    written = re.search(r"^# Written (\S+) ", text, flags=re.M)
    named = re.findall(r"^[0-9a-f]{64}  (\S.*)$", text, flags=re.M)
    gathered = json.loads((tools.FIX / "gathered.json").read_text())
    if written is None or not gathered["no_difference_anywhere"] or len(sys.argv) != 2:
        print("no time in the digest file, a difference, or no answer of the harness given")
        return 2
    cases = tools.cases(tools.READING / "records")
    logs = tools.FIX / "logs"

    def passed(*names: str) -> str:
        counts = []
        for name in names:
            last = (logs / name).read_text().strip().splitlines()[-1]
            found = re.fullmatch(r"(\d+) passed in .*", last)
            if found is None:
                raise ValueError(f"{name}: {last}")
            counts.append(int(found.group(1)))
        return f"{sum(counts)} tests"

    out_a = [path for path in named if path.startswith("reading/a/out/")]
    out_b = [path for path in named if path.startswith("reading/b/out/")]
    without = [case for case in cases if f"reading/a/out/{case}.json" not in named]
    values = {
        "answer": sys.argv[1],
        "written": written.group(1),
        "sha_of_the_file": tools.sha256_of(TARGET),
        "sha_a": tools.sha256_of(tools.READING / "a" / "read.py"),
        "sha_b": tools.sha256_of(tools.READING / "b" / "read.py"),
        "sha_helper": tools.sha256_of(tools.EXPERIMENT / "protocol" / "power_of_the_rule.py"),
        "cases": len(cases),
        "named": len(named),
        "in_a": sum(path.startswith("reading/a/") for path in named),
        "in_b": sum(path.startswith("reading/b/") for path in named),
        "in_records": sum(path.startswith("reading/records/") for path in named),
        "out_a": len(out_a),
        "out_b": len(out_b),
        "without_output": ", ".join(f"`{case}`" for case in without),
        "same_bytes": gathered["clean_copies"]["cases_in_which_the_two_wrote_the_same_bytes"],
        "tests_a": passed("tests_of_a.log"),
        "tests_b": passed(*(f"tests_of_b_part_{part}.log" for part in (0, 1, 2))),
        "tests_records": passed("tests_of_the_records.log"),
        "twice": gathered["twice"]["cases"],
    }
    (tools.READING / "README.md").write_text(TEXT.format(**values))
    print(json.dumps(values, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
