"""Applies the mends of section C to report/build/parts/40_answers.md.  Each old text must stand exactly once."""
from pathlib import Path

PART = Path(__file__).resolve().parents[1] / "build" / "parts" / "40_answers.md"
text = PART.read_text()

CHANGES = [
    # point 1 of 'Four things hold for every row' (A29, point 4)
    (
        "The report prints each d_i, the mean and the standard deviation, the margin m and the bound b. It prints no "
        "outcome of a test and no summary word of a row, because no test gave a word here.",
        "The report prints each d_i, the mean and the standard deviation, the margin m and the bound b. It gives no "
        "word of a test and no summary word of a row, because no test gave a word here. One column of the tables "
        "shows an outcome of a test all the same; the paragraph below the four points says which, and what it is "
        "worth.",
    ),
    # the column 'caught nine times in ten' (A29, point 4)
    (
        "'What a no would have caught' is printed in the tables as making 1 gives it, and `null` is the making's own "
        "value. The protocol asks for it (section 5): [[Q:P.nine]] It is found by simulating the test with a normal "
        "form that is assumed. It says how sharp the test was at the spread that was measured, and no more: "
        "[[Q:P.nine2]]",
        "**The column 'caught nine times in ten', and what an empty cell is.** The protocol asks for this number "
        "(section 5): [[Q:P.nine]] It is found by simulating the test with a normal form that is assumed. A number "
        "x in that column says: at the spread that was measured, a true difference of x or more would have been "
        "caught nine times in ten by the test 'counts'. It says how sharp the test was, and no more: "
        "[[Q:P.nine2]] The column is printed as making 1 gives it, and `null` is the making's own value. The "
        "reading gives the number for a difference that does not count at its margin and leaves it out for one "
        "that does. So an empty cell (`null`) in that column shows that the difference counted at its margin. "
        "Under the guard this is no word and no finding: a difference of an arm that is not trained out may count "
        "only because one side has come further. The report reads nothing from it.\n\n"
        "**Keys of making 1 that the report does not print.** Beside the word, making 1 holds keys that are read "
        "from the differences. They hold outcomes of tests. The report names them here and prints none of their "
        "values. In `extra`: `fails_in` and `nothing_to_learn_in` (S1); `word_of_the_score` (S2); `counts_in` and "
        "`within_in` (S2x); `pass_earned_in` and `z_loss_not_told` (S3); `depends_on_where_the_threshold_was_set` "
        "and `tubes_teach_more` (S4); `sign_against_2D-P_differs` (S4-K and S5); `passes_on` and `stays_on` (S5). "
        "In every difference: `counts_at_plus_margin`, `counts_at_minus_margin`, `stays_at_or_below_bound`, "
        "`within_bound_of_0` and `not_decided`. The rule for leaving them out: under a word of the guard their "
        "sentences are not carried, and the report gives no summary word of a row, only its differences as numbers "
        "(amendment A26, point 18; section G, place 30). The other keys of `extra` are told in their rows "
        "(`best_rule`, `shortcut`, `wiring`, `depth`, `word_with_thresholds_from_eye_6006`, `runs`, "
        "`largest_run_share`, `every_pixel_marked`), and `x_was_cut` is false in S2x and S3: nothing was cut.",
    ),
    # row S1
    (
        "**How sharp the test was.** The smallest true difference that the test 'counts' would have caught nine "
        "times in ten, where making 1 gives it. [[T:caught:S1]] In words, for the first of them: at the spread that "
        "was measured, a true difference of 0.057 or more in L of the capillaries would have been caught nine times "
        "in ten.",
        "**How sharp the test was.** See the column 'caught nine times in ten' of the two tables of differences "
        "above; 'How to read this section' says what the column is and what an empty cell is.",
    ),
    (
        "S1 has no fail. Nothing was shown in its place either: the guard gave S1 no word at all.",
        "S1 has no fail. Nothing was shown in its place either: S1 has the guard's word and no word of a test: no "
        "pass, no fail and no plain 'not decided'.",
    ),
    # row S2x
    (
        "**The other reading of 'within'.** Amendment A26 (point 10) asks the report to say whether the other "
        "reading of the test 'within' would say a sentence of S2x. It decides nothing here: under the guard's word "
        "neither reading says a sentence of S2x, and the report works out no 'would have said'.",
        "**The other reading of 'within'.** Amendment A26 (point 10) asks the report to say, from the d_i, the mean "
        "and the standard deviation of R less X, whether the other reading of the test 'within' would say the "
        "sentence of S2x. The report does not give that, and this is why: under the guard's word neither reading "
        "says a sentence of S2x, and a 'would have said' would tell a sentence that the guard's word does not "
        "carry. What can be said without a word: a third hand made every test of this record again in exact "
        "arithmetic, and 'within' came out the same with the ends and without them in every difference (place 4 "
        "of section G; `report/third.json` -> `against_the_makings` -> "
        "`in_exact_arithmetic_on_the_decimal_numbers_of_the_record`). The other way of taking the size (place 5) "
        "was not worked out by anybody. The d_i, the mean and the standard deviation stand in the tables below.",
    ),
    (
        "**How sharp the test was (S2x).** The smallest true difference that would have been caught nine times in "
        "ten, as in row S1. [[T:caught:S2x]]",
        "**How sharp the test was (S2 and S2x).** See the column 'caught nine times in ten' of the tables of "
        "differences of both rows.",
    ),
    # row S3
    (
        "**How sharp the test was.** The smallest true difference that would have been caught nine times in ten, "
        "as in row S1. [[T:caught:S3]]\n\n**What the word does not show.** It does not show that a network taught "
        "on the stack as built",
        "**How sharp the test was.** See the column 'caught nine times in ten' of the two tables of differences "
        "above.\n\n**What the word does not show.** It does not show that a network taught on the stack as built",
    ),
    # row S4
    (
        "with either set of thresholds of N and in both sets of runs.",
        "with either set of thresholds of N and in both sets of runs. The key "
        "`word_with_thresholds_from_eye_6006` holds the guard's word as well.",
    ),
    (
        "**How sharp the test was (S4).** The smallest true difference that would have been caught nine times in "
        "ten, as in row S1. [[T:caught:S4]]",
        "**How sharp the test was (S4).** See the column 'caught nine times in ten' of the two tables of "
        "differences above.",
    ),
    # row S4-K
    (
        "The same passage goes on: [[Q:A1.A10.45b]] Its first half does not hold in this run: arm R is not trained "
        "out.",
        "The same passage goes on: [[Q:A1.A10.45b]] Both sides were held to the guard, and arm R did not meet it. "
        "So in this run a difference may be how far each has come.",
    ),
    (
        "**How sharp the test was (S4-K).** The smallest true difference that would have been caught nine times in "
        "ten, as in row S1. [[T:caught:S4-K]]",
        "**How sharp the test was (S4-K).** See the column 'caught nine times in ten' of the two tables of "
        "differences above.",
    ),
    # row S5
    (
        "As beside S4-K: [[Q:A1.A10.45]] The half on 'trained out' does not hold in this run.",
        "As beside S4-K: [[Q:A1.A10.45]] Both sides were held to the guard, and arm R did not meet it; so in this "
        "run a difference may be how far each has come.",
    ),
    (
        "**How sharp the test was.** The smallest true difference that would have been caught nine times in ten, "
        "as in row S1. [[T:caught:S5]]",
        "**How sharp the test was.** See the column 'caught nine times in ten' of the two tables of differences "
        "above.",
    ),
]

for old, new in CHANGES:
    found = text.count(old)
    if found != 1:
        raise SystemExit(f"stands {found} times, not once: {old[:80]!r}")
    text = text.replace(old, new)
if "[[T:caught" in text:
    raise SystemExit("a list of filled cells is left")
PART.write_text(text)
print("40_answers.md mended:", len(CHANGES), "places")
