"""The short pieces of the fixed texts that the lists of places cite inside a line
(the opening of a sentence, or a few of its words): each is searched in the three fixed
texts, and the pieces of FORMAT.md and SILENCES.md in those two, with runs of white
space read as one space."""

from __future__ import annotations

import quotes

PIECES = (
    "For two arms and a score",
    "(against a rule: less the rule's score)",
    "Counts at +m",
    "Stays at or below b",
    'What a "no" is worth',
    "The rule of section 5 reads N with the thresholds of tube field 7006.",
    "The rule of section 5 reads N",
    "Beside it stand",
    "Beside both",
    "Where an arm of a reading is not trained out",
    "the report gives both sets of numbers",
    "A twin with 8,000 steps",
    "A reading whose arm has no twin",
    "Not decided: anything else, among it",
    "If a reading of R against N holds",
    "the same tests are applied to the five d_i",
    "Cut first",
    "The tests of section 5 take three (or five) runs of an arm.",
    "If arm X is cut, S3 cannot pass",
    "Where an arm has five seeds for another reading, the five-seed numbers are printed beside and change no word.",
    "A reading that was decided on three seeds stands.",
    "The rate e of S3 calls no seeds 3 and 4",
    "S2x has no pass and no fail and calls none.",
    "The best rule for each number is the one with the highest score on eye 6006. No test eye chooses anything.",
    "Of equal rules the one with the lower number is the best rule.",
    "the same differences against 2D-P",
    "the report says in how many volumes that happened",
    "the report gives the 0.43 beside it",
    "printed beside",
    "The SHA-256 of both makings and of the made-up records",
    "Arm X is not read by the fail",
    "are printed beside and change no word",
    "is read only where H beats the best rule",
    "A fail stands without X",
    "said beside every reading against a rule",
    "on about 32 vessels of two eyes",
    "drawing the physics at random bought nothing here",
    'the test "counts"',
    "both of its arms",
    "for seeds 3 and 4",
)


OF_THE_FORMAT_AND_THE_SILENCES = (
    "a half that is not decided calls",
    "all else as in this file",
    "It is worked on the seeds that give `word`.",
    "`seeds_3_and_4.called` is `true` where",
    "With fewer than two seeds `sd` is `null` and every test is `false`; with one seed `mean` is its d_i, with none it is `null`.",
    "Taken: always 2,000 steps. No word depends on it.",
    "The tie rule does not choose.",
    "Every choice gives fewer second tries: harder.",
    "(a) The margin handed to",
    "A row has five seeds where",
    "No word depends on it",
    "`S4.words_by_the_gate`",
)


def not_found() -> list[str]:
    texts = " ".join(
        quotes.as_one_line(quotes.FILES[name].read_text())
        for name in ("protocol", "addendum 1", "addendum 2")
    )
    ours = " ".join(
        quotes.as_one_line(quotes.FILES[name].read_text()) for name in ("FORMAT", "SILENCES")
    )
    missing = [piece for piece in PIECES if quotes.as_one_line(piece) not in texts]
    return missing + [
        piece
        for piece in OF_THE_FORMAT_AND_THE_SILENCES
        if quotes.as_one_line(piece) not in ours
    ]


if __name__ == "__main__":
    print(len(PIECES), "pieces; not found:", not_found())
