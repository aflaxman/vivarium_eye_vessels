"""Applies the mends of section G to report/build/parts/80_silences.md.  Each old text must stand exactly once."""
from pathlib import Path

PART = Path(__file__).resolve().parents[1] / "build" / "parts" / "80_silences.md"
text = PART.read_text()

CHANGES = [
    (
        "**Who decided, and when.** [[Q:S.who]] (`reading/SILENCES.md`, its head). The reading was fixed by digests "
        "at 21:05 UTC on that day; the test eyes were first read at 02:09 UTC on the next.",
        "**Who decided, and when.** [[Q:S.who]] (`reading/SILENCES.md`, its head). The reading was fixed by digests "
        "at 21:05 UTC on that day; the queue's first job on the test eyes started at 02:09 UTC on the next. The "
        "words 'before any score of a test eye existed' of that sentence mean the queue's scores of trained "
        "networks: a trial before any training had scored one scan of a test eye, and its outputs, which nobody "
        "has opened, hold scores of that scan (section F, items 1 and 28). What was known of the guard's words "
        "while the last points of the amendment were written is in section D.9 (section F, item 29).",
    ),
    (
        "So none of the four changes a word here.",
        "So none of the four changes a word here.\n\n"
        "**Two short places of the texts are not in this list.** The first is the one on which every word of this "
        "report rests: the line of the guard at 4,000 steps (section THE GUARD, 'One thing the text says shortly'; "
        "section F, item 30). The list holds the silences of the reading. This place is one of the harness, which "
        "computes the guard's words, as the gate passed it at 12:44 UTC on 5 December. The builders of the harness "
        "read the text so, and a third hand read it the same way before it opened a record; the amendment on the "
        "silences does not decide it. 'Nothing in a word' above holds for the 64 places, and not for this one. The "
        "second is what follows from the guard's word: whether the sentences that the table of the rule ties to a "
        "plain 'not decided' hold for it (section H.2). The format settled it by not carrying those sentences "
        "(2.9); no place of the 64 lists it, and nobody decided it.",
    ),
    (
        "6. *What a 'no' would have caught.* Which margin the helper is given: that of the test 'counts', or the "
        "bound. Holds: that of 'counts' (no silence). It is given beside every difference that does not count at "
        "+m and has three or five d_i.",
        "6. *What a 'no' would have caught.* Which margin the helper is given: that of the test 'counts', or the "
        "bound. Holds: that of 'counts' (no silence). It is given beside every difference that does not count at "
        "+m and has three or five d_i. So an empty cell of that column shows that a difference counted; section C, "
        "'How to read this section', says what that is worth under the guard.",
    ),
    (
        "12. *A cut arm and the guard.* An arm that a cut took whole is no arm of the row for the guard. S2x with X "
        "cut has 'no pass and no fail' and the sentence that X was cut.",
        "12. *A cut arm and the guard.* An arm that a cut took whole is no arm of the row for the guard. For S2x "
        "with X cut: the word 'trained out: not checked', or 'no pass and no fail' with the sentence that X was "
        "cut. Holds: the second; no pass and no fail hangs on it.",
    ),
    (
        "27. *A record that the harness does not write.* A missing file holds nothing and the rows get words, or a "
        "row that cannot be read has no word. Holds: no word (harder). First read differently.",
        "27. *A record that the harness does not write.* A missing file holds nothing and the rows get words, or a "
        "row that cannot be read has no word. Holds: no word (harder). The list gives the reason: [[Q:S.27]] First "
        "read differently.",
    ),
    (
        "Five whenever they stand, or the seeds that give the word. Holds: the seeds that give the word.",
        "Five whenever they stand, or the seeds that give the word. Holds: the seeds that give the word. The two "
        "readings part only where step 11 was started for S3 without a call, which the coordinator does not do "
        "(A26, point 21).",
    ),
]

for old, new in CHANGES:
    found = text.count(old)
    if found != 1:
        raise SystemExit(f"stands {found} times, not once: {old[:80]!r}")
    text = text.replace(old, new)
PART.write_text(text)
print("80_silences.md mended:", len(CHANGES), "places")
