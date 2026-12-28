"""make_table.py : writes ../table.md, ../nine.json and ../nine_W3.json from the files of numbers in ../out (all_rows.py, first_day.py, kawai_rows.py) , from rows_of_the_table.json (the printed columns) and from table_notes.txt. It measures nothing."""
import json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; O = H.parent / "out"; ROWS = json.loads((H / "rows_of_the_table.json").read_text())
load = lambda f: json.loads((O / f).read_text()); rows = lambda f: {n: v["rows"] for n, v in load(f).items()}
nine, w3, before, after, today, first = rows("nine_pictures.json"), rows("nine_pictures_W3.json"), rows("six_bed_of_before.json"), rows("six_new_bed.json"), rows("published_today.json"), load("published_first_day.json")["rows"]
FIFTH = {}  # the fifth published picture in the eight cuts without the yellow square (out/kawai_rows.txt)
T = (O / "kawai_rows.txt").read_text().splitlines(); HEAD = [T[0][26 + 16 * i : 42 + 16 * i].strip() for i in range(12)]
for r in ROWS:
    for l in T[1:]:
        if r["key"] and l[:26].strip() == r["key"]:
            v = [float(l[26 + 16 * i : 42 + 16 * i]) for i in range(12) if "grey" not in HEAD[i]]
            if not np.isnan(v).any(): FIFTH[r["row"]] = (min(v), max(v))
NEAR = {10: "**to two units, by a near relative** (note 3)", 11: "**to one unit, by a near relative** (note 3)"}
f = lambda v, d: f"{v:.{d}f}".replace("-0.00", "0.00")
to = lambda v, d: f(min(v), d) if f(min(v), d) == f(max(v), d) else f"{f(min(v), d)} to {f(max(v), d)}"
col = lambda R, k: np.array([p[k] for p in R.values()])


def verdict(r):
    """how near the four pictures as on the first day come to the two printed numbers, in units of the last digit"""
    d, k, n = r["digits"], str(r["row"]), r["row"]; unit = 10.0**-d; v, t = col(first, k), col(today, k); off = [round((round(a, d) - b) / unit) for a, b in zip((v.min(), v.max()), r["published"])]; offt = [round((round(a, d) - b) / unit) for a, b in zip((t.min(), t.max()), r["published"])]
    if r["pictures"] == 4: return f"{NEAR[n]}: {off[0]:+d} and {off[1]:+d}; today {offt[0]:+d} and {offt[1]:+d}".replace("+0", "0")
    ends = []
    for name, o, inside in (("low end", off[0], off[0] > 2), ("high end", off[1], off[1] < -2)):
        ends.append(f"the {name} lies with the fifth picture" + (f" (mine: {to(FIFTH[n], d)})" if n in FIFTH else " (no number of mine)") if inside else f"{name} {o:+d}".replace("+0", "0"))
    worst = max(abs(o) for o, p in zip(offt, off) if abs(p) <= 2); return "yes; " + ", ".join(ends) + (f"; with today's files {worst} units off" if worst > 2 else "")


def numbers(R, source):
    out = {"pictures": {n: {"file": v["picture"], "md5": v["md5"]} for n, v in load(source).items()}, "rows": {}}
    for r in ROWS:
        k = str(r["row"]); e = {"words": r["words"], "published_printed": r["published_printed"], "old_column": r["old_nine"], "reproduced": verdict(r).replace("**", "") if r["key"] else "no: not measured", "digits": r["digits"]}
        if r["key"]: v = col(R, k); e.update(script={10: "rooted.py", 11: "rim_now.py"}.get(r["row"], "table79.py"), values={n: p[k] for n, p in R.items()}, lowest=float(v.min()), highest=float(v.max()), mean=float(v.mean()), sd=float(v.std(ddof=1)))
        else: e["values"] = None
        out["rows"][k] = e
    v = col(R, "11 (3 to 7)"); out["row 11, waves of 3 to 7 a round alone"] = {"values": {n: p["11 (3 to 7)"] for n, p in R.items()}, "lowest": float(v.min()), "highest": float(v.max()), "mean": float(v.mean())}; return out


L = ["| | What is read | Published: printed | the four as I get them, files of today | the four as on the first day | Simulated, nine: old column | **new: lowest to highest** | **new mean** | of the nine below / above the printed range | Definition reproduced (units off as on the first day) |", "|---|---|---|---|---|---|---|---|---|---|"]
for r in ROWS:
    k, d = str(r["row"]), r["digits"]
    if not r["key"]: L.append(f"| {k} | {r['words']} | {r['published_printed']} | - | - | {r['old_nine']} | not measured | - | - | **no** (note 4) |"); continue
    v = col(nine, k); q = np.round(v, d); a, b = r["published"]; m = round(v.mean(), d); out = " (outside)" if m < a or m > b else ""
    L.append(f"| {k} | {r['words']} | {r['published_printed']} | {to(col(today, k), d)} | {to(col(first, k), d)} | {r['old_nine']} | **{to(v, d)}** | {f(v.mean(), d + 1)}{out} | {(q < a).sum()} / {(q > b).sum()} | {verdict(r)} |")
SHORT = {1: "followed, um", 2: "brightness 80 um along", 3: "beside at 30 to 34 um", 4: "beside at 46 to 50 um", 5: "dark places, per mm^2", 6: "closed meshes, per mm^2", 10: "hangs on a larger vessel", 11: "outline from an ellipse, um", 12: "way to the fovea", 14: "another one beside it", 15: "turn at a branch, degrees", 16: "axis white, 26 to 36 um", 17: "axis white, wider", 18: "displacement of a row, um"}
S = ["| | What is read | bed of before: lowest to highest (mean) | new bed (mean) | mean change of an eye (standard deviation over the six) | rose in |", "|---|---|---|---|---|---|"]; W = ["| | What is read | the nine of the table above (mean) | **the same nine, W3** (mean) | largest change of one picture |", "|---|---|---|---|---|"]
for r in ROWS:
    if not r["key"]: continue
    k, d = str(r["row"]), r["digits"]; a, b = col(before, k), np.array([after[e][k] for e in before]); c = b - a; x, y = col(nine, k), np.array([w3[e][k] for e in nine]); z = (y - x)[np.abs(y - x).argmax()]
    S.append(f"| {k} | {SHORT[r['row']]} | {to(a, d)} ({f(a.mean(), d + 1)}) | {to(b, d)} ({f(b.mean(), d + 1)}) | {c.mean():+.{d + 1}f} ({f(c.std(ddof=1), d + 1)}) | {(c > 0).sum()} of 6 |")
    W.append(f"| {k} | {SHORT[r['row']]} | {to(x, d)} ({f(x.mean(), d + 1)}) | **{to(y, d)}** ({f(y.mean(), d + 1)}) | {z:+.{d + 1}f} |")
t = (H / "table_notes.txt").read_text(); assert all(q in t for q in ("@@TABLE@@", "@@SIX@@", "@@W3@@")); (H.parent / "table.md").write_text(t.replace("@@TABLE@@", "\n".join(L)).replace("@@SIX@@", "\n".join(S)).replace("@@W3@@", "\n".join(W)))
json.dump(numbers(nine, "nine_pictures.json"), open(H.parent / "nine.json", "w"), indent=1); json.dump(numbers(w3, "nine_pictures_W3.json"), open(H.parent / "nine_W3.json", "w"), indent=1)
if "--show" in sys.argv: print("\n".join(L + [""] + S + [""] + W))
