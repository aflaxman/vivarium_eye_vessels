"""Adds the quotes that the mended parts use to report/build/quotes.json, and lengthens one.

A quote is held against its file by build_report.py before it is used; this script only writes the book.
"""
import json
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1] / "build" / "quotes.json"
book = json.loads(BOOK.read_text())

NEW = {
    "P.voxel": ("P", "A voxel is 9.87 x 9.87 x 12.5 um."),
    "P.schedule": ("P", "AdamW, weight decay 1e-4, rate 2e-3 with 5 % linear warm-up and cosine decay to 1 %."),
    "P.lastweights": ("P", "The last weights are used: no early stopping, no choice among weights."),
    "P.generator": (
        "P",
        "`numpy.random.default_rng([arm, seed])`; a run with 4,000 steps `[arm, seed, 4000]`; the fixed set of 64 "
        "windows for \"trained out\" `[arm, 99]`",
    ),
    "P.flat": ("P", "The inner surface is a plane in these networks, so the volume is flat at its top."),
    "P.outside": (
        "P",
        "16 samples hold the vessels: 0.10 to 0.14 % of the capillary axis length of a field lies outside them",
    ),
    "P.asbuilt": (
        "P",
        "\"As built\" is the stack of thin slabs as the chain computes them (design A), on this grid. It is a "
        "control and is never written as a product.",
    ),
    "P.2D": (
        "P",
        "the U-Net of the 2D harness, 16 / 32 / 64, windows 96 x 96, batch 4, 2,000 steps, 4 outputs (lumen and "
        "the three kinds)",
    ),
    "P.thresholds.how": (
        "P",
        "0.05 to 0.95 in steps of 0.05; the best mean score on the threshold field in the arm's own family; within "
        "0.002 of the best the value nearest 0.5. One for L, one for U, one for each of the three labels of P.",
    ),
    "P.3.3.howmany": (
        "P",
        "564 to 2,067 class voxels a field, 0.5 to 1.7 % of the class (wide 1.3 to 3.6 %, capillary 0.3 to 1.3 %; "
        "test eyes 6007 and 6008: 1.6 and 1.3 %)",
    ),
    "P.3.3.why": (
        "P",
        "class voxels that the A-scan no longer reads: the lower part of a wide lumen and what lies under it, below "
        "the first 8 looks of blood. This is a limit of the model of the device's output, not of the light",
    ),
    "P.3.7.through": ("P", "Lumens through each other: 3,815 places; 32,374 voxels, 1.08 % of the voxels with lumen"),
    "P.3.7.nfl": (
        "P",
        "Capillaries of the nerve fibre bed with their centre below their layer: 111.6 of 516.2 mm (21.6 %; 19.6 to "
        "26.5 % by eye)",
    ),
    "P.3.7.nothing": ("P", "Nothing is mended, and no fault is hidden from a method."),
    "P.11.v2": ("P", "Version 2 has not been read by an independent reader."),
    "P.A9.added": ("P", "The amendment was added at 01:20 UTC, while the reader was at work."),
    "P.R3.line": (
        "P",
        "So every arm is trained out by one line, the starts from R and from N as well, and the arm from nothing "
        "has a number of steps of its own.",
    ),
    "A1.B2.device": (
        "A1",
        "The scans of stage S are made with the preset `angiovue_3mm`. The plan's first device is the AngioVue at "
        "3 mm on its depth step of 12.5 um.",
    ),
    "A1.B2.notpublished": ("A1", "what the commercial device does inside is not published"),
    "A1.data": (
        "A1",
        "Data: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA mini-dataset: phase-unstable fovea. "
        "figshare, 2026, doi:10.6084/m9.figshare.30334420.v1.",
    ),
    "A1.onlynumbers": (
        "A1",
        "Only numbers of that volume are used; no picture, array or profile of it was opened for this addendum.",
    ),
    "A1.head.trial": ("A1", "None of those files was opened for this addendum, and no number of them is in it."),
    "A1.B1.notmeasured": (
        "A1",
        "Not measured at all: the level of a clinical device's noise, its mask on weak signal, its grey scale, "
        "vessels of 8 to 15 um, 840 nm, another eye",
    ),
    "A1.A11.proposed": (
        "A1",
        "\"trained out\" is there (twins; the line reads the training side, as A10 asks, not L on the threshold "
        "field as the reader proposed)",
    ),
    "A1.A12.arrival": ("A1", "On arrival entry 6 only says which frozen arm is read."),
    "A1.A12.there": (
        "A1",
        "Tails are there (above 0.15): (a) to (c), R1, R2 and R3 read R, and R0 stands beside.",
    ),
    "A1.A12.removed": (
        "A1",
        "Removed (below 0.05): the refutations (a), (b1) and (c) and the sentence (b2) are read on R0.",
    ),
    "A1.A12.nogain": ("A1", "a gain of R0 could come from its scans without tails"),
    "A1.A12.unclear": ("A1", "Unclear: R1 and R2 are computed for R and for R0."),
    "A1.A12.price": ("A1", "with tails removed, stage R can refute and cannot show a gain"),
    "A2.head.trial": (
        "A2",
        "The outputs of that trial (`harness/runs_trial`, `harness/rules_trial.log`) were not opened.",
    ),
    "A2.tie.rule": ("A2", "The tie rule: where two readings are equally the text's, the harder one is taken."),
    "A2.4.5seen": (
        "A2",
        "What may be seen while the queue runs: the losses of the training side, times, counts, names, the word "
        "\"trained out\", the largest difference of the two scorers. The makers of the reading see names and "
        "made-up records only.",
    ),
    "A2.5.nice": ("A2", "a training runs at nice 5 with two threads"),
    "A2.5.sameweights": ("A2", "with two threads the same run gave the same weights twice"),
    "A2.5.disk": ("A2", "The whole experiment may hold 1.0 GB"),
    "A2.6.7.novolume": (
        "A2",
        "When these rules were set (before 02:23 UTC on 5 December 2026) no volume of these eyes existed.",
    ),
    "A2.6.7numbers": ("A2", "Numbers of the first and the last stand in addendum 1 (B.5, B.6)."),
    "A2.7.after0407": (
        "A2",
        "\"Read once\" (the table of 2.1 and step 9 of section 6) stands for everything after 04:07 UTC.",
    ),
    "A2.8.3.nobody": ("A2", "The scans of the test eyes are checked by nobody (section 7)."),
    "A2.10.24": (
        "A2",
        "The 24 volumes of the test eyes are checked by nobody, and the numbers that their scans draw were not "
        "printed yet.",
    ),
    "S.27": (
        "S",
        "a \"not decided\" of S1 says that S1 has not failed, and a word read from no scores was not earned",
    ),
    "C.A10.wherever": (
        "C",
        "wherever a reading of 3D-1 holds a start from a trained network against training from scratch (stage R, "
        "reading R3) or holds two arms against each other after training",
    ),
    "C.A28.5": (
        "C",
        "the printed file, trained_out.json, freeze.json, and of making 1 the word, the sentence names, the guard, "
        "the steps, the call and the cut of each row",
    ),
    "C.A29.3": (
        "C",
        "until the owner decides otherwise the harder reading holds, and no stage R is started on the weights of "
        "3D-1",
    ),
}

for name, (source, text) in NEW.items():
    if name in book and book[name] != {"file": source, "text": text}:
        raise SystemExit(f"the book already has another quote named {name}")
    book[name] = {"file": source, "text": text}

# item 24 of the disclosures, with its second half (a reader of the report asked for it)
book["D.24"] = {
    "file": "D",
    "text": "both makings were written by workers of one kind, from one task text and the same documents, so that "
    "their agreement is weaker evidence than the agreement of two people who work apart, and a misreading that the "
    "documents invite could have been made by both alike",
}

BOOK.write_text(json.dumps(book, indent=1, ensure_ascii=False) + "\n")
print("quotes in the book:", len(book))
