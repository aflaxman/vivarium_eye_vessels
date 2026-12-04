"""Second builder, 14:30 UTC (run once; kept for the record): the answer's own account of what the second builder changed in the answer generator, brought up to the last change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rep(t: str, old: str, new: str) -> str:
    assert t.count(old) == 1, (t.count(old), old[:70])
    return t.replace(old, new)


p = ROOT / "answer_src.md"
t = p.read_text()
t = rep(t, "(2) By the second builder at 14:10 UTC, after it had seen the tables: three forms were ADDED for outcomes of the addendum that the first builder's forms left unworded (the rate effect on a test of which one k was run; the sentence that section 5 of the addendum fixes for a rate effect that reads; the last item of section 5, what the second experiment's check wrote, held against five labels on ROSE-1 superficial and Giarratano), and the heading on one draw now names the test on which the note measured it.",
        "(2) By the second builder between 14:09 and 14:30 UTC, after it had seen the tables: four forms were ADDED for outcomes that the first builder's forms left unworded (the rate effect on a test of which one k was run at both rates; the sentence that section 5 of the addendum fixes for a rate effect that reads; the last item of section 5, what the second experiment's check wrote, held against five labels on ROSE-1 superficial and Giarratano; a k at which training from scratch was run and no start, which the budget rule made of k = 1 on ROSE-1 superficial), and the heading on one draw now names the test on which the note measured it.")
p.write_text(t)

p = ROOT / "answer_after.md"
t = p.read_text()
t = rep(t, "- 14:09 to 14:15 `code/fe_answer.py` (the first builder's file: `logs/fe_answer_before_the_second_builder.py`), six places. Three forms of words ADDED to section 5 for outcomes that had none: the rate effect on a test of which one k was run (the first builder's function said nothing with fewer than two k, so ROSE-1 superficial and Giarratano had no line on the rate); the sentence that section 5 of the addendum fixes for a rate effect that reads (\"the first test's unequal difference holds a rate effect of that size\"); the last item of section 5 of the addendum (what the second experiment's check wrote, held against five labels), filled by counting the statements of the sets.",
        "- 14:09 to 14:30 `code/fe_answer.py` (the first builder's file: `logs/fe_answer_before_the_second_builder.py`; three small scripts that made part of the changes are kept, `code/fe_fill_2.py` to `fe_fill_4.py`). Four forms of words ADDED to section 5 for outcomes that had none: the rate effect on a test of which one k was run at both rates (the first builder's function said nothing with fewer than two k, so ROSE-1 superficial and Giarratano had no line on the rate); the sentence that section 5 of the addendum fixes for a rate effect that reads (\"the first test's unequal difference holds a rate effect of that size\"); the last item of section 5 of the addendum (what the second experiment's check wrote, held against five labels), filled by counting the statements of the sets; and a k at which training from scratch was run and no start (the first builder's forms said \"not run\" of every set there).")
t = rep(t, "One function for section 10 (what `fe_second.py` found).",
        "For the tables of section 4: a row for a single arm, the mark ‡ beside a set of the project, a heading above each table \"start by rate\" of ROSE-1 superficial and Giarratano, and a k without a start is left out of the overview. One function for section 10 (what `fe_second.py` found).")
p.write_text(t)
print("filled")
