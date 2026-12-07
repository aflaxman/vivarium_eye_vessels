"""Planted faults: each is one change of the text of a making, of a kind that a tired
maker makes. A fault is tried on every made-up case, in a copy of the making that lives
in memory only; no file of a making is changed.

    faults.py            # tries every fault of both makings, writes faults.json

A fault is noticed by a case when the changed making gives another word or another
number there than the making as it stands (by the rule of the harness: words the same,
numbers to 1e-9). ``by_the_answer`` says whether the answer by construction of a case
notices it too, without the other making.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import tools

COUNTS_A = "    return all(x > 0 for x in d) and mean > m and mean > 0 and mean * mean > 4 * variance"
STAYS = (
    "    return all(x <= b for x in d) and b - mean >= 0 and 4 * variance <= (b - mean) ** 2"
)

# (name, the kind of fault, old text, new text)
FAULTS_A: list[tuple[str, str, str, str]] = [
    (
        "a01",
        "a comparison turned loose: a mean at its margin counts",
        COUNTS_A,
        COUNTS_A.replace("mean > m", "mean >= m"),
    ),
    (
        "a02",
        "a comparison turned loose: a d_i of exactly 0 counts",
        COUNTS_A,
        COUNTS_A.replace("x > 0", "x >= 0"),
    ),
    (
        "a03",
        "a comparison turned loose: a mean at twice the sd counts",
        COUNTS_A,
        COUNTS_A.replace("mean * mean > 4", "mean * mean >= 4"),
    ),
    (
        "a04",
        "a comparison turned strict: a d_i at b does not stay",
        STAYS,
        STAYS.replace("x <= b", "x < b"),
    ),
    (
        "a05",
        "n for n - 1 in the standard deviation",
        "variance = sum(((one - mean) ** 2 for one in numbers), Fraction(0)) / (len(d) - 1)",
        "variance = sum(((one - mean) ** 2 for one in numbers), Fraction(0)) / len(d)",
    ),
    (
        "a06",
        "'both' for 'either' in the pass of S4",
        "    if of_l.counts or of_u.counts:",
        "    if of_l.counts and of_u.counts:",
    ),
    (
        "a07",
        "'both' for 'either' in the fail of S2",
        '    if any(\n        c[f"H-R.{score}.all"].counts',
        '    if all(\n        c[f"H-R.{score}.all"].counts',
    ),
    (
        "a08",
        "the capillary row of S1 not read",
        '    if all(c[f"R-rule.{number}"].counts for number in S1_NUMBERS):',
        '    if all(c[f"R-rule.{score}.all"].counts for score in LUMEN_SCORES):',
    ),
    (
        "a09",
        "a guard left out: the wiring of S4-K passes on K2 with the largest vessel alone",
        "    if all(one.counts for one in wiring):",
        "    if wiring[0].counts:",
    ),
    (
        "a10",
        "a margin from the neighbouring row: S5 counts at 0.05",
        '            f"R-2D-V.{score}",\n            "R",\n            "2D-V",\n            score,\n            TWO_HUNDREDTHS,',
        '            f"R-2D-V.{score}",\n            "R",\n            "2D-V",\n            score,\n            FIVE_HUNDREDTHS,',
    ),
    (
        "a11",
        "the rate e not read on the U marks",
        '    marks = ["L"] + (["U"] if "U" in earned else [])',
        '    marks = ["L"]',
    ),
    (
        "a12",
        "seeds 3 and 4 called at a spread above the margin, not above half of it",
        "            if 4 * variance > one.margin * one.margin:",
        "            if variance > one.margin * one.margin:",
    ),
    (
        "a13",
        "seeds 3 and 4 called by a difference that is decided",
        "        if three[one.name].not_decided and variance is not None:",
        "        if variance is not None:",
    ),
    (
        "a14",
        "the rate e calls seeds 3 and 4",
        '        Asked(f"Z-{arm}.e.{score}", "Z", arm, f"e.{score}", NOUGHT)',
        '        Asked(f"Z-{arm}.e.{score}", "Z", arm, f"e.{score}", NOUGHT, None, None, True)',
    ),
    (
        "a15",
        "a cut arm: with X cut and R less Z counting the word is plain 'not decided'",
        "        return X_WAS_CUT",
        "        return NOT_DECIDED",
    ),
    (
        "a16",
        "a cut arm is held to the guard 'trained out'",
        "    arms = tuple(arm for arm in TABLE[row].arms if not records.cut_whole(arm))",
        "    arms = TABLE[row].arms",
    ),
    (
        "a17",
        "the wrong scorer: the second scorer's file is read",
        '        held = as_dict(loaded(runs / "scores.json"))',
        '        held = as_dict(loaded(runs / "scores_second.json"))',
    ),
    (
        "a18",
        "a guard left out: not trained out at 4,000 steps is given a word",
        '    elif steps == STEPS_OF_THE_TWIN and "not trained out" in at_4000:',
        "    elif False:",
    ),
    (
        "a19",
        "five seeds change a word that three seeds decided",
        "    trained = called and five is not None",
        "    trained = five is not None",
    ),
    (
        "a20",
        "a guard left out: K2 passes S5 in its first form alone",
        '    if all(c[f"R-2D-V.{form}"].counts for form in K2_FORMS):',
        '    if c["R-2D-V.K2"].counts:',
    ),
    (
        "a21",
        "S3 passes with R less Z in one score and X less Z in the other",
        '    return [s for s in LUMEN_SCORES if c[f"R-Z.{s}.all"].counts and c[f"X-Z.{s}.all"].counts]',
        '    r = [s for s in LUMEN_SCORES if c[f"R-Z.{s}.all"].counts]\n'
        '    return r if any(c[f"X-Z.{s}.all"].counts for s in LUMEN_SCORES) else []',
    ),
    (
        "a22",
        "'either' for 'both' in the fail of S3",
        '    if all(c[f"R-Z.{score}.all"].stays for score in LUMEN_SCORES):',
        '    if any(c[f"R-Z.{score}.all"].stays for score in LUMEN_SCORES):',
    ),
    (
        "a23",
        "the fail of S1 takes H from the other score",
        '        if c[f"R-rule.{score}.all"].stays and c[f"H-rule.{score}.all"].counts',
        '        if c[f"R-rule.{score}.all"].stays\n'
        '        and any(c[f"H-rule.{s}.all"].counts for s in LUMEN_SCORES)',
    ),
    (
        "a24",
        "a condition left out: S2 passes where H is no ceiling",
        '    if all(c[f"H-R.{score}.all"].stays and ceiling_of_s2(c, score) for score in LUMEN_SCORES):',
        '    if all(c[f"H-R.{score}.all"].stays for score in LUMEN_SCORES):',
    ),
    (
        "a25",
        "a guard left out: an arm without its twin is given a word",
        '    if any(word not in ("trained out", "not trained out") for word in asked):',
        "    if False:",
    ),
    (
        "a26",
        "a guard left out: the word from 2,000 steps where an arm is not trained out",
        '    steps = STEPS_OF_THE_TWIN if "not trained out" in at_2000 else STEPS',
        "    steps = STEPS",
    ),
    (
        "a27",
        "'either' for 'both': depth hurts in one form of K2",
        "    elif all(one.counts_below for one in depth):",
        "    elif any(one.counts_below for one in depth):",
    ),
    (
        "a28",
        "a seed whose score is no number is left out and the others are tested",
        "    mean = mean_or_none(d)\n    variance = None\n    if mean is not None and len(d) >= 2:",
        "    mean = mean_or_none(numbers)\n    variance = None\n    d = numbers\n    if mean is not None and len(d) >= 2:",
    ),
    (
        "a29",
        "S5 reads 2D-P as well (the rule before addendum 1)",
        '    found = [label for label in LABELS if c[f"R-2D-V.{label}"].counts]',
        "    found = [\n        label\n        for label in LABELS\n"
        '        if c[f"R-2D-V.{label}"].counts and c[f"R-2D-P.{label}"].counts\n    ]',
    ),
    (
        "a30",
        "the best rule chosen by its score on the test eyes",
        "        rule = self.best_rule.get(number)\n        return rule if isinstance(rule, str) else None",
        "        held = {\n"
        "            k: exact(as_dict(v).get(number))\n"
        "            for k, v in self.rules.items()\n"
        '            if k.startswith("rule") and k.endswith("_" + number)\n'
        "        }\n"
        "        held = {k: v for k, v in held.items() if v is not None}\n"
        '        return max(held, key=held.get).split("_")[0] if held else None',
    ),
    (
        "a31",
        "'within' by the size of the sum, the easier reading",
        "    return bool(found.within)\n",
        "    return bool(found.within_by_the_size_of_the_sum)\n",
    ),
    (
        "a32",
        "the rate e read on three seeds where five decide",
        '        beside = "2D-P" in (asked.first.split(".")[0], asked.second.split(".")[0])',
        '        beside = "2D-P" in (asked.first.split(".")[0], asked.second.split(".")[0])\n'
        '        beside = beside or asked.score.startswith("e.")',
    ),
    (
        "a33",
        "a half of S4-K that was decided on three seeds calls with the other",
        "        asks = [one for one in table.asks if one.calls and one.half in open_halves]",
        "        asks = [one for one in table.asks if one.calls and open_halves]",
    ),
    (
        "a34",
        "S2x calls seeds 3 and 4",
        'ROWS_THAT_CALL_NO_SEEDS = ("S2x",)',
        "ROWS_THAT_CALL_NO_SEEDS = ()",
    ),
    (
        "a35",
        "seeds 3 and 4: the halves of S4-K not read, so S4-K calls none",
        '    if row == "S4-K":\n        open_halves',
        '    if row == "S4-K" and False:\n        open_halves',
    ),
    (
        "a36",
        "seeds 3 and 4: the differences of S5 do not call",
        '            score,\n            TWO_HUNDREDTHS,\n            TWO_HUNDREDTHS,\n            "stays",\n            True,',
        '            score,\n            TWO_HUNDREDTHS,\n            TWO_HUNDREDTHS,\n            "stays",\n            False,',
    ),
    (
        "a37",
        "seeds 3 and 4: the differences of S1 do not call",
        '            number,\n            FIVE_HUNDREDTHS,\n            TWO_HUNDREDTHS,\n            "stays",\n            True,',
        '            number,\n            FIVE_HUNDREDTHS,\n            TWO_HUNDREDTHS,\n            "stays",\n            False,',
    ),
    (
        "a38",
        "seeds 3 and 4: the differences of S2 do not call",
        '            FIVE_HUNDREDTHS,\n            FIVE_HUNDREDTHS,\n            "stays",\n            True,',
        '            FIVE_HUNDREDTHS,\n            FIVE_HUNDREDTHS,\n            "stays",\n            False,',
    ),
    (
        "a39",
        "a word of the reading under the guard: the word with the thresholds of eye 6006",
        '    with_eye_6006 = about.guard or word_of_s4(c, about.x_cut, ending=".eye6006")',
        '    with_eye_6006 = word_of_s4(c, about.x_cut, ending=".eye6006")',
    ),
    (
        "a40",
        "seeds 3 and 4 called for the arms of another row (S3 without X)",
        '    "S3": Row(("R", "Z", "X"), ASKED_OF_S3, word_of_s3, extra_of_s3),',
        '    "S3": Row(("R", "Z"), ASKED_OF_S3, word_of_s3, extra_of_s3),',
    ),
    (
        "a41",
        "a guard left out: the sentences of a word are said beside the guard's word",
        "        if applies and (always or about.guard is None):",
        "        if applies:",
    ),
]

COUNTS_B = COUNTS_A
VARIANCE_B = "    return sum(((x - mean) ** 2 for x in d), Fraction(0)) / (len(d) - 1)"

FAULTS_B: list[tuple[str, str, str, str]] = [
    (
        "b01",
        "a comparison turned loose: a mean at its margin counts",
        COUNTS_B,
        COUNTS_B.replace("mean > m", "mean >= m"),
    ),
    (
        "b02",
        "a comparison turned loose: a d_i of exactly 0 counts",
        COUNTS_B,
        COUNTS_B.replace("x > 0", "x >= 0"),
    ),
    (
        "b03",
        "a comparison turned loose: a mean at twice the sd counts",
        COUNTS_B,
        COUNTS_B.replace("mean * mean > 4", "mean * mean >= 4"),
    ),
    (
        "b04",
        "a comparison turned strict: a d_i at b does not stay",
        STAYS,
        STAYS.replace("x <= b", "x < b"),
    ),
    (
        "b05",
        "n for n - 1 in the standard deviation",
        VARIANCE_B,
        VARIANCE_B.replace("(len(d) - 1)", "len(d)"),
    ),
    (
        "b06",
        "'both' for 'either' in the pass of S4",
        "    if lumen.counts or under.counts:",
        "    if lumen.counts and under.counts:",
    ),
    (
        "b07",
        "'both' for 'either' in the fail of S2",
        "    fails = any(counts[s] and ceiling[s] for s in SCORES_OF_LUMEN)",
        "    fails = all(counts[s] and ceiling[s] for s in SCORES_OF_LUMEN)",
    ),
    (
        "b08",
        "the capillary row of S1 not read",
        '    passes = all(held[f"R-rule.{n}"].counts for n in NUMBERS_OF_A_RULE)',
        '    passes = all(held[f"R-rule.{s}.all"].counts for s in SCORES_OF_LUMEN)',
    ),
    (
        "b09",
        "a guard left out: the wiring of S4-K passes on K2 with the largest vessel alone",
        "    if all_vessels.counts and without.counts:\n        wiring = PASS",
        "    if all_vessels.counts:\n        wiring = PASS",
    ),
    (
        "b10",
        "a margin from the neighbouring row: S5 counts at 0.05",
        '        Compared(f"R-2D-V.{x}", R, V, x, M_02, M_02, "stays", True) for x in LABELS + K2_FORMS',
        '        Compared(f"R-2D-V.{x}", R, V, x, M_05, M_02, "stays", True) for x in LABELS + K2_FORMS',
    ),
    (
        "b11",
        "the rate e not read on the U marks",
        '        marks = ["L"] + (["U"] if "U" in earned_in else [])',
        '        marks = ["L"]',
    ),
    (
        "b12",
        "seeds 3 and 4 called at a spread above the margin, not above half of it",
        "    return variance is not None and 4 * variance > m * m",
        "    return variance is not None and variance > m * m",
    ),
    (
        "b13",
        "seeds 3 and 4 called by a difference that is decided",
        "        and held[compared.name].not_decided\n",
        "",
    ),
    (
        "b14",
        "the rate e calls seeds 3 and 4",
        '        Compared(f"Z-{a.arm}.e.{s}", Z, a, f"e.{s}", M_0, None, None, False)',
        '        Compared(f"Z-{a.arm}.e.{s}", Z, a, f"e.{s}", M_0, None, None, True)',
    ),
    (
        "b15",
        "a cut arm: with X cut and R less Z counting the word is plain 'not decided'",
        "        word = WORD_X_WAS_CUT",
        "        word = NOT_DECIDED",
    ),
    (
        "b16",
        "a cut arm is held to the guard 'trained out'",
        "    return tuple(a for a in ARMS_OF[row] if not records.cut_whole(a))",
        "    return ARMS_OF[row]",
    ),
    (
        "b17",
        "the wrong scorer: the second scorer's file is read",
        '            scores=loaded(runs / "scores.json"),',
        '            scores=loaded(runs / "scores_second.json"),',
    ),
    (
        "b18",
        "a guard left out: not trained out at 4,000 steps is given a word",
        '        if any(records.word_of("at_4000", a) == NOT_TRAINED_OUT for a in arms):',
        "        if False:",
    ),
    (
        "b19",
        "five seeds change a word that three seeds decided",
        "    trained = called and five is not None",
        "    trained = five is not None",
    ),
    (
        "b20",
        "a guard left out: K2 passes S5 in its first form alone",
        '    counts["K2"] = k2.counts and without.counts',
        '    counts["K2"] = k2.counts',
    ),
    (
        "b21",
        "S3 passes with R less Z in one score and X less Z in the other",
        '    earned_in = [s for s in r_counts if held[f"X-Z.{s}.all"].counts]',
        '    earned_in = (\n        r_counts if any(held[f"X-Z.{s}.all"].counts for s in SCORES_OF_LUMEN) else []\n    )',
    ),
    (
        "b22",
        "'either' for 'both' in the fail of S3",
        '    fails = all(held[f"R-Z.{s}.all"].stays for s in SCORES_OF_LUMEN)',
        '    fails = any(held[f"R-Z.{s}.all"].stays for s in SCORES_OF_LUMEN)',
    ),
    (
        "b23",
        "the fail of S1 takes H from the other score",
        '        if held[f"R-rule.{s}.all"].stays and held[f"H-rule.{s}.all"].counts',
        '        if held[f"R-rule.{s}.all"].stays\n'
        '        and any(held[f"H-rule.{t}.all"].counts for t in SCORES_OF_LUMEN)',
    ),
    (
        "b24",
        "a condition left out: S2 passes where H is no ceiling",
        "    passes = all(stays[s] and ceiling[s] for s in SCORES_OF_LUMEN)",
        "    passes = all(stays[s] for s in SCORES_OF_LUMEN)",
    ),
    (
        "b25",
        "a guard left out: an arm without its twin is given a word",
        '    if any(records.word_of("at_2000", a) not in known for a in arms):',
        "    if False:",
    ),
    (
        "b26",
        "a guard left out: the word from 2,000 steps where an arm is not trained out",
        "    return STEPS_AGAIN if late else STEPS",
        "    return STEPS",
    ),
    (
        "b27",
        "'either' for 'both': depth hurts in one form of K2",
        "    elif all_vessels.counts_minus and without.counts_minus:",
        "    elif all_vessels.counts_minus or without.counts_minus:",
    ),
    (
        "b28",
        "a seed whose score is no number is left out and the others are tested",
        "    complete = len(whole) == len(d)",
        "    complete = True",
    ),
    (
        "b29",
        "S5 reads 2D-P as well (the rule before addendum 1)",
        '    counts = {x: held[f"R-2D-V.{x}"].counts for x in LABELS}',
        '    counts = {\n        x: held[f"R-2D-V.{x}"].counts and held[f"R-2D-P.{x}"].counts for x in LABELS\n    }',
    ),
    (
        "b30",
        "the best rule chosen by its score on the test eyes",
        '        best = self.best_rule.get(of_number)\n        return f"{best}_{of_number}" if isinstance(best, str) and best else None',
        "        held = {\n"
        "            k: number(inside(v, of_number))\n"
        "            for k, v in self.rules_main.items()\n"
        '            if k.startswith("rule") and k.endswith("_" + of_number)\n'
        "        }\n"
        "        held = {k: v for k, v in held.items() if v is not None}\n"
        "        return max(held, key=held.get) if held else None",
    ),
    (
        "b31",
        "'within' by the size of the sum, the easier reading",
        "    word = word_of_s4(lumen, under, lambda h: h.within)\n",
        "    word = word_of_s4(lumen, under, lambda h: h.within_by_the_size_of_the_sum)\n",
    ),
    (
        "b32",
        "the rate e read on three seeds where five decide",
        "    if compared.beside:\n        seeds, steps = THREE_SEEDS, STEPS",
        '    if compared.beside or compared.score.startswith("e."):\n        seeds, steps = THREE_SEEDS, STEPS',
    ),
    (
        "b33",
        "a half of S4-K that was decided on three seeds calls with the other",
        "        and compared.half in halves\n",
        "",
    ),
    (
        "b34",
        "S2x calls seeds 3 and 4",
        '    if row == "S2x":\n        return False',
        '    if row == "S2x":\n        pass',
    ),
    (
        "b35",
        "seeds 3 and 4: the halves of S4-K not read, so S4-K calls none",
        '    if row == "S4-K":\n        halves = tuple(',
        '    if row == "S4-K" and False:\n        halves = tuple(',
    ),
    (
        "b36",
        "seeds 3 and 4: the differences of S5 do not call",
        '        Compared(f"R-2D-V.{x}", R, V, x, M_02, M_02, "stays", True) for x in LABELS + K2_FORMS',
        '        Compared(f"R-2D-V.{x}", R, V, x, M_02, M_02, "stays", False) for x in LABELS + K2_FORMS',
    ),
    (
        "b37",
        "seeds 3 and 4: the differences of S1 do not call",
        '        Compared(f"R-rule.{n}", R, RULE, n, M_05, M_02, "stays", True)',
        '        Compared(f"R-rule.{n}", R, RULE, n, M_05, M_02, "stays", False)',
    ),
    (
        "b38",
        "seeds 3 and 4: the differences of S2 do not call",
        '        Compared(f"H-R.{s}.all", H, R, f"{s}.all", M_05, M_05, "stays", True)',
        '        Compared(f"H-R.{s}.all", H, R, f"{s}.all", M_05, M_05, "stays", False)',
    ),
    (
        "b39",
        "a guard left out: the sentences of a word are said beside the guard's word",
        "        if view.row in rows and not (guarded and kind == BY_WORD) and applies(view)",
        "        if view.row in rows and applies(view)",
    ),
    (
        "b40",
        "seeds 3 and 4 called for the arms of another row (S3 without X)",
        '    "S3": ("R", "Z", "X"),',
        '    "S3": ("R", "Z"),',
    ),
]


def tried(making: str, faults: list[tuple[str, str, str, str]]) -> dict[str, Any]:
    path = tools.HERE / making / "read.py"
    source = path.read_text()
    kept = tools.Kept()
    cases = list(tools.cases())
    texts = {case: tools.bundle(case) for case in cases}
    parsed = {
        case: {
            name: json.loads(text) for name, text in held.items() if name.endswith(".json")
        }
        for case, held in texts.items()
    }
    answers = {
        case: json.loads((tools.RECORDS / "answers" / f"{case}.json").read_text())
        for case in cases
    }

    def run(module: Any, case: str) -> dict[str, Any]:
        # the parsed files are handed over: the same content, read once
        module.loaded = lambda path: parsed[case].get(path.below)
        return tools.read_by(module, texts[case], kept)

    as_it_stands = tools.loaded_source(source, f"{making}_as_it_stands", path)
    reference = {case: run(as_it_stands, case) for case in cases}
    # where the making as it stands differs from an answer, a fault is noticed by that
    # answer only if it changes what differs
    against = {
        case: tools.against_the_answer(reference[case], answers[case]) for case in cases
    }
    found: dict[str, Any] = {}
    for name, kind, old, new in faults:
        if source.count(old) != 1:
            found[name] = {
                "kind": kind,
                "planted": False,
                "why": f"{source.count(old)} places",
            }
            print(name, "NOT PLANTED:", source.count(old), "places", flush=True)
            continue
        module = tools.loaded_source(source.replace(old, new), f"{making}_{name}", path)
        words, numbers, by_the_answer = [], [], []
        for case in cases:
            given = run(module, case)
            differs = tools.differences(reference[case], given)
            if not differs:
                continue
            word_differs = any(
                tools.differences(reference[case][row].get("word"), given[row].get("word"))
                for row in tools.ROWS
            )
            (words if word_differs else numbers).append(case)
            if tools.against_the_answer(given, answers[case]) != against[case]:
                by_the_answer.append(case)
        kept.save()
        found[name] = {
            "kind": kind,
            "planted": True,
            "noticed": bool(words or numbers),
            "cases_where_a_word_changes": words,
            "cases_where_only_something_else_changes": numbers,
            "cases_where_the_answer_by_construction_notices": by_the_answer,
        }
        print(
            name,
            "noticed" if words or numbers else "NOT NOTICED",
            f"| word in {len(words)} | else in {len(numbers)} | by the answer in {len(by_the_answer)} |",
            kind,
            flush=True,
        )
    return found


def main() -> int:
    which = sys.argv[1] if len(sys.argv) > 1 else "ab"
    held = (
        json.loads((tools.HERE / "faults.json").read_text())
        if (tools.HERE / "faults.json").exists()
        else {}
    )
    if "a" in which:
        held["a"] = tried("a", FAULTS_A)
    if "b" in which:
        held["b"] = tried("b", FAULTS_B)
    (tools.HERE / "faults.json").write_text(json.dumps(held, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
