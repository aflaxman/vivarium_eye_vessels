"""first_day.py : writes ../out/published_first_day.json, the four published pictures as on the first day. Singer, Terheyden and Zheng are measured (published_first_cuts.json: all_rows.py through first.py). The file of Sacconi of that day is lost, its numbers are not: rows 5, 10 and 14 to 18 are kept in proto/look_3/settings/prints_numbers33.json; rows 1 to 4 and 6 follow from the kept means over the four (out/sacconi_first_day.txt, by sacconi_from_the_mean.py: four times the mean less the three others). Of rows 11 and 12 nothing is kept: there the file of today stands. Prints how far the kept numbers of the three measured pictures are from what is measured now."""
import json
from pathlib import Path
O = Path(__file__).resolve().parent.parent / "out"; KEPT = json.loads(Path("SCRATCH/proto/look_3/settings/prints_numbers33.json").read_text())
AT = {"5": ("voids", 2, 1), "10": ("rooted", 2, 1), "14": ("course", 0, 1), "15": ("forks", 2, 1), "16": ("core", 1, 1), "17": ("core", 4, 1), "18": ("wander", 2, 10)}  # the last is kept in pixels of 10 um
LINE = {"1": "followed, um", "2": "brightness 80 um along", "3": "parallel 30-34", "4": "parallel 46-50", "6": "closed holes a mm2"}
rows = lambda f: {n: v["rows"] for n, v in json.loads((O / f).read_text()).items()}
of = lambda who, r: KEPT[who][AT[r][0]][AT[r][1]] * AT[r][2]
first, today = rows("published_first_cuts.json"), rows("published_today.json")
for n, who in (("singer", "sin"), ("terheyden", "ter"), ("zheng", "zhe")): print(n, "kept less measured:", " ".join(f"{r}: {of(who, r) - first[n][r]:+.1e}" for r in AT))
line = {l[:26].strip(): float(l.split("Sacconi, first day")[1].split()[0]) for l in (O / "sacconi_first_day.txt").read_text().splitlines() if "Sacconi, first day" in l}
first["sacconi"] = {**today["sacconi"], **{r: line[k] for r, k in LINE.items()}, **{r: of("sac", r) for r in AT}}
json.dump({"rows": first, "of sacconi": {"from the kept means": list(LINE), "kept": list(AT), "file of today": [r for r in today["sacconi"] if r not in LINE and r not in AT]}}, open(O / "published_first_day.json", "w"), indent=1)
for n, v in first.items(): print(n, " ".join(f"{k}: {x:.4g}" for k, x in v.items()))
