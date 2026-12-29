"""table_of_orders.py: the rows of the tables of docs/validation.md, 7.9, on the comparisons 108 to 123, with the counts of the files
runs/counts_N.txt (made by score_rank.py and pairs_of_rank.py). A row: what stands in the one version, what in the other, the number of
the comparison, the names of the two versions there."""
import re
from pathlib import Path

S = Path("SCRATCH")
TAKEN = [
    ("vessels along the inner edge: no foot of a venule nearer to it than 0.15 mm, no branch of a crown nearer than 0.06 mm, and a way round the fovea for 0.45 of the cost of one towards it", "for 0.75 of it, and feet and crowns up to the edge", 108, "P2", "N3"),
    ("a brightness of its own for every small vessel between two junctions", "one for all of a lumen", 110, "B4", "P2"),
    ("least lumen of a line 4.5 um", "3 um", 112, "L5R", "CR"),
    ("no copy of the vessels above in the deep picture", "with it", 112, "CRG", "CR"),
    ("a speckle that is alike along a row as the light of a beam overlaps", "as a chain hands it on", 112, "CR", "C1"),
    ("least lumen of a line 6 um", "4.5 um", 113, "L6G", "L5G"),
    ("`gaps.looks` 0.4", "0.578", 113, "K5G", "L5G"),
    ("the grain of the dark middle as fine as that of the published pictures", "that of the search on the camera", 113, "M3G", "L5G"),
    ("the display of the deep slab brighter by a fifth", "as it was", 114, "B6", "L6KM"),
    ("the small vessels of one patch of the tissue brighter than those of the next", "no patches", 114, "Q7", "B6"),
    ("the signal of the deep slab raised", "its display brighter by as much", 115, "Q7N", "Q7"),
    ("a wider spread of the brightness from vessel to vessel, 0.2 with the power 1.8", "0.3 with the power 1", 115, "F2", "Q7N"),
    ("a brightness for every vessel between two junctions", "for every line that runs on through them", 116, "F1", "F2"),
    ("a brightness that fades along a line within some 0.1 mm", "one between two junctions", 117, "FA", "F1"),
    ("a grey ground in patches, 0.035 V", "none", 118, "KH", "KA"),
    ("a still wider spread, 0.1 with the power 2.3, now that it fades along a line", "0.2 with the power 1.8", 118, "KHX", "KH"),
    ("a brightness that fades within 130 um", "within 250 um", 118, "KH", "KHL"),
    ("lines that stray by 14 degrees", "by 26 degrees", 119, "XST1", "KHX"),
    ("shares for the part of the intermediate bed in the deep slab as well", "for the deep bed alone", 122, "KHX", "B3"),
]
NOT = [
    ("more of the intermediate bed in the deep picture", "as much as the surfaces give", 109, "T26", "P2"),
    ("lumens that change along a line", "a brightness that does not", 110, "Y1", "B4"),
    ("a few strong feet among weak ones, by the plan", "feet as they are", 111, "C4", "C1"),
    ("feet 0.3 mm and more from the inner edge", "0.15 mm", 112, "F3R", "CR"),
    ("a weave of lines away from the feet", "ways alone", 113, "W2G", "L5G"),
    ("lumens less uneven from patch to patch", "as they are", 113, "S5G", "L5G"),
    ("more links between lines near the rim and in patches", "as many as before", 114, "P8", "B6"),
    ("a map of the tissue that makes the lines wind", "none", 114, "V8", "B6"),
    ("a soft grey at a third of the feet", "at none", 114, "Z3", "B6"),
    ("a weak soft grey at the feet", "none", 115, "H2", "Q7N"),
    ("stronger patches, 0.3 for the capillaries and 0.6 for the venules", "0.55 for both", 116, "FS", "F2"),
    ("the small venules of 0.7 to 1", "of 0.3 to 1", 116, "FSR", "FS"),
    ("a grain of the dark middle that is fainter by a third", "as it is", 116, "FG", "F2"),
    ("a grey ground of 0.02 V", "of 0.035 V", 117, "FH2", "FH3"),
    ("a milder spread of the brightness", "0.2 with the power 1.8", 117, "FQ", "F1"),
    ("a grey ground of 0.055 V", "of 0.035 V", 118, "KH2", "KH"),
    ("a grey in patches of 0.2 mm, 0.03 V", "of 0.35 mm, 0.035 V", 119, "KHY", "KHX"),
    ("a still wider spread, 0.05 with the power 2.8", "0.1 with the power 2.3", 119, "KHZ", "KHX"),
    ("lines that stray by 22 degrees in longer waves", "by 14 degrees", 119, "XST2", "XST1"),
    ("lines that stray by 10 degrees in longer waves and are steered more", "by 14 degrees", 119, "XC3", "XST1"),
    ("lines that stray by 22 degrees more away from the feet", "by 14 degrees everywhere", 120, "XGA1", "XST1"),
    ("a mild map of the tissue that makes the lines wind", "none", 120, "XSW", "XST1"),
    ("a picture smoothed over 0.48 of a pixel", "over 0.571 of a pixel", 120, "XSH", "XST1"),
]
UPPER = [
    ("the vessels and the camera of now, without shares above the deep slab", "the package of 28 December", 121, "NU", "W3"),
    ("the same", "the vessels of now under the camera of 28 December", 121, "NU", "NO"),
    ("the same", "with shares for all of the two deeper beds", 121, "NU", "NEW"),
    ("the same", "with weaker shares above the deep slab, 0.5 with the power 1", 123, "U0", "U3"),
    ("lines of the superficial bed that wind more", "as they are", 123, "U2", "U0"),
]


def count(number: int, one: str, other: str) -> tuple[int, int]:
    text = (S / f"runs/counts_{number}.txt").read_text()
    for a, b, turned in ((one, other, False), (other, one, True)):
        m = re.search(rf"^{re.escape(a)} before {re.escape(b)}: (\d+) of (\d+) ", text, re.M)
        if m:
            n, of = int(m.group(1)), int(m.group(2))
            return (of - n, n) if turned else (n, of - n)
    raise SystemExit(f"{number}: {one} and {other} are not there")


def table(rows, head):
    out = [head, "|---|---|---|"]
    for one, other, number, a, b in rows:
        x, y = count(number, a, b)
        out.append(f"| {one} | {other} | {x} to {y} |")
    return "\n".join(out)


if __name__ == "__main__":
    print(table(TAKEN, "| The one version | The other | First in 48 orders |"), "\n")
    print(table(NOT, "| The one version | The other | First in 48 orders |"), "\n")
    print(table(UPPER, "| The one version | The other | First in 48 orders |"))
