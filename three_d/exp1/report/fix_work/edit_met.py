"""Brings report/met.md to the mended report.  Each old text must stand exactly once."""
from pathlib import Path

MET = Path(__file__).resolve().parents[1] / "met.md"
text = MET.read_text()

CHANGES = [
    (
        "| 1 | the whole before the parts | A. IN BRIEF; the order of the sections |",
        "| 1 | the whole before the parts | A. IN BRIEF (what was asked, what the rule answers, what ran as fixed, what "
        "is spent, what follows); the order of the sections |",
    ),
    (
        "| 16 | what the guard asks, in plain words | THE GUARD, 'What the guard asks' |",
        "| 16 | what the guard asks, in plain words | THE GUARD, 'What the guard asks' and 'What a twin is' |",
    ),
    (
        "| 65 | what a 'no' would have caught | C, 'How to read'; the column of every table of differences; 'How "
        "sharp the test was' of the rows |",
        "| 65 | what a 'no' would have caught | C, 'How to read' ('The column caught nine times in ten, and what an "
        "empty cell is'); the column of every table of differences; 'How sharp the test was' of the rows points to "
        "the column |",
    ),
    (
        "| 90 | the reading was fixed before any test eye was read | D.9 |",
        "| 90 | the reading was fixed before any test eye was read | D.9, 'Fixed before the queue's first job on the "
        "test eyes' (note 7 below) |",
    ),
    (
        "| 95 | the test eyes were read once | D.6; H.5 |",
        "| 95 | the test eyes were read once | D.6, 'The queue scored every trained network on the test eyes once'; "
        "H.5 (note 7 below) |",
    ),
    (
        "| 105 | every item of the disclosures | F: all 27 items (note 1 below) |",
        "| 105 | every item of the disclosures | F: all 30 items (note 1 below) |",
    ),
    (
        "| 144 | stage R: what is fixed, where the texts are silent | H.6 |",
        "| 144 | stage R: what is fixed, where the texts are silent | H.6 (what the texts fix; which arm is read; "
        "which weights; the two readings of the first guard; the coordinator's ruling) |",
    ),
    (
        "1. Obligation 105 was written for 25 items. The list has 27 since 03:38 UTC on 6 December 2026 (the "
        "coordinator's note of 03:39 UTC). Section F holds all 27; items 26 and 27 have no obligation of their own.",
        "1. Obligation 105 was written for 25 items. The list has 30 since 05:17 UTC on 6 December 2026 (the "
        "coordinator's notes of 03:39 and 05:17 UTC). Section F holds all 30; items 26 to 30 have no obligation of "
        "their own. The script that builds the report stops if an item of the list does not stand in section F "
        "once.",
    ),
    (
        "and, in D.1, the guard's ratio for seeds 1 and 2 at 2,000 steps, which no rule reads.",
        "in D.1, the guard's ratio for seeds 1 and 2 at 2,000 steps, which no rule reads (without a column for the "
        "side of the line); and, in B, how long the trainings took, counted from the queue's log.",
    ),
    (
        "5. Obligation 65. The column is printed as making 1 gives it, and the report says nothing about its empty "
        "cells (the coordinator's note, point 3).",
        "5. Obligation 65. The column is printed as making 1 gives it. The report says in one place what an empty "
        "cell is and that under the guard this is no word and no finding (amendment A29, point 4, which takes the "
        "place of point 3 of the coordinator's note of 03:39 UTC). The paragraphs that listed the filled cells are "
        "pointers to the column now.",
    ),
]

for old, new in CHANGES:
    found = text.count(old)
    if found != 1:
        raise SystemExit(f"stands {found} times, not once: {old[:70]!r}")
    text = text.replace(old, new)

text = text.rstrip("\n") + "\n" + "\n".join(
    [
        "7. Obligations 2, 84, 90 and 95, after amendment A29, point 1, and item 28 of the disclosures. The report "
        "does not say 'before any test eye was read', 'read once' or 'before any network was trained' without more. "
        "It says: the protocol was fixed before anything was trained and the two addenda before any run of the "
        "experiment was trained; the reading was fixed before the queue's first job on the test eyes; the queue "
        "scored every trained network on them once; a trial had read one scan of a test eye before any training "
        "(the head of the report; A; B; D.6; D.9; F, items 1, 12 and 28).",
        "8. What the report holds since it was mended and no obligation of the list names: what a twin is (THE "
        "GUARD); the table of the assumed forms, the device, the citation of the one research volume, what a scan "
        "is, the training in the protocol's numbers and how a threshold is set (B); the keys of making 1 that the "
        "report does not print (C, 'How to read'); what was known of the guard's words when the reading was fixed "
        "(D.9; F, item 29); the line at 4,000 steps as a reading of a short text (THE GUARD; F, item 30; G); who "
        "read the rule of the guard (E, limit 15); the volumes of the test eyes were checked by nobody (E, limit "
        "19); the two readings on stage R and the coordinator's ruling (H.6; amendment A29, point 3).",
        "9. Obligation 140. A signal volume is told as not earned by the table of the rule; the sentence of defaults "
        "names less, and the texts do not say whether the guard's word counts as 'has not failed' (H.3; amendment "
        "A29, point 2).",
    ]
) + "\n"
MET.write_text(text)
print("met.md mended:", len(CHANGES), "places and three notes")
