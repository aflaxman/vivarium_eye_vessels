"""Section 7: the rows of the third round stay 7.2; what the drawn table moves becomes 7.3."""
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "parts" / "i_targets.md"
text = path.read_text()
a = text.index("### 7.2 What the drawn table moves")
b = text.index("### 7.3 Targets that the third round added")
c = text.index("### 7.4 What was not measured for this pattern")
head, moved, third, tail = text[:a], text[a:b], text[b:c], text[c:]
# references to the table of the drawn table, written as 7.2 in the rows of 7.1 and in the head
for old, new in [
    ("the drawn table of section 4 moves is in 7.2, measured", "the drawn table of section 4 moves is in 7.3, measured"),
    ("With the drawn table: 7.2 |", "With the drawn table: 7.3 |"),
    ("with the drawn table a declared miss (7.2) |\n| F1 |", "with the drawn table a declared miss (7.3) |\n| F1 |"),
    ("A number of the trees; with the drawn table a declared miss (7.2) |", "A number of the trees; with the drawn table a declared miss (7.3) |"),
    ("stands; a declared miss with G1 (7.2) |", "stands; a declared miss with G1 (7.3) |"),
    ('reworded ("labelled" for "drawn"); with the drawn table: 7.2 |', 'reworded ("labelled" for "drawn"); with the drawn table: 7.3 |'),
    ('reworded ("drawn" for "of the node table"); with the drawn table: 7.2 |', 'reworded ("drawn" for "of the node table"); with the drawn table: 7.3 |'),
]:
    if head.count(old) != 1:
        raise SystemExit(f"{head.count(old)} times in the head: {old!r}")
    head = head.replace(old, new)
moved = moved.replace("### 7.2 What the drawn table moves", "### 7.3 What the drawn table moves")
third = third.replace("### 7.3 Targets that the third round added", "### 7.2 Targets that the third round added")
if third.count("with G5 to G8 of 7.2") != 1:
    raise SystemExit("G5 to G8")
third = third.replace("with G5 to G8 of 7.2", "with G5 to G8 of 7.3")
if tail.count("the table of 7.2 is of") != 1:
    raise SystemExit("tail")
tail = tail.replace("the table of 7.2 is of", "the table of 7.3 is of")
path.write_text(head + third + moved + tail)
print("7.2 and 7.3 exchanged")
