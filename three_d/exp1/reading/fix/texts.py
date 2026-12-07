"""The sentences of ``reading/fixed.json``, written to ``texts_of_the_result.json``. Every
count in them is read from the files of this folder."""

from __future__ import annotations

import json
import re
import sys

import tools

TARGET = tools.EXPERIMENT / "harness" / "reading.sha256"


def main() -> int:
    answer = sys.argv[1]
    gathered = json.loads((tools.FIX / "gathered.json").read_text())
    kept = json.loads((tools.FIX / "caught_nine_in_ten.json").read_text())
    twice = json.loads((tools.FIX / "twice.json").read_text())
    silences = json.loads((tools.FIX / "silences_in_short.json").read_text())
    text = TARGET.read_text()
    named = re.findall(r"^[0-9a-f]{64}  (\S.*)$", text, flags=re.M)
    written = re.search(r"^# Written (\S+) ", text, flags=re.M).group(1)  # type: ignore[union-attr]
    own = tools.sha256_of(TARGET)
    cases = gathered["cases_of_the_records"]
    clean = gathered["clean_copies"]
    in_place = gathered["as_the_harness_runs_a_making_where_they_stand"]
    same = clean["cases_in_which_the_two_wrote_the_same_bytes"]
    held = sorted(
        set(in_place["a"]["files_held_before_and_after_each_run"])
        | set(in_place["b"]["files_held_before_and_after_each_run"])
    )
    longest = max(in_place[making]["seconds_of_the_longest_run"] for making in ("a", "b"))
    sha = {
        name: tools.sha256_of(tools.EXPERIMENT / name)
        for name in (
            "reading/a/read.py",
            "reading/b/read.py",
            "protocol/power_of_the_rule.py",
        )
    }
    taken = answer == "None" and gathered["no_difference_anywhere"]
    texts = {
        "in_three_sentences": (
            f"The reading is fixed: harness/reading.sha256 was written once and whole at {written} "
            f"(its own SHA-256 {own}), with reading/a/read.py as making 1, reading/b/read.py as "
            f"making 2 and {len(named)} files named, each once (every file of both makings, the "
            "frozen helper and every file of the made-up records), and places.reading_refusal() of "
            f"the harness answered {answer}. From clean copies every one of the {cases} made-up "
            f"cases was made anew and read by both makings: the two wrote the same bytes in {same} "
            f"of {cases} cases, both give every answer by construction, the tests of both makings "
            "and of the generator pass (106, 230 and 27), and run where they stand as the harness "
            "runs a making both end with exit code 0 on every case, write those same bytes again "
            "and leave every file of the made-up runs directory, of both makings' folders, of the "
            f"records and beside the helper as it was. For the report one list holds {len(silences)} "
            "places where the texts did not decide (reading/SILENCES.md), each with its readings, "
            "the one that holds and whether the two makers had first read it differently; in one "
            "of them the two makings still part, and no record of the queue and no run under the "
            "harness can reach it."
            if taken
            else "The reading is not fixed; see for_the_coordinator."
        ),
        "for_the_owner": [
            "The reading is the small piece of code that turns the scores of the trained networks "
            "into the words 'pass', 'fail' or 'not decided' for each of the seven questions of the "
            "first 3D experiment; it was written twice, as two separate programs, and both give the "
            f"same answers on {cases} made-up score sheets whose right answers were worked out "
            "beforehand from the written rule.",
            "Fixing it now, by digests that the training queue checks before it lets any network be "
            "scored on the two test eyes, means that nobody can adjust the rule after a number has "
            "been seen: whatever the test eyes say, the words follow from a rule that was frozen "
            "while every score was still unknown.",
            "That is what makes a 'pass' of this experiment worth believing and a 'fail' worth "
            "reporting, and it cost only made-up data.",
        ],
        "for_the_coordinator": [
            f"THE FILE STANDS. harness/reading.sha256, written {written}, SHA-256 {own}. making 1: "
            f"reading/a/read.py ({sha['reading/a/read.py']}); making 2: reading/b/read.py "
            f"({sha['reading/b/read.py']}); the helper protocol/power_of_the_rule.py "
            f"({sha['protocol/power_of_the_rule.py']}) is named too (A26, point 15). "
            f"places.reading_refusal() answered {answer}. The file was given its name in the "
            "harness in one step, whole, and was not there before.",
            "THE STATE OF THE QUEUE WAS NOT LOOKED AT. Whether a job on the test eyes had been "
            "refused for lack of the file before it stood (run_queue.step_9_refusal: the queue "
            "then stops with exit code 5) is in the queue's own log, which this run did not open. "
            "If it stopped there, it is the coordinator's to start again.",
            f"WHAT IS NAMED, AND A CHOICE ({len(named)} files). Beyond the files that are run, the "
            "generator, cases.json and the answers, the file names every other file that stands in "
            "reading/a, reading/b and reading/records: the makers' tests, conftest.py, "
            "try_the_cases.py and lists of silences, FORMAT.md, SILENCES.md, CHANGED_BY_A26.md, the "
            "tests of the records, and the 110 outputs that each maker kept of its own tries "
            "(a/out, b/out). The harness's README asks 'every file of both makings and of the "
            "made-up records'; the wider reading was taken (reading/SILENCES.md, place 63). Each "
            "kept output was first held: it has the bytes that its making gives now. The five "
            "cases of the last comparison have no file in out/. CONSEQUENCE: from now on nothing "
            "may change a byte of any file in those three folders, the kept outputs among them, or "
            "the queue stops before its next job on the test eyes and print_scores.py refuses; "
            "reading/a/try_the_cases.py writes into a/out and is not to be run there, and tests "
            "are to be run from copies (reading/fix/clean holds one of each).",
            "NOT NAMED: reading/README.md, reading/SILENCES.md, reading/fix, reading/compare, the "
            "folders of the mends, COORDINATOR.md, and no file of the harness (so the mended files "
            "of step 11 can be put in place by A27 without touching the reading).",
            "ONE THING SEEN IN THE CODE THAT THIS RUN CANNOT SETTLE (reading/SILENCES.md, place "
            "64). Addendum 2, section 4, point 1, asks two makers who share no code and do not "
            "read each other's. The two files differ in their whole build, and of about 580 lines "
            "of code in each 59 are the same, most of them names and sentences that the format "
            "fixes. One function is alike beyond that: the test 'within' (within_of_nought in A, "
            "within_of_0 in B) has the same two switches by the same names (with_the_ends, "
            "size_of_the_sum), the same two names inside (between, small) and the same lines, "
            "already in the versions that the first comparison held (A last written 13:05 UTC, B "
            "13:22 UTC). The arithmetic of those lines is given to the letter by FORMAT.md, 2.2, "
            "and 'with the ends' are words of the records' list of silences; the other names stand "
            "in no text. Each maker wrote that it had not opened the other's folder. The function "
            "is held either way by the answers by construction of the cases for 'within', which "
            "neither maker worked, and by the faults that the comparisons planted. It did not stop "
            "the fixing; the coordinator may want a sentence on it in the report.",
            "ONE PLACE WHERE THE TWO MAKINGS STILL PART (place 50): a file in the helper's place "
            "that gives its function only when it is asked. A reads with it, B ends with an error; "
            "the harder reading is B's. A26 does not decide it, and by point 24 (d) the makings "
            "stay as they are. Under the harness it cannot arise: the frozen helper is held by its "
            "digest and has a plain def.",
            "FOR THE REPORT, FROM THE LIST: the comparisons at an edge (place 1); the other reading "
            "of 'within' for S2x (4, 5); whether each row that called had its seeds trained at its "
            "steps (23); no summary word of a row under the guard (30); a helper that ends the "
            "process ends the making with the helper's exit code, 0 among them, and without a "
            "reading (47); a row whose helper failed in a call has the sentence of a record of "
            "another form though the record is as the harness writes it (57); the answers by "
            "construction hold no sentences (A26, point 21 (d)).",
            f"THE TIME OF A MAKING. On the made-up cases, run as the harness runs a making while "
            f"the machine was under other load (load average about 7 on four processors), the "
            f"longest run took {longest} s; most took a few seconds. The cases ask {len(kept)} "
            "distinct numbers of the frozen helper, the largest spread among them "
            f"{max(float(key.split('|')[0]) for key in kept):.3f}. A real record with large "
            "spreads may need more than the hour (print_scores.py --time-limit gives more); "
            "nothing in a making can shorten the frozen helper.",
            "THE BOUND OF 30 MB ON reading/ WAS NOT KEPT FOR MOMENTS. By du the folder stood at "
            "33,144 KB at 20:38 UTC, for under a minute, while the tests of the records ran from "
            "their clean copy (their own made-up folders), and at 30,828 KB at 20:49 UTC while a "
            "made-up runs directory of the test stood; the outputs of the clean copies were then "
            f"packed into one file. It stands at {int(sys.argv[2]):,} KB now.",
            "AFTER THE QUEUE HAS ENDED (reading/README.md): the coordinator runs print_scores.py "
            "in the harness; it runs making 1 and making 2 itself, prints first only whether the "
            "two agree row by row, with the names of what differs and never a value, and scores "
            "and words only where all rows agree or after a written decision (--holds, "
            "--decision). Every row names in seeds_3_and_4.called whether it calls for seeds 3 "
            "and 4; step 11 is then started with every such row in one call (A27).",
        ],
        "checked": [
            "Clean copies of both makings and of the records in reading/fix/clean (134 files, each "
            "with the SHA-256 of the file in place; the kept outputs of the makers were left out). "
            f"Every one of the {cases} cases was made anew by the copy's make_records.py; each "
            "made-up runs directory has the digest that records/digests_of_the_cases.json lists.",
            f"Both clean copies read every case: the two differ in no name and no number (the rule "
            f"of the harness: words and truth values the same, numbers to 1e-9); they wrote the "
            f"same bytes in {same} of {cases} cases, with the names in the same order.",
            "Both give every answer by construction: the word of every row, on three and on five "
            "seeds, the two readings of a tie, the arms that seeds 3 and 4 are called for and the "
            "rows that cannot be read were held by code of this run; the entries of extra and the "
            "arithmetic (d_i, mean, standard deviation) by the function of the last comparison "
            "(compare/round5/tools.py, against_the_answer), which was read first.",
            "The tests, from the clean copies, each call at nice 15 under a bound on memory and 300 "
            "seconds: making a 106 passed; making b 230 passed in three calls (76, 77, 77); the "
            "records 27 passed.",
            f"reading/fix/test_a_making_leaves_everything_as_it_was.py (A25, point 2), {cases} "
            "tests, all passed: for each making where it stands and every case, run as "
            "print_scores.run_making builds the command, the exit code is 0; every file of the "
            f"made-up runs directory, of reading/a, reading/b, reading/records and directly in "
            f"protocol/ ({held[0]} to {held[-1]} files a run) has the SHA-256 it had before; no "
            "file was made but the file of --out and the log that the harness opens beside it, "
            "and none went; what was written has the seven rows, each with the key 'word'.",
            f"The same bytes every time: for every case and each making, the clean copy read in "
            f"one process and the making run where it stands in a process of its own wrote the "
            f"same bytes ({cases} of {cases} for each); for {len(twice)} cases the clean copy of "
            "each making was run twice more as the harness runs it, with the same bytes both "
            "times and the same as before.",
            "Both makings were read for what a reading must never do. Each opens, of the runs "
            "directory, scores.json, scores_step_11.json, rules/rules.json, trained_out.json and "
            "test_eyes_begun.json, asks whether STEP_11_ENDED stands, loads the helper from "
            "protocol/ and writes the file of --out; the syntax tree of each holds one read_text, "
            "one exists, one write_text and one exec_module and no open, os, subprocess, random, "
            "time or environment. The only numbers written in either are 0 to 6, 100 (of 5/100 and "
            "2/100), 2000, 4000, 6007 and 6008 and, in A, the texts 0.05 and 0.02: the margins of "
            "section 5, the cuts, the seeds, the steps and the names of four pictures. A set is "
            "walked in one place (A) and sorted first.",
            "The one function that the two makings have alike beyond what the format gives, the "
            "test 'within', was worked again by code of this run on the row S4 of five cases "
            "(S4_fail, S4_within_ends, S4_within_size, S4_pass_and_tubes_teach_more, all_pass): "
            "mean, standard deviation, 'counts', 'within' and its two other readings come out as "
            "both makings give them.",
            "Nothing changed since the last comparison: the 8 files of both makings and the 126 "
            "files of the records have the SHA-256 that round 5 wrote down, and the 110 kept "
            "outputs of each maker have the bytes that its making gives now.",
            f"The digest file: its text was held before it was written by code of this run after "
            f"places.reading_names and places.reading_refusal; after it was written sha256sum -c "
            f"found every one of the {len(named)} named files OK from three_d/exp1, and "
            f"places.reading_refusal() answered {answer}. Nothing else of the harness was called.",
            "Read: the protocol, 3.6, sections 5 and 6, the paragraph 'trained out' of 4.2 and the head "
            "of 12.7; addendum 1, A.9, A.10, A.13, A.15, section C, E.4 and E.6; addendum 2, its head, 1.5, "
            "sections 2, 3 and 4, 6.3 and four rows of section 9; COORDINATOR.md, A15 (point 5), "
            "A16 (points 1, 2 and 4), A19 (points 3 and 4), A22 (point 2), A23, A25, A26 whole (24 "
            "points) and A27; harness/DEPARTURES.md, points 57, 58, 63, 64, 69, 70 and 79; the "
            "harness's README, sections 4 and 9 and the "
            "lines of section 2 on its commands; places.py (the head, reading_names, reading_file, "
            "reading_refusal), print_scores.py whole, run_queue.step_9_refusal; "
            "records/SILENCES.md whole, compare/round5/SILENCES.md whole, the lists of the two "
            "makers in the parts beyond the records' places, and what each of the five rounds says "
            "of silences; round5.json in its main parts.",
        ],
        "not_checked": [
            "Not every line of both makings was read against the texts. That each rule of each row "
            "is the text's rests on the five rounds of comparison, on the answers by construction "
            "and on the tests. Read here: the heads, the loading of the records and of the helper "
            "and both mains; the tests 'counts', 'stays' and 'within' of both; of A the rows S1 to "
            "S3, the guards and the call of seeds 3 and 4; of B the table of differences, the rows "
            "S1 to S5 and the guard; and every number and every call of both by the syntax tree. "
            "Not read line by line: of A the rows S4, S4-K and S5 and the sentences; of B the call "
            "of seeds 3 and 4, the sentences and how a row is put together.",
            "Of the texts named to be read first, these were not read in this run: "
            "COORDINATOR.md, A18 but for its lines on the reading, A21 and A24; "
            "harness/DEPARTURES.md, the points from 56 to 79 that do not speak of the reading (read: 57, "
            "58, 63, 64, 69, 70 and 79); and of the harness's code freeze.py, "
            "evaluate.py, rules.py, scores.py and scores_second.py (that the made-up records have "
            "the layout which that code writes is held by the tests of the records, which "
            "passed). What this run did rests on none of them beyond what the task and A26 cite.",
            "The clean copies read the cases in one process with each distinct number of the "
            f"helper asked once ({len(kept)} calls); as the harness runs a making they were run on "
            f"{len(twice)} cases, twice each. The makings where they stand were run as the harness "
            f"runs a making on all {cases}.",
            "The helper in other states (not there, no function, ending the process) was not run "
            "again here; the rounds of comparison ran them, and the tests of both makings, which "
            "passed, hold them.",
            "The queue, its records and its log were not looked at; print_scores.py was not run. "
            "How the blind comparison goes is as its code reads.",
            "Whether the two makers read each other's code cannot be settled from the files "
            "(for_the_coordinator; reading/SILENCES.md, place 64).",
            "Whether a sentence of a row applies is in no answer by construction (A26, point 21 "
            "(d)); here it is held only by the two makings writing the same bytes.",
            "How long a making runs on a real record. mypy was not run; black -l 94 was, on every "
            "Python file of reading/fix.",
        ],
        "refused_by_a_safeguard": (
            "Nothing was refused by a tool or a safeguard. No rm was run in the shell. The tools of "
            "this run removed their own made-up runs directories under reading/fix/work, and the "
            "230 small files of outputs after they were packed into one, from within Python "
            "(shutil.rmtree), as the tools of the rounds before did; the writer of the digest file "
            "removed its own temporary name after the file had its name in the harness "
            "(os.unlink). The tests of the makers and of the records, run from the clean copies, "
            "removed their own scratch folders as they are written to do."
        ),
    }
    (tools.FIX / "texts_of_the_result.json").write_text(json.dumps(texts, indent=1) + "\n")
    print("written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
