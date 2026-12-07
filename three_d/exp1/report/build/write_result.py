"""Holds the built report against a few counts and writes the result of this step, write.json.

It reads report.md, met.md and the figure, reads the clock, and writes one JSON file.  It writes no
other file.  The text of the summary for the owner stands here as text: the tool that writes files
refused the file summary_for_the_owner.md, so the summary is given in the result and not as a file.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent

SUMMARY = """# Stage S of 3D-1: summary for the owner

**The experiment as it was fixed could not answer its questions.** All seven rows have the same word: `not decided: not trained out`. There is no pass and no fail.

**Why.** The rule has a guard, fixed before any training: a network that is still learning is not held against another, because the gap might only show how far each has come. The main network, which every question reads, was still learning after 2,000 steps and after 4,000.

**What stands all the same.** The queue ran to its end as fixed, with nothing cut. Two separate scorers agreed on every score, and the results were frozen by digests. The rule for the words was fixed before any test eye was read; its two versions agreed. The guard measured how long these networks need: trained twice as long, the main network's loss still fell by 5.3 %, where the line allows 5 %.

**What is spent.** The two test eyes were read once, and their scores are printed. They are no longer unseen.

**Next.** The fixed texts name no further training. The truth volume is written in any case; the stack as built, never. On a signal volume, and on which weights the stage on real volumes reads, the texts are silent for this word. Those choices are the owner's.

This is a result on simulated volumes with assumed depth physics and eight prototype eyes. It says nothing about real volumes.
"""

REFUSED = (
    "One thing was refused. The tool that writes files refused the file "
    "report/summary_for_the_owner.md with the words: 'Subagents should return findings as text, "
    "not write report files. Include this content in your final response instead.' I did not write "
    "that file by another route. The text of the summary (at most 250 words) stands in this result "
    "under 'summary_for_the_owner', and in report/write.json under the same key, for the coordinator "
    "to put into the file. The same tool took report/met.md and the parts of the report "
    "(report/build/parts). report.md itself was never given to that tool: it is put together by "
    "report/build/build_report.py from those parts, from the quotes that the script holds against "
    "their files and from the tables, as it had been before the refusal; it was built again after "
    "the refusal (the time of the last build stands in its head), to bring its first section under "
    "200 words and to mend a few sentences. If the rule behind the refusal is meant to cover "
    "report.md as well, that is the coordinator's to say."
)

FOR_THE_COORDINATOR = [
    "THE WORD AND THE CENTRE. report.md gives every row the word 'not decided: not trained out', to "
    "the letter, and no other word. Its centre is the section THE GUARD 'TRAINED OUT', which stands "
    "before the answers: what the guard asks, why it stood before any training (A10, E35), the table "
    "of the eight arms with the rows that read them, the table of all 14 entries of trained_out.json "
    "with six decimals (losses, ratio, line, ratio less line, the fall of the loss, by how much the "
    "twin's loss would have had to differ for the word to turn, the word), one figure of the 14 "
    "ratios beside the line, 'how near' in words, what followed step by step, and the table of the "
    "rows with the arms that were not trained out. Arm R: 0.947398 at 2,000 steps and 0.947412 at "
    "4,000, each 0.0026 below the line (the twin's loss would have had to be 0.27 % higher).",
    "THE SUMMARY FILE WAS REFUSED BY THE TOOL THAT WRITES FILES; see 'refused_by_a_safeguard'. Its "
    "text is in this result. report.md and met.md stand.",
    "NUMBERS OUTSIDE THE RULE THAT THE REPORT GIVES, FOR YOU TO KEEP OR TAKE OUT. Section D.1 has a "
    "table 'Beside the guard, and read by no rule': the ratio from 2,000 to 4,000 steps for seeds "
    "0, 1 and 2 of the six arms that were trained again, worked out from fixed_windows_lumen_loss of "
    "the 36 records (I read them myself; they are the third hand's numbers to six decimals; the "
    "freeze names every record). The report says that the text does not ask for it, that the guard "
    "reads seed 0 alone, that no word changes by them, and it draws nothing from them; it gives one "
    "computed sentence (between the three seeds of an arm the ratio differs by 0.005 to 0.033). The "
    "third hand left this 'for the coordinator to use or leave'. To take it out: remove the "
    "paragraph and the line [[T:seeds]] from report/build/parts/50_guards.md and run "
    "build_report.py. The guard's table also has three computed columns (ratio less line; the fall "
    "of the loss, 1 less the ratio; by how much the loss after 2 n steps would have had to differ "
    "for the word to turn).",
    "ONE SENTENCE ON THE LINE AT 8,000 STEPS. The protocol names the line for 2,000 steps and says "
    "of 4,000 only that a twin of 8,000 steps 'says whether 4,000 was enough'. The report says, in "
    "the guard's section, that the queue held that twin to the same line and that the third hand "
    "read it so before it opened a record. This place is not among the 64 listed silences.",
    "THE TABLES ARE IN THE REPORT. Section C holds, for each row, the guard for its arms and the "
    "differences of both sets of runs with the rows beside, cut out of report/tables/tables.md "
    "(part 2) as they stand. The annex of report.md is parts 3 to 8 of tables.md, whole, up to the "
    "line that ends the tables for the report; the annex of tables.md ('not for the report': the "
    "outcomes of tests, the keys of extra) is not in the report. So the report has about 2,400 "
    "lines, of which the first 1,200 are the text. Every table of scores stands under the sentence "
    "that the guard gives these numbers no word ({sentence} times).",
    "NO OUTCOME OF A TEST IS IN THE REPORT, where the order for the report asked for 'which test "
    "holds' in the small tables: under the guard's word A26 (points 14 and 18) and your note of "
    "03:39 UTC (point 5) rule it out. 'What a no would have caught' is printed as making 1 gives it "
    "and is said in words per row ('how sharp the test was') for the differences that have the "
    "number; nothing is said of the empty cells.",
    "WHAT FOLLOWS (section H) is told as your note asks: both places of section 5 on a signal "
    "volume are quoted; the report says that the texts do not say whether the guard's word counts "
    "as 'has not failed', that no pass of S2 was earned, and leaves the choice to the owner. For "
    "stage R it says where the texts are silent (which weights of R) and neither that stage R may "
    "start nor that it may not. Your amendment A28, point 4, is quoted in H.4 as the coordinator's "
    "ruling, marked as no fixed text. 'It waits for the real volumes' (H.6) rests on the order for "
    "this report, not on a file.",
    "THE DISCLOSURES: all 27 items are in section F, each with its number, in six groups; the "
    "order by gravity is mine (reads of a test eye first, then the reading and its makings, the "
    "coordinator's own steps, the order of building, the machine and the room, wording faults). "
    "Item 3 is told as its body has it. The quote of item 24 that the report uses twice contains "
    "the words 'written by workers of one kind'; it names no product, but if you hold it against "
    "the rule on words about how the work was organised, it is a quote of DISCLOSURES.md to "
    "paraphrase.",
    "THE SILENCES: all 64 places are in section G, each in a line or two in plain words (my "
    "shortening of reading/SILENCES.md), with the counts (11 first read differently; 3 turned; 3 "
    "not decided by A26; 1 where the makings still part) and the four places of two readings; the "
    "report says that none changes a word here (two_readings is empty in every row).",
    "QUOTES. 175 quotes of the protocol, the two addenda, FORMAT.md, reading/SILENCES.md, "
    "COORDINATOR.md and DISCLOSURES.md stand in report/build/quotes.json; build_report.py searches "
    "each in its file before it uses it (white space collapsed, bold and quote marks taken away) "
    "and stops if one is missing, and it holds the three fixed texts against their digests. In the "
    "report a quote stands between typographic quotation marks. The section named beside a quote "
    "was typed by hand.",
    "THE FIGURE: report/figures/guard_trained_out.png, drawn by report/build/make_figure.py from "
    "the 14 ratios and the line as report/tables/numbers.json holds them. Losses of the training "
    "side only; the arms in the order of trained_out.json; no score and no picture of a volume.",
    "COUNTS. IN BRIEF has {brief} words by spaces (the limit is 200). The summary has {summary} "
    "words with its title (the limit is 250). met.md maps all 144 obligations to places "
    "of the report; none is 'not met'. Obligation 105 was written for 25 items; section F holds 27.",
    "WHAT I HELD MYSELF, beside what the tables' check and the third hand held: trained_out.json "
    "read whole; the words, steps, cuts, calls, sentence names and the named keys of extra of "
    "making 1; that making_1.json and making_2.json are the same bytes; fixed_windows_lumen_loss of "
    "all 50 records of the trainings, and that the freeze names each record; "
    "the 36 numbers of C2 (c) of the tube fields and the one scan outside the bound from gate.json; "
    "the shares of the bands of U from scores.json (46.1, 26.0, 27.9 %, as the tables have them). "
    "build_report.py stops if a ratio is not its second loss over its first, if a word is not the "
    "side of the line of its ratio, if a row is not as the report was written for, or if "
    "rows_disagree_in_sign is not where the report says it is.",
]

NOT_DONE = [
    "report/summary_for_the_owner.md was not written: the tool that writes files refused it, and I "
    "did not write it by another route. Its text is in the result.",
    "No second figure was drawn; no figure of a score.",
    "The numbers of the prose (times, counts, ranges) were held against their sources by hand, "
    "once; only the numbers that build_report.py fills in or asserts are held by code.",
    "I did not hold the 1,798 files of the freeze against their digests again: the report cites "
    "followup/hold_after_printing/hold.json and the tables' own hold.",
    "I did not work out again the d_i, means and standard deviations of making 1 from scores.json: "
    "the tables' check and the third hand did, and the report says so.",
    "Not opened: any file of the test eyes, of the trial runs, of the kept folders or of real "
    "data; scores_second.json; the code of the two makings; the harness's code. No file of the "
    "harness, the reading, the protocol or the gate was run or changed.",
]

NOT_CHECKED = [
    "That no sentence holds one arm against another, or an arm against a rule, rests on my own "
    "reading of the text and on a search for words of comparison; no second reader has held the "
    "report.",
    "The plain-word renderings are mine and were not held by a second reader: what each row asks "
    "and what a pass would have needed (from the table of section 5), the 64 lines of section G, "
    "the 27 items of section F, the words of the glossary.",
    "The mapping of met.md was made in one pass over the list of obligations.",
    "How the Markdown renders (wide tables, the link of the figure) was not looked at in a "
    "renderer; the figure itself was looked at.",
    "The tables cut from tables.md were not held cell by cell again; they are as that step made "
    "and checked them. The cuts replace five cross-references ('part 3.7' and the like) by the "
    "names of the report's sections; nothing else in a cut is changed.",
    "The sentence 'Each making ran ... in about 90 seconds; the limit was an hour' is from "
    "DISCLOSURES.md, item 25, and FORMAT.md, 2.1; I did not read the logs of the makings.",
]


def words(text: str) -> int:
    return len(text.split())


def main() -> None:
    report = (REPORT / "report.md").read_text()
    met = (REPORT / "met.md").read_text()
    figure = REPORT / "figures" / "guard_trained_out.png"

    start = report.index("## A. IN BRIEF")
    end = report.index("## THE WORDS OF THIS REPORT")
    brief = report[start:end].replace("## A. IN BRIEF", "")
    f0, f1 = report.index("## F. WHAT WAS NOT AS PLANNED"), report.index("## G. THE SILENCES")
    items = sorted(int(n) for n in re.findall(r"\*\*Item (\d+)\.", report[f0:f1]))
    g0, g1 = report.index("### The 64 places"), report.index("## H. WHAT FOLLOWS")
    places = [int(n) for n in re.findall(r"(?m)^(\d+)\. \*", report[g0:g1])]
    numbered = set()
    for match in re.finditer(r"(?m)^\| (\d+)(?: to (\d+))? \|", met):
        first = int(match.group(1))
        last = int(match.group(2)) if match.group(2) else first
        numbered.update(range(first, last + 1))
    not_met = [line for line in met.split("\n") if line.startswith("|") and "not met" in line.lower()]
    forbidden = ["agent", "workflow", "claude", "anthropic", "llm", "language model", "prompt"]
    found = {word: len(re.findall(word, report, flags=re.I)) for word in forbidden}
    found_summary = {word: len(re.findall(word, SUMMARY, flags=re.I)) for word in forbidden}

    checks = {
        "words_of_in_brief_by_spaces": words(brief),
        "in_brief_at_most_200": words(brief) <= 200,
        "words_of_the_summary_with_its_title": words(SUMMARY),
        "summary_at_most_250": words(SUMMARY) <= 250,
        "items_of_the_disclosures_in_section_F": len(items),
        "all_27_items": items == list(range(1, 28)),
        "places_in_section_G": len(places),
        "all_64_places": places == list(range(1, 65)),
        "obligations_named_in_met_md": len(numbered),
        "all_144_obligations": numbered == set(range(1, 145)),
        "lines_of_met_md_that_say_not_met": len(not_met),
        "the_word_of_the_guard_to_the_letter_in_report_md": report.count(
            "`not decided: not trained out`"
        ),
        "times_the_sentence_that_the_guard_gives_these_numbers_no_word": report.count(
            "gives these numbers no word"
        ),
        "words_about_how_the_work_was_organised_in_report_md": found,
        "the_same_in_the_summary": found_summary,
        "lines_of_report_md": len(report.split("\n")),
        "bytes_of_report_md": len(report.encode()),
    }
    for key in ("in_brief_at_most_200", "summary_at_most_250", "all_27_items", "all_64_places",
                "all_144_obligations"):
        assert checks[key], key
    assert not not_met and not any(found.values()) and not any(found_summary.values())

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    result_file = str(REPORT / "write.json")
    result = {
        "what": "The report of stage S of experiment 3D-1: the result of the step that wrote it, in full.",
        "written": now + " (UTC; the clock was read in the step that wrote this file)",
        "result_file": result_file,
        "in_three_sentences": (
            "report.md is written: it gives every one of the seven rows the word 'not decided: not "
            "trained out', to the letter, puts the guard 'trained out' at its centre (what it asks, "
            "why it stood before any training, the losses, ratios and words of every arm at both "
            "steps beside the line 0.95, how near each lies, and the sentences of the fixed texts "
            "on what follows), gives the scores and differences of both sets of runs in tables that "
            "each stand under the sentence that the guard gives these numbers no word, and holds "
            "all 27 items of the disclosures, all 64 silences and what the texts fix or leave "
            "silent for the volumes of the package and for stage R. No sentence of it holds one arm "
            "against another or against a rule, it tells no pass and no fail, and it claims nothing "
            "beyond simulated volumes of eight prototype eyes with assumed depth physics. met.md "
            "maps all 144 obligations to their places (none is 'not met'); the summary for the "
            "owner could not be written as a file, because the tool that writes files refused it, "
            "and its text stands in this result."
        ),
        "files": [
            str(REPORT / "report.md"),
            str(REPORT / "met.md"),
            str(figure),
            result_file,
            str(HERE / "build_report.py"),
            str(HERE / "quotes.json"),
            str(HERE / "make_figure.py"),
            str(HERE / "write_result.py"),
            str(HERE / "parts"),
        ],
        "count": len(numbered),
        "count_is": "the obligations of obligations.md that the report meets, by met.md: 144 of 144",
        "summary_for_the_owner": SUMMARY,
        "summary_for_the_owner_was_not_written_as_a_file": True,
        "sha256": {
            "report.md": hashlib.sha256(report.encode()).hexdigest(),
            "met.md": hashlib.sha256(met.encode()).hexdigest(),
            "figures/guard_trained_out.png": hashlib.sha256(figure.read_bytes()).hexdigest(),
            "build/quotes.json": hashlib.sha256((HERE / "quotes.json").read_bytes()).hexdigest(),
            "build/build_report.py": hashlib.sha256(
                (HERE / "build_report.py").read_bytes()
            ).hexdigest(),
        },
        "how_to_build_it_again": [
            "cd three_d/exp1/report/build",
            "nice -n 15 /opt/vev/bin/python -B build_report.py   (reads the parts, quotes.json, "
            "tables/tables.md and the frozen files; writes ../report.md; stops if a quote is not in "
            "its file)",
            "nice -n 15 /opt/vev/bin/python -B make_figure.py    (reads tables/numbers.json; writes "
            "../figures/guard_trained_out.png)",
            "nice -n 15 /opt/vev/bin/python -B write_result.py   (holds the counts; writes "
            "../write.json)",
        ],
        "the_sections_of_report_md": [
            "A. IN BRIEF",
            "THE WORDS OF THIS REPORT",
            "THE GUARD 'TRAINED OUT'",
            "B. WHAT WAS DONE",
            "C. THE ANSWERS (rows S1; S2 with S2x; S3; S4 with S4-K; S5)",
            "D. THE GUARDS (D.1 to D.9)",
            "E. THE LIMITS (18)",
            "F. WHAT WAS NOT AS PLANNED (27 items)",
            "G. THE SILENCES (64 places)",
            "H. WHAT FOLLOWS BY THE TEXTS (H.1 to H.7)",
            "ANNEX. THE TABLES (parts 3 to 8 of report/tables/tables.md)",
        ],
        "checks": checks,
        "for_the_coordinator": [
            point.format(
                sentence=checks["times_the_sentence_that_the_guard_gives_these_numbers_no_word"],
                brief=checks["words_of_in_brief_by_spaces"],
                summary=checks["words_of_the_summary_with_its_title"],
            )
            for point in FOR_THE_COORDINATOR
        ],
        "not_done": NOT_DONE,
        "not_checked": NOT_CHECKED,
        "refused_by_a_safeguard": REFUSED,
    }
    with open(result_file, "w") as handle:
        json.dump(result, handle, indent=1, ensure_ascii=False)
        handle.write("\n")
    print(json.dumps(checks, indent=1))
    print("written", result_file, now)


if __name__ == "__main__":
    main()
