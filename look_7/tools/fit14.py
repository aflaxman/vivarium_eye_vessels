"""fit14.py CONFIG.json : fit13.py with how even the outer field is (evenness.py): the strengths of all bright lines, dim ones too, their change along a line, the greys of lines and of the gaps. Before: fit13.py CONFIG.json : fit12.py for the deep picture alone, with what no fit had asked: how the deep picture hangs on the superficial one of the same scan (upper_on_deep.py), what changes across the border of the dark middle (edge_profile.py), the
autocorrelation along rows and columns by band (rows_columns.py) and the greys outside 1 mm. New places: "ev.k", "ev.um" (removal_even), "wd.a", "wd.um" (removal_wide), "rb.a", "rb.um" (removal_background). TREE = the trial copy."""
import json, os, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
os.environ.setdefault("TREE", S + "/trial")
import fit9, fit12
import importlib.util
from PIL import Image
fit9.from_level.on = lambda level: None  # the rule is in the package by now
fit9.PAIRS.update({"ev": ("removal_even", ("k", "um")), "wd": ("removal_wide", ("a", "um")), "rb": ("removal_background", ("a", "um"))})
fit9.DEEP_ONLY = fit9.DEEP_ONLY + ("ev.", "wd.", "rb.")


def part_of(name, stop):
    """A measuring program of mine up to the line at which it begins to read its arguments, as a dictionary of names."""
    text = open(f"{S}/tools_real/{name}.py").read(); at = text.index(stop); space = {"__name__": name}; exec(compile(text[:at], name, "exec"), space); return space


CROSS, EDGE, ROWS, EVEN = part_of("upper_on_deep", "names = ["), part_of("edge_profile", "names = ["), part_of("rows_columns", "names = ["), part_of("evenness", "if __name__")
CROSS_NAMES = [f"corr {a}-{b} px, {w}" for a, b in CROSS["BANDS"] for w in ("no shift", "ring")] + [f"{w} where upper {z}" for z in ("lowest 25 %", "middle 50 %", "highest 25 %", "highest 5 %") for w in ("deep grey", "deep contrast")]
CUTS = EDGE["CUTS"]; EDGE_NAMES = ["area"] + [f"{lo} to {hi}, {w}" for lo, hi in zip(CUTS[:-1], CUTS[1:]) for w in ("grey", "contrast", "black", "ragged")]
ROW_NAMES = [f"band {s}-{t}, {w} {l}" for s, t in ROWS["BANDS"] for w in ("row", "column") for l in ROWS["LAGS"]]
GREY_NAMES = ["mean", "share under 12", "50th", "75th", "90th", "99th"]
KEEP = {n: (1.0 if "no shift" in n and not n.startswith("corr 11") else 0.4 if "corr" in n else 0.8) for n in CROSS_NAMES}
KEEP |= {n: 0.45 for n in EDGE_NAMES if n != "area" and "ragged" not in n and int(n.split()[0]) >= -200 and int(n.split()[0]) < 400}
KEEP |= {n: 0.3 for n in ROW_NAMES if float(n.split()[1].split("-")[0]) >= 1.4 and int(n.split()[-1]) in (1, 2, 4, 8, 16)}
KEEP |= {n: 0.9 for n in GREY_NAMES}
EVEN_KEEP = {f"strength {u:2d} %": 0.8 for u in (10, 25, 50, 75, 90, 95, 99)} | {f"along {u}": 0.8 for u in (50, 100, 200)} | {f"place {u}": 0.6 for u in (150, 300, 600)} | {f"grey of ridges {u:2d} %": 0.5 for u in (5, 25, 50, 75, 95)} | {f"grey of valleys {u:2d} %": 0.5 for u in (5, 25, 50, 75)}
KEEP |= EVEN_KEEP


def more(up_file, deep_file):
    CROSS["pair"] = lambda d: up_file; a = np.asarray(Image.open(deep_file).convert("L"), float); far = np.hypot(*(np.mgrid[:300, :300] - 149.5)) > 100; far[:4] = far[-4:] = False; far[:, :4] = far[:, -4:] = False; v = a[far]
    e = EDGE["one"](deep_file) or [np.nan] * len(EDGE_NAMES); r = dict(zip(CROSS_NAMES, CROSS["one"](deep_file))) | dict(zip(EDGE_NAMES, e)) | dict(zip(ROW_NAMES, ROWS["one"](deep_file))) | dict(zip(GREY_NAMES, [v.mean(), (v < 12).mean() * 100] + [np.percentile(v, q) for q in (50, 75, 90, 99)])) | EVEN["one"](deep_file)
    return {k: float(r[k]) for k in KEEP}


measured_12, wanted_12 = fit12.measured, fit12.wanted


def measured(im, tag, which, base=None):
    o, base = measured_12(im, tag, which, base)
    if "deep" in which:
        f = [f"/dev/shm/d/fit/{tag}_more_{s}.png" for s in ("superficial", "deep")]
        for p, s in zip(f, ("superficial", "deep")): Image.fromarray(im[s]).save(p)
        o["more"] = more(*f); [os.remove(p) for p in f]
    return o, base


def of_scan(d): return more(d.replace("_deep", "_superficial"), d)


def wanted(c):
    want = wanted_12(c); kept = "/dev/shm/d/fit/real_14.json"
    if not os.path.exists(kept):
        import glob
        with fit9.Pool(3) as p: json.dump(p.map(of_scan, sorted(glob.glob(S + "/real/aroma_open/good*_deep.png"))), open(kept, "w"))
    real = json.load(open(kept)); w = c.get("more", 1.0)
    for n, k in KEEP.items(): v = np.array([q[n] for q in real], float); v = v[np.isfinite(v)]; want.append(("more", n, np.median(v), max((np.percentile(v, 75) - np.percentile(v, 25)) / 1.349, 1e-9), w * k))
    if c.get("deep_only"): want = [q for q in want if q[0] not in ("superficial", "scan", "squares superficial")]
    return want


fit9.measured, fit9.wanted = measured, wanted
if __name__ == "__main__":
    text = open(S + "/tools_real/fit9.py").read(); main = text.split('if __name__ == "__main__":\n')[1]; exec(compile("if 1:\n" + main, "fit9 main", "exec"), {**vars(fit9), "__name__": "main"})
