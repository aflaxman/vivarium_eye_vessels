"""Write the read by the letter: by_the_letter.md here, and letter.json and
letter_findings.txt one folder up. Every quoted sentence is first held against its file,
word for word; if one is not found, nothing is written."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SCRATCHPAD = HERE.parents[4]

import findings  # noqa: E402
import quotes  # noqa: E402
import rows  # noqa: E402

CASES = [
    {
        "case": "S4K_largest_vessel_decides",
        "edge": "a guard decides: the largest vessel (section 5, guard 2)",
        "row": "S4-K",
        "planted": "R: K2 0.80, 0.81, 0.82; without the largest 0.70, 0.72, 0.71. N: K2 0.69, 0.70, 0.72; without the largest 0.695, 0.70, 0.725. 2D-V: K2 0.75, 0.76, 0.78; without the largest 0.66, 0.67, 0.68. Every arm trained out, no cut.",
        "texts": ["P5.S4K.pass", "P5.S4K.fail", "P5.g2", "A10.S4K", "A15.3a"],
        "arithmetic": [
            "Wiring, all vessels: d = 0.11, 0.11, 0.10; mean 0.32 / 3 = 0.106667; deviations +0.003333, +0.003333, -0.006667; sum of squares 0.00006667; variance 0.00003333; sd 0.005774. Every d_i above 0, mean above 0.05, mean above 2 sd = 0.011547: counts at +0.05.",
            "Wiring, without the largest: d = 0.005, 0.020, -0.015; mean 0.01 / 3 = 0.003333; deviations +0.001667, +0.016667, -0.018333; sum of squares 0.00061667; variance 0.00030833; sd 0.017559. One d_i is below 0: it does not count. Every d_i is at or below 0.02, but mean + 2 sd = 0.038452 is above 0.02: it does not stay.",
            "Wiring: it counts in one form and not in the other, so no pass (a difference in K counts only in both forms); it does not stay in both forms, so no fail: not decided.",
            "Depth, all vessels: d = 0.05, 0.05, 0.04; mean 0.046667; sd 0.005774: counts at +0.02. Without the largest: d = 0.04, 0.05, 0.03; mean 0.04; deviations 0, +0.01, -0.01; variance 0.0001; sd 0.01; 2 sd = 0.02; mean above 0.02 and above 2 sd: counts. Depth: pass.",
            "Seeds 3 and 4: the wiring half is not decided; in K2 without the largest the test is not decided and the sd is 0.017559. Half the margin of 'counts at +0.05' is 0.025: the sd is not above it. (Half of the bound 0.02 is 0.01, and the sd is above that; the text has 'half the margin' and does not say which. SILENCES 11 (b) takes 0.025, the harder.) No seeds.",
        ],
        "mine": "S4-K: 'wiring: not decided; depth: pass'; no seeds called.",
        "answer": "'wiring: not decided; depth: pass'; seeds called for no row; R-N.K2.without_largest: d 0.005, 0.02, -0.015, mean 0.003333, sd 0.017559, mean + 2 sd 0.038452.",
        "difference": "none",
    },
    {
        "case": "S4_five_seeds_pass",
        "edge": "seeds 3 and 4: called on three seeds, decided on five",
        "row": "S4",
        "planted": "R: L.all 0.62, 0.63, 0.64 and on seeds 3, 4: 0.65, 0.66; U.all 0.41, 0.42, 0.43 and 0.44, 0.45. N with its own thresholds: L.all 0.60, 0.62, 0.60 and 0.61, 0.62; U.all 0.395, 0.405, 0.42 and 0.425, 0.44. N with the thresholds of eye 6006: L.all 0.60, 0.62, 0.605 and 0.615, 0.625; U.all 0.40, 0.41, 0.425 and 0.43, 0.445. Step 11 for S4, arms R and N.",
        "texts": ["P5.S4.pass", "P5.S4.fail", "A15.3a", "P5.seeds", "A15.3b"],
        "arithmetic": [
            "Three seeds, L: d = 0.02, 0.01, 0.04; mean 0.07 / 3 = 0.023333; deviations -0.003333, -0.013333, +0.016667; sum of squares 0.00046667; variance 0.00023333; sd 0.015275. Every d_i above 0 and mean above 0.02, but 2 sd = 0.030551 is above the mean: it does not count. 0.04 does not lie between -0.02 and +0.02: not within. Not decided.",
            "Three seeds, U: d = 0.015, 0.015, 0.010; mean 0.013333, not above 0.02: it does not count. Every d_i between -0.02 and +0.02; sd 0.002887; size of the mean plus 2 sd = 0.019107, at or below 0.02: within.",
            "S4 on three seeds: not 'either counts', not 'both within': not decided. In the score L the test is not decided and the sd 0.015275 is above half the margin, 0.01: seeds 3 and 4 for R and N.",
            "Five seeds, L: d = 0.02, 0.01, 0.04, 0.04, 0.04; mean 0.15 / 5 = 0.03; deviations -0.01, -0.02, +0.01, +0.01, +0.01; sum of squares 0.0008; variance 0.0002; sd 0.014142; 2 sd = 0.028284. Every d_i above 0, mean above 0.02, mean above 2 sd: counts at +0.02.",
            "Five seeds, U: d = 0.015, 0.015, 0.010, 0.015, 0.010; mean 0.013: it does not count. Either counts: pass, decided on five seeds.",
            "With N's thresholds of eye 6006, L on five seeds: d = 0.02, 0.01, 0.035, 0.035, 0.035; mean 0.027; sd 0.011511; 2 sd = 0.023022: counts. The same word: nothing depends on where the threshold was set.",
        ],
        "mine": "S4: 'not decided' on three seeds, seeds 3 and 4 called for R and N; 'pass' on five seeds; the word is 'pass'.",
        "answer": "word_on_three_seeds 'not decided'; seeds called for S4: R, N; word_on_five_seeds 'pass'; word 'pass'; R-N.L.all on five seeds: mean 0.03, sd 0.014142.",
        "difference": "none",
    },
    {
        "case": "S3_pass_in_U_e_U_fails",
        "edge": "S3 and the rate e: the pass is earned in L and in U, e holds on the L marks and not on the U marks",
        "row": "S3",
        "planted": "R: L.all 0.62, 0.63, 0.64; U.all 0.41, 0.42, 0.43; e.L 0.05, 0.06, 0.04; e.U 0.03, 0.22, 0.04. X: L.all 0.55, 0.56, 0.58; U.all 0.40, 0.41, 0.41; e.L 0.10, 0.12, 0.11; e.U 0.09, 0.08, 0.10. Z: L.all 0.45, 0.47, 0.46; U.all 0.30, 0.32, 0.31; e.L 0.30, 0.31, 0.32; e.U 0.20, 0.21, 0.22.",
        "texts": ["A9.pass", "A9.word", "A2.63word", "A2.44b"],
        "arithmetic": [
            "L: R less Z = 0.17, 0.16, 0.18; mean 0.17; sd 0.01: counts at +0.05. X less Z = 0.10, 0.09, 0.12; mean 0.103333; sd 0.015275; 2 sd = 0.030551: counts. The pass holds in L.",
            "U: R less Z = 0.11, 0.10, 0.12; mean 0.11; sd 0.01: counts. X less Z = 0.10, 0.09, 0.10; mean 0.096667; sd 0.005774: counts. The pass holds in U too.",
            "e on the L marks (in every case): Z less X = 0.20, 0.19, 0.21; mean 0.20; sd 0.01: counts at +0. Z less R = 0.25, 0.25, 0.28; mean 0.26; sd 0.017321; 2 sd = 0.034641: counts at +0.",
            "e on the U marks (needed: the pass was earned in U as well): Z less X = 0.11, 0.13, 0.12; mean 0.12; sd 0.01: counts. Z less R = 0.17, -0.01, 0.18: one d_i is not above 0: it does not count.",
            "The word 'shortcut' is not used. The row was decided on three seeds, and the rate e calls none: no seeds.",
        ],
        "mine": "S3: 'pass', earned in L and in U; no 'shortcut'; no seeds.",
        "answer": "'pass'; S3.pass_earned_in L, U; S3.shortcut false; Z-R.e.U: d 0.17, -0.01, 0.18, mean 0.113333, sd 0.106927.",
        "difference": "none",
    },
]


def plain(text: str) -> str:
    text = text.replace("**", "")
    text = re.sub(r"\n\s*>\s?", "\n", text)
    return re.sub(r"\s+", " ", text)


def hold_the_quotes() -> dict[str, str]:
    """Every quote stands in its file; returns the SHA-256 of each file read."""
    texts, digests = {}, {}
    for name, path in quotes.FILES.items():
        raw = (SCRATCHPAD / path).read_bytes()
        texts[name] = plain(raw.decode())
        digests[path] = hashlib.sha256(raw).hexdigest()
    missing = [
        key
        for key, (file, _, words) in quotes.QUOTES.items()
        if plain(words) not in texts[file]
    ]
    if missing:
        raise SystemExit(f"Not found word for word: {missing}")
    used = {key for row in rows.ROWS for key in row[2]}
    used |= {key for keys, _ in rows.FROM_THE_TEXTS for key in keys}
    used |= {key for row in rows.NUMBERS for key in row[2] + row[4]}
    used |= {key for row in rows.WORDS_OF_NUMBER for key in row[1]}
    used |= {key for one in findings.FINDINGS for key in one["place"] + one["texts"]}
    used |= {key for case in CASES for key in case["texts"]}
    unknown = sorted(used - set(quotes.QUOTES))
    if unknown:
        raise SystemExit(f"No such quote: {unknown}")
    return digests


def said(key: str) -> str:
    file, section, words = quotes.QUOTES[key]
    where = {"FORMAT": "FORMAT.md", "SILENCES": "SILENCES.md"}.get(file, file)
    return f'"{words}" ({where}, {section})'


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def the_table() -> list[str]:
    lines = [
        "| place in the format | what it says | the sentence of the texts | verdict | SILENCES.md, findings |",
        "|---|---|---|---|---|",
    ]
    for place, says, keys, verdict, listed in rows.ROWS:
        of_texts = "<br>".join(cell(said(key)) for key in keys)
        lines.append(
            f"| {cell(place)} | {cell(says)} | {of_texts} | {verdict} | {cell(listed)} |"
        )
    return lines


def finding_as_text(one: dict) -> list[str]:
    place = [said(key) for key in one["place"]]
    if "place_words" in one:
        place.append(one["place_words"])
    lines = [f"FINDING {one['number']}. {one['title']}", f"Kind: {one['kind']}.", "Place:"]
    lines += [f"  {entry}" for entry in place]
    lines.append("The texts:")
    lines += [f"  {said(key)}" for key in one["texts"]]
    lines.append(f"Which word, and which way: {one['word']}")
    lines.append(f"Direction: {one['direction']}.")
    lines.append(
        f"It can change a word (the word of a row; in finding 3 the word 'anatomy' and the name of N): {'yes' if one['changes_a_word'] else 'no'}."
    )
    lines.append(f"A made-up example: {one['example']}")
    lines.append(f"The change proposed: {one['change']}")
    return lines


def one_line(one: dict) -> str:
    places = sorted(
        {f"{quotes.QUOTES[key][0]} {quotes.QUOTES[key][1]}" for key in one["place"]}
    )
    where = "; ".join(places) if places else "FORMAT 2.9, 1.2, 1.7"
    return (
        f"{one['number']}. {one['title']} [{where}] {one['kind']}; "
        f"{'changes a word' if one['changes_a_word'] else 'no word of a row'}: {one['direction']}"
    )


def main() -> int:
    digests = hold_the_quotes()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdicts: dict[str, int] = {}
    for row in rows.ROWS:
        verdicts[row[3]] = verdicts.get(row[3], 0) + 1
    tie = quotes.QUOTES["A2.tie"]

    md = [
        "# The format of the reading, held against the fixed texts by the letter",
        "",
        f"Written {now} (the clock was read in the step that wrote this file). The format is "
        "`three_d/exp1/reading/records/FORMAT.md`, part 2, with `SILENCES.md` beside it; the "
        "texts are the protocol (version 2), addendum 1 and addendum 2, the later holding "
        "where they differ, and the coordinator's amendments as far as addendum 2 took them "
        "in. No record of the queue was opened and no score exists. Every sentence in quotation "
        "marks was found in its file, word for word, before this file was written (line breaks "
        "and the marks of bold type and of a quoted block left out).",
        "",
        f'The tie rule (addendum 2, head): "{tie[2]}"',
        "",
        "The digests of the files read:",
        "",
    ]
    md += [f"- `{path}`: {digest}" for path, digest in digests.items()]
    md += [
        "",
        f"Places held against the texts: {len(rows.ROWS)}. "
        + "; ".join(f"{count} '{verdict}'" for verdict, count in sorted(verdicts.items()))
        + f". Findings: {len(findings.FINDINGS)}, of which "
        f"{sum(one['changes_a_word'] for one in findings.FINDINGS)} can change a word (the word of a row; in finding 3 the word 'anatomy' and the name of N in a sentence). "
        "A verdict is of the place as the format has it; where a finding speaks of the place, "
        "the last column names it.",
        "",
        "## 1. From the format to the texts",
        "",
    ]
    md += the_table()
    md += [
        "",
        "## 2. From the texts to the format",
        "",
        "Every sentence that asks something of the reading, and where the format carries it. "
        "What is the report's or the harness's to do is said so.",
        "",
        "| the sentences of the texts | where the format carries them, or whose they are |",
        "|---|---|",
    ]
    for keys, where in rows.FROM_THE_TEXTS:
        md.append(f"| {'<br>'.join(cell(said(key)) for key in keys)} | {cell(where)} |")
    md += [
        "",
        "## 3. The numbers",
        "",
        "| comparisons | m | where m stands | b | where b stands | how the tests are read |",
        "|---|---|---|---|---|---|",
    ]
    for names, m, of_m, b, of_b, how in rows.NUMBERS:
        md.append(
            f"| {cell(names)} | {m} | {'<br>'.join(cell(said(k)) for k in of_m) or 'no sentence'} "
            f"| {b} | {'<br>'.join(cell(said(k)) for k in of_b) or 'no sentence'} | {cell(how)} |"
        )
    md += [
        "",
        "The words of number:",
        "",
        "| the format | the words of the text | verdict |",
        "|---|---|---|",
    ]
    for what, keys, verdict in rows.WORDS_OF_NUMBER:
        md.append(
            f"| {cell(what)} | {'<br>'.join(cell(said(k)) for k in keys)} | {verdict} |"
        )
    md += [
        "",
        "## 4. Three cases by hand",
        "",
        "Each was worked from the fixed texts and from the planted numbers (`cases.json`; the "
        "table `BASE` of `make_records.py`) before its answer was opened; "
        "`arithmetic_of_the_three_cases.py` holds the arithmetic again with exact fractions.",
        "",
    ]
    for case in CASES:
        md += [f"### {case['case']} ({case['edge']})", "", f"Planted: {case['planted']}", ""]
        md += ["The texts:", ""] + [f"- {said(key)}" for key in case["texts"]] + [""]
        md += [f"- {line}" for line in case["arithmetic"]]
        md += [
            "",
            f"By the texts: {case['mine']}",
            "",
            f"The answer by construction: {case['answer']}",
            "",
            f"Difference: {case['difference']}.",
            "",
        ]
    md += ["## 5. The findings", ""]
    for one in findings.FINDINGS:
        text = finding_as_text(one)
        md += [f"### {text[0]}", ""] + [
            line if line.startswith("  ") else line for line in text[1:]
        ]
        md.append("")
    md += ["## 6. For the coordinator", ""] + [
        f"- {line}" for line in findings.FOR_THE_COORDINATOR
    ]
    md += (
        ["", "## 7. Not checked", ""] + [f"- {line}" for line in findings.NOT_CHECKED] + [""]
    )
    (HERE / "by_the_letter.md").write_text("\n".join(md))

    txt = [
        "The findings of the read by the letter of FORMAT.md and SILENCES.md",
        f'Written {now}. The tie rule (addendum 2, head): "{tie[2]}"',
        "",
    ]
    for one in findings.FINDINGS:
        txt += finding_as_text(one) + [""]
    (HERE.parent / "letter_findings.txt").write_text("\n".join(txt))

    result = {
        "what": "the format of the reading of experiment 3D-1 held against the fixed texts, place by place",
        "written": now,
        "tie_rule": {"file": tie[0], "section": tie[1], "words": tie[2]},
        "files_read_sha256": digests,
        "places_read": len(rows.ROWS),
        "verdicts": verdicts,
        "findings_that_would_change_a_word": sum(
            one["changes_a_word"] for one in findings.FINDINGS
        ),
        "findings": [
            {
                **{k: v for k, v in one.items() if k not in ("place", "texts")},
                "place": [
                    {
                        "file": quotes.QUOTES[k][0],
                        "section": quotes.QUOTES[k][1],
                        "words": quotes.QUOTES[k][2],
                    }
                    for k in one["place"]
                ],
                "texts": [
                    {
                        "file": quotes.QUOTES[k][0],
                        "section": quotes.QUOTES[k][1],
                        "words": quotes.QUOTES[k][2],
                    }
                    for k in one["texts"]
                ],
                "in_one_line": one_line(one),
            }
            for one in findings.FINDINGS
        ],
        "from_the_format_to_the_texts": [
            {
                "place": place,
                "says": says,
                "texts": [
                    {
                        "file": quotes.QUOTES[k][0],
                        "section": quotes.QUOTES[k][1],
                        "words": quotes.QUOTES[k][2],
                    }
                    for k in keys
                ],
                "verdict": verdict,
                "silences_and_findings": listed,
            }
            for place, says, keys, verdict, listed in rows.ROWS
        ],
        "from_the_texts_to_the_format": [
            {
                "texts": [
                    {
                        "file": quotes.QUOTES[k][0],
                        "section": quotes.QUOTES[k][1],
                        "words": quotes.QUOTES[k][2],
                    }
                    for k in keys
                ],
                "carried": where,
            }
            for keys, where in rows.FROM_THE_TEXTS
        ],
        "numbers": [
            {
                "comparisons": names,
                "m": m,
                "m_from": [list(quotes.QUOTES[k]) for k in of_m],
                "b": b,
                "b_from": [list(quotes.QUOTES[k]) for k in of_b],
                "read": how,
            }
            for names, m, of_m, b, of_b, how in rows.NUMBERS
        ],
        "words_of_number": [
            {
                "format": what,
                "texts": [list(quotes.QUOTES[k]) for k in keys],
                "verdict": verdict,
            }
            for what, keys, verdict in rows.WORDS_OF_NUMBER
        ],
        "three_cases_by_hand": [
            {**case, "texts": [list(quotes.QUOTES[k]) for k in case["texts"]]}
            for case in CASES
        ],
        "for_the_coordinator": findings.FOR_THE_COORDINATOR,
        "not_checked": findings.NOT_CHECKED,
        "refused_by_a_safeguard": "nothing",
        "files": {
            "table": str(HERE / "by_the_letter.md"),
            "findings_as_plain_text": str(HERE.parent / "letter_findings.txt"),
            "quotes": str(HERE / "quotes.py"),
            "arithmetic": [
                str(HERE / "arithmetic_of_the_three_cases.py"),
                str(HERE / "arithmetic_of_the_examples.py"),
            ],
        },
    }
    (HERE.parent / "letter.json").write_text(json.dumps(result, indent=1))
    print(now, len(rows.ROWS), "places;", len(findings.FINDINGS), "findings;", verdicts)
    for one in findings.FINDINGS:
        print(one_line(one))
    return 0


if __name__ == "__main__":
    sys.exit(main())
