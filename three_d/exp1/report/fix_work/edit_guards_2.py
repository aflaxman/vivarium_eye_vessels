"""Second pass over report/build/parts/50_guards.md: the times of the amendment's points, as COORDINATOR.md has them."""
from pathlib import Path

PART = Path(__file__).resolve().parents[1] / "build" / "parts" / "50_guards.md"
text = PART.read_text()
CHANGES = [
    (
        "they are on the name of a best rule and on the helper. The reading's last rounds of comparison ran after "
        "it too. What stood before the first word was written: the protocol's rule for an arm that is not trained "
        "out (02:23 UTC), the harness that computes the word (the gate passed at 12:44 UTC), and the points of the "
        "amendment that are on the guard (points 14, 18 and 20, at 14:20, 15:05 and 15:49 UTC).",
        "they are on the name of a best rule, on what counts as no number and on the helper, and none of them is on "
        "the guard. The reading's last rounds of comparison ran after it too. What stood before the first word was "
        "written: the protocol's rule for an arm that is not trained out (02:23 UTC), the harness that computes the "
        "word (the gate passed at 12:44 UTC), and every point of the amendment up to point 21 (the last at 16:38 "
        "UTC), the points on the guard among them (points 14, 18 and 20, at 14:20, 15:05 and 15:49 UTC).",
    ),
]
for old, new in CHANGES:
    if text.count(old) != 1:
        raise SystemExit(f"stands {text.count(old)} times: {old[:60]!r}")
    text = text.replace(old, new)
PART.write_text(text)
print("done")
