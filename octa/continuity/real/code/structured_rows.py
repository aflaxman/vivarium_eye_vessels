"""The rows of the short table that goes back to the caller, taken from out/tables.md.

    python structured_rows.py      -> out/structured_rows.json (quantity, device_and_slab, real, core_chain_render)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_report as br

GROUPS = [
    ("Topcon Triton 3 mm, superficial", "triton_3mm, superficial"),
    ("Topcon Triton 3 mm, deep", "triton_3mm, deep"),
    ("Zeiss PLEX Elite 3 mm, superficial", "plex_3mm, superficial"),
    ("Zeiss PLEX Elite 3 mm, deep", "plex_3mm, deep"),
    ("Optovue AngioVue 3 mm, superficial", "angiovue_3mm, superficial"),
    ("Optovue AngioVue 3 mm, deep", "angiovue_3mm, deep"),
]
E15, E14 = "AT EQUAL LENGTH OF LINE (the cut at which 15", "AT EQUAL LENGTH OF LINE (14"
# (section, label of out/tables.md, name in the answer, slabs, reading by kind of group)
ROWS = [
    ("CLOSED CELLS", "closed share, the rater's rule (enlarged twice, cut 0.4 W)", "share of the dark ground in closed cells by the rater's rule (cut 0.4 of the 99th percentile)", "all",
     {"sup": "Reproduced. But real exports of one instrument lie on both sides of the chain (Cardiff 0.32 on the Triton, the 6 mm AROMA scan of the same eyes 0.51): a number about the export.", "deep": "The chain's deep slab is far more closed at the rater's cut."}),
    (E15, "that cut (W)", "brightness of the lines against white: cut that leaves 15 mm/mm2 of centre line (W)", "all",
     {"sup": "The chain's lines are brighter against white than this export's; the first cause of the rater's number.", "deep": "The same in the deep slab."}),
    (E15, "closed share at that matched cut (native grid)", "closed share at the rater's cut with the brightness of the lines matched to the real set (cut 0.4 W x own cut for 15 mm/mm2 / real set's)", "all",
     {"sup": "What is left once only the display is set right: nothing on the PLEX Elite, a factor of 3 to 7 on Triton and AngioVue (holes of one or two pixels; a further speckle of CV 0.35 brings the Triton to 0.043 and the AngioVue to 0.029).", "deep": "Triton and AngioVue: still 2.5 to 7 times too closed (a further speckle of CV 0.35 takes them to 0.39 and 0.18); PLEX Elite: nothing left."}),
    (E15, "free ends per mm there", "free ends per mm of line at the cut that leaves 15 mm/mm2", "all",
     {"sup": "Equal: speckle on a net without free ends makes the real number of free ends.", "deep": "Equal on Triton and AngioVue; on the PLEX Elite the chain's deep line is less broken."}),
    (E15, "closed share of the ground there", "closed share at the cut that leaves 15 mm/mm2", "sup",
     {"sup": "At equal length of line the real ground is 2 to 4 times less closed; a 3 x 3 closing takes most of that away."}),
    (E14, "length in links there", "share of the length of the line set between two forks, at the cut that leaves 14 mm/mm2", "sup",
     {"sup": "The chain keeps more of its line between forks; a further speckle of CV 0.35 brings it to 0.34 (Triton) and 0.36 (AngioVue) with the network untouched."}),
    ("BEADING", "SD of the beading over the mean brightness", "beading: SD of the brightness along a line less its running mean (9 px), over the mean", "all",
     {"sup": "Same length of bead (about a pixel); the chain's beading is 0 to 20 % too small.", "deep": "The chain's beading is 26 to 32 % too small."}),
    ("WHERE", "SD between strands", "SD of the mean brightness between lines (strands of 140 um and more; W)", "all",
     {"sup": "Equal on the Triton, real a tenth to a third wider elsewhere and only at the bright end: no tail of lines that are dim as wholes.", "deep": "Real 40 to 50 % wider, with a longer dim end: the chain draws its deep lines at one brightness."}),
    ("THE TRACER", "free ends per mm", "free ends per mm of the tracer's drawing (line set at 0.25 W)", "sup",
     {"sup": "Two to five times the chain's; the hand tracing of the Giarratano regions has 1.2 (the same regions by the tracer 6.0)."}),
    ("THE FLOOR", "grain of the floor (W)", "grain of the floor (robust SD of the picture less its 3 x 3 median, darker half; W)", "sup",
     {"sup": "A floor with the real level and grain under the chain's slab changes nothing; the floor is not the cause."}),
    ("THE BED", "alignment between strands, 300 um blocks, 0.3 W", "alignment between strands in 300 um blocks (net of polygons -0.43, sticks of every direction -0.16)", "deep",
     {"deep": "The chain's deep bed reads as a net of polygons; the real deep slab does not."}),
]


def main() -> None:
    tables = br.parse(br.OUT / "tables.md")
    out = []
    for label, title in GROUPS:
        key = [t for t in tables if t.startswith(title)][0]
        columns, cells = tables[key]
        kind = "deep" if ", deep" in label else "sup"
        for section, wanted, text, where, reading in ROWS:
            if where not in ("all", kind):
                continue
            row = br.find(cells, section, wanted)
            if row is None:
                continue
            real = "; ".join(f"{c.replace('real: ', '').split(' (n')[0].replace(', training folders', '').replace(', Good', '')} {row[c]}" for c in columns if c.startswith("real") and row.get(c, "-") != "-")
            chain = "; ".join(f"{c.replace('rendered: ', '').split(' (n')[0]} {row[c]}" for c in columns if c.startswith("rendered") and row.get(c, "-") != "-")
            if real and chain:
                out.append({"quantity": text, "device_and_slab": label, "real": real, "core_chain_render": chain, "reading": reading[kind]})
    (br.OUT / "structured_rows.json").write_text(json.dumps(out, indent=1) + "\n")
    print(len(out), "rows")


if __name__ == "__main__":
    main()
