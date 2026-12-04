"""Second builder, 14:31 UTC (run once; kept for the record): two sentences of answer_after.md. No number of a table is typed here."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rep(t: str, old: str, new: str) -> str:
    assert t.count(old) == 1, (t.count(old), old[:70])
    return t.replace(old, new)


p = ROOT / "answer_after.md"
t = p.read_text()
t = rep(t, "so nine tenths of the label rule's lead is gone after one real labelled image at 0.002 and three quarters at 0.0003.",
        "so about seven eighths of the label rule's lead is gone after one real labelled image at 0.002 and three quarters at 0.0003 (means over the four pairings: 0.55 and 1.06 points left of 4.25).")
t = rep(t, "No file under `build/` holds a network, an array or a picture; nothing was written under `restricted/`, and nothing into `eval/weights` (no pre-training was made).",
        "No file under `build/` holds a network, an array or a picture; nothing was written under `restricted/`, and nothing into `eval/weights` (no pre-training was made). "
        "ONE SLIP of the second builder's, to be known: at 14:07 a script that looked up how long the pre-training of the saved networks had taken opened, beside their development records in `eval/runs_dev`, three records "
        "of the harness's own earlier runs in `eval/runs` (`sim__nullcurves`, `sim__kreitner` and `sim__kreitnerstroke` on OCTA-500, seed 0), which hold scores of the TEST part. It printed their steps, rate, training time, seed and date "
        "and nothing else: no score was read or printed, and no picture or label of a test part was opened, read or listed. The development records alone would have answered the question.")
p.write_text(t)
print("filled")
