"""Put the tables of work/table.md and the verdict counts of measured.json into design.md (section 7)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
table = (ROOT / "work" / "table.md").read_text().strip().split("\n")
drop = (
    "the same at 2 pixels, x", "the same: 90th percentile (n)", "grey levels: 95th percentile (n)", "column means: spread / mean (n)", "the same, more than 60",
    "deep: avascular zone, SD (grey levels)", "all beds: avascular zone, SD / V", "all beds: Pearson", "brightness / V of the thinnest vessels |", "avascular zone: 99th percentile",
    "| the same, y |", "thin vessels: between steepest points", "brightness / V at 32 to 40", "pairs of rows correlated", "grain on large vessels: autocorrelation",
    "| grey levels: median (n) |", "| avascular zone: SD / V | 0.042",
)
out = []
for line in table:
    if any(d in line for d in drop):
        continue
    cells = line.split("|")
    if len(cells) > 3 and not line.startswith("|---"):
        cells = [cells[0], cells[1]] + [re.sub(r"(\S) / (\S)", r"\1/\2", c) for c in cells[2:]]
    out.append("|".join(cells).replace("(n)", "(net)"))
measured = json.loads((ROOT / "measured.json").read_text())
names = ("angiovue_3mm", "triton_3mm", "plex_3mm", "angiovue_6mm", "triton_6mm", "plex_6mm")
titles = ("AngioVue 3 mm", "Triton 3 mm", "PLEX 3 mm", "AngioVue 6 mm", "Triton 6 mm", "PLEX 6 mm")
superficial, every = [], []
for name in names:
    rows = [r for r in measured["presets"][name]["rows"] if not r["depends_on_network"]]
    count = lambda rs: ", ".join(str(sum(1 for r in rs if r["verdict"] == v)) for v in ("meets", "near", "misses"))
    superficial.append(count([r for r in rows if r["slab"] == "superficial"]))
    every.append(count(rows))
sentence = (
    "Quantities that do not depend on the network, superficial slab (meets, near, misses): "
    + "; ".join(f"{t} {c}" for t, c in zip(titles, superficial))
    + ". All slabs: "
    + "; ".join(every)
    + ". Every row, with quartiles, is in `measured.json`."
)
p = ROOT / "design.md"
s = p.read_text()
a = s.index("| superficial slab, 3 mm |")
b = s.index("Quantities that do not depend on the network, superficial slab")
c = s.index("\n", b)
s = s[:a] + "\n".join(out) + "\n\n" + sentence + s[c:]
p.write_text(s)
print(sentence)
print(len(s.split()))
