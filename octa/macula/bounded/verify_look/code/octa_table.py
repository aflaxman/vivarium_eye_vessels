"""The harness's quick tables of my networks side by side (work/octa/out/NAME.md, as the harness wrote them).

    python code/octa_table.py      -> work/octa_table.md, work/octa_table.json

1. My chain against the colleague's: every row of my U_2001 and Bs_2001 against build/work/octa/out/.
2. Per eye, U beside B*: the rows the task names and the rows the harness says to hold a design to first.
3. Where a network was measured with more than one acquisition (NAME_acq2, NAME_acq3): the picture rows of
   each acquisition, so that the scatter of one acquisition stands beside the difference between U and B*.
"""
import json
import re
from pathlib import Path

from common import BUILD, WORK

OUT = WORK / "octa" / "out"
ROWS = [
    ("bright lines at or above 0.50 of the plateau", "bright lines at 0.50 of the plateau, circles of 0.6 / 0.8 / 1.0 / 1.2 mm", True),
    ("bright lines at or above 0.60 of the plateau", "bright lines at 0.60 of the plateau", True),
    ("spokes among all crossings", "spokes (straight over 200 um, within 20 degrees of the radius)", True),
    ("straight radial lines among all crossings", "straight radial lines (3 um rms from a line over 150 um)", True),
    ("vessels that stand out from the local bed", "vessels that stand out from the local bed", True),
    ("closed share at the cut that leaves 15 mm/mm2 of line", "closed share at the cut that leaves 15 mm/mm2 of line", True),
    ("share of the line in links at 14 mm/mm2", "share of the line in links at 14 mm/mm2", True),
    ("largest piece, share of the line, at 15 mm/mm2", "largest piece at 15 mm/mm2", True),
    ("alignment between strands", "alignment between strands", True),
    ("rater's closed share", "rater's closed share (hangs on the open numbers of the instrument)", True),
    ("length of line at 0.5 W", "length of line at 0.5 W (mm/mm2)", True),
    ("all", "network: drawn pieces across the four circles, all", False),
    ("of 15 um and more", "network: of 15 um and more", False),
    ("supplying vessels: all; arterial", "network: supplying vessels; arterial", False),
    ("side branches per mm of a supplying arteriole", "network: side branches per mm of a supplying arteriole: drawn; everything", False),
    ("drawn vessels: all; of them under 15 um; under 20 um", "network: drawn length in the ring of 0.5 to 1.4 mm: all; under 15 um; under 20 um (mm/mm2)", False),
    ("kept length (mm/mm2)", "labels at 15 um: kept length (mm/mm2)", False),
    ("artery-vein crossings among kept vessels", "labels at 15 um: artery-vein crossings", False),
    ("crossings of drawn arteries and veins whose lumens overlap in depth", "crossings of drawn arteries and veins whose lumens overlap in depth", False),
]


def rows_of(path: Path) -> dict[str, tuple[str, str]]:
    out = {}
    for line in path.read_text().splitlines():
        if line.startswith("|") and not line.startswith("|---") and not line.startswith("| quantity"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3:
                out[cells[0]] = (cells[1], cells[2])
    return out


def pick(table: dict, start: str) -> tuple[str, str]:
    for key, value in table.items():
        if key == start or key.startswith(start):
            return value
    return ("", "")


def numbers(cell: str) -> list[float]:
    return [float(v) for v in re.findall(r"-?\d+\.?\d*", cell)]


lines = ["# OCTA scale: the harness's quick table (AngioVue 3 mm, form VL, one acquisition; the network part)", ""]
result: dict = {}

# 1. against the colleague's tables of eye 2001
lines += ["## 1. My chain against the colleague's (eye 2001)", ""]
for name in ("U_2001", "Bs_2001"):
    mine_path, their_path = OUT / f"{name}.md", BUILD / "work" / "octa" / "out" / f"{name}.md"
    if not mine_path.exists():
        continue
    mine, theirs = rows_of(mine_path), rows_of(their_path)
    differ = [key for key in theirs if mine.get(key, ("", ""))[1] != theirs[key][1]]
    lines.append(f"- `{name}`: {len(theirs)} rows in their table, {len(theirs) - len(differ)} equal in mine cell for cell" + (f"; differ: {'; '.join(differ)[:300]}" if differ else ""))
    result[f"against_build_{name}"] = dict(rows=len(theirs), differ=differ)
lines.append("")

# 2. U beside B*, per eye
seeds = sorted({p.stem.split("_")[1] for p in OUT.glob("U_*.md") if "acq" not in p.stem})
done = [s for s in seeds if (OUT / f"Bs_{s}.md").exists()]
tables = {(v, s): rows_of(OUT / f"{v}_{s}.md") for v in ("U", "Bs") for s in done}
lines += ["## 2. U beside B*, eye by eye", "", "| row | real, or what is published | " + " | ".join(f"{s}: U | {s}: B*" for s in done) + " |", "|---|---|" + "---|---|" * len(done)]
for start, title, _ in ROWS:
    real = pick(tables[("U", done[0])], start)[0] if done else ""
    cells = []
    for s in done:
        cells += [pick(tables[("U", s)], start)[1], pick(tables[("Bs", s)], start)[1]]
    lines.append(f"| {title} | {real[:120]} | " + " | ".join(cells) + " |")
    result[title] = {s: {"U": pick(tables[("U", s)], start)[1], "Bs": pick(tables[("Bs", s)], start)[1]} for s in done}
lines.append("")

# 3. the scatter of one acquisition
acq = sorted(p for p in OUT.glob("*_acq*.md"))
if acq:
    lines += ["## 3. More acquisitions of the same network (picture rows only)", ""]
    bases = sorted({p.stem.rsplit("_acq", 1)[0] for p in acq})
    for base in bases:
        runs = [OUT / f"{base}.md"] + sorted(OUT.glob(f"{base}_acq*.md"))
        tabs = [rows_of(p) for p in runs]
        lines += [f"**{base}**: acquisitions " + ", ".join(["1"] + [p.stem.rsplit("_acq", 1)[1] for p in runs[1:]]), "", "| row | " + " | ".join(f"acquisition {k + 1}" for k in range(len(runs))) + " |", "|---|" + "---|" * len(runs)]
        for start, title, picture in ROWS:
            if picture:
                lines.append(f"| {title} | " + " | ".join(pick(t, start)[1] for t in tabs) + " |")
        lines.append("")
        result[f"acquisitions_{base}"] = {title: [pick(t, start)[1] for t in tabs] for start, title, picture in ROWS if picture}
(WORK / "octa_table.md").write_text("\n".join(lines) + "\n")
(WORK / "octa_table.json").write_text(json.dumps(result, indent=1))
print("\n".join(lines))
