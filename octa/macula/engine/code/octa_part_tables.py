"""The three tables of section 4 of the answer, taken from tables/octa_two_eyes.md (the harness's rows, mean of
the two eyes; each eye in brackets for the rows of the layout).  -> tables/octa_lines.md, octa_layout.md, octa_network.md"""
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
rows = {}
for line in (HERE / "tables" / "octa_two_eyes.md").read_text().splitlines():
    if line.startswith("| ") and not line.startswith("| quantity"):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        rows[c[0]] = c[1:]
HEAD = "| row | real | unchanged trees | closing stage `ref40_f15_tm1_nt` | the same holding every vessel of 0.485 mm2 `..._hold` | rules while developing `tthinneg_f15` |\n|---|---|---|---|---|---|"


def pick(start, label=None, real=None, brackets=False):
    key = next(k for k in rows if k.startswith(start))
    cells = rows[key]
    values = [c if brackets else c.split(" (")[0] for c in cells[1:]]
    return f"| {label or key} | {real if real is not None else cells[0]} | " + " | ".join(values) + " |"


lines = [HEAD,
         pick("bright lines at or above 0.50", "bright lines at or above 0.50 of the plateau", "9.5 / 15.2 / 18.2 / 20.0 (+- 2.7 to 4.1)"),
         pick("bright lines at or above 0.60", "bright lines at or above 0.60", "5.6 / 10.4 / 12.7 / 14.9 (+- 1.9 to 2.8)"),
         pick("spokes among all crossings", "spokes among all crossings (straight over 200 um, within 20 degrees of the radius)", "0.8 / 1.7 / 2.7 / 4.0 (+- 0.8 to 2.0)"),
         pick("straight radial lines", "straight radial lines (3 um rms from a line over 150 um)", "0.5 / 0.7 / 1.6 / 2.1 (+- 0.9 to 1.6)"),
         pick("vessels that stand out from the local bed", "vessels that stand out from the local bed", "5.3 / 10.1 / 12.4 / 13.7 (+- 2.3 to 3.1)"),
         pick("of them 26 um and wider", "of those on 1.2 mm, 26 um and wider in apparent width")]
(HERE / "tables" / "octa_lines.md").write_text("\n".join(lines) + "\n")
lines = [HEAD.replace("| real |", "| real (SD between eyes) |"),
         pick("closed share at the cut", "closed share at the cut that leaves 15 mm/mm2 of line", brackets=True),
         pick("share of the line in links", "share of the line in links at 14 mm/mm2", brackets=True),
         pick("largest piece", "largest piece at 15 mm/mm2", brackets=True),
         pick("alignment between strands", "alignment between strands", brackets=True),
         pick("length of line at 0.5 W", "length of line at 0.5 W (mm/mm2; a fixed share of white)", brackets=True),
         pick("rater's closed share", "rater's closed share (a fixed share of white; a switch)", brackets=True)]
(HERE / "tables" / "octa_layout.md").write_text("\n".join(lines) + "\n")
lines = [HEAD.replace("| real |", "| real, or what is published |"),
         pick("all", "drawn pieces across the circles of 0.6 / 0.8 / 1.0 / 1.2 mm, all", "(stand out: 4.5-5.3 / 8.9-10.1 / 11.9-12.6 / 13.7-15.5)"),
         pick("of 15 um and more", "of 15 um and more", ""),
         pick("supplying vessels: all; arterial", "supplying vessels; arterial", "14 to 18; 7 to 9 (two abstracts)"),
         pick("side branches per mm of a supplying arteriole", "side branches per mm of a supplying arteriole: drawn; everything that leaves it", "about 8 if a generation is a side branch"),
         pick("generations per 1.2 mm", "generations per 1.2 mm: forks with a drawn branch; of any kind", "about 10 (Yu 2010, abstract)"),
         pick("Strahler orders of an arteriole", "Strahler: dropped among drawn vessels; at entry; at entry with the network's own arterioles", "3.5 (one reading)"),
         pick("drawn vessels: all; of them under 15 um", "drawn length in the ring of 0.5 to 1.4 mm: all; under 15 um; under 20 um (mm/mm2)", "the experiment: 7 to 8 mm/mm2 of drawn vessel close the picture"),
         pick("kept length (mm/mm2)", "labels at 15 um: kept length (mm/mm2)", "4.4 marked thick (ROSE); 2.8 large vessel (OCTA-500)", brackets=True),
         pick("artery-vein crossings among kept vessels", "labels at 15 um: artery-vein crossings", "17.2 +- 8.4", brackets=True),
         pick("bifurcations: every branch kept", "bifurcations: every branch kept; the parent kept", "80.5 +- 18.5 marked"),
         pick("crossings of drawn arteries and veins whose lumens overlap", "crossings of drawn arteries and veins whose lumens overlap in depth", "0 (G4)", brackets=True),
         pick("places on drawn arteries per mm2", "places on drawn arteries per mm2; share on arteries under 15 um; under 20 um", "no measurement"),
         pick("shortest way from a drawn artery", "shortest way from a drawn artery to a drawn vein through the superficial bed (mm): median / 95th percentile / longest", "no whole way measured")]
(HERE / "tables" / "octa_network.md").write_text("\n".join(lines) + "\n")
for n in ("octa_lines", "octa_layout", "octa_network"):
    print((HERE / "tables" / f"{n}.md").read_text())
