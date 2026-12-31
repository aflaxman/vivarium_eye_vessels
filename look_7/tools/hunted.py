"""hunted.py OUT.npz NAME=FOLDER ... : the numbers of the eight measurers of 31 December (tools_real/hunt) of pairs of pictures (deep and upper of the same scan).
FOLDER holds pk_EYE_SCAN.png and pk_EYE_SCAN_deep.png, or NN_upper.png and NN_deep.png; `saved` is the open saved scans of 68 eyes. A pattern with a star is a list of deep pictures.
env JOBS, SCAN (0: scan 0 only), ONLY (comma list of parts of names), QUIET=1 (no table); hunted.py table FILE.npz ... shows files again (first the saved scans)."""
import glob, importlib.util, inspect, os, re, sys, time, warnings
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from PIL import Image
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = S + "/tools_real/hunt/"
WHICH = {"joints": ["joints_per_mm", "parallel_beside", "crosswise_near", "alone_lines", "closed_cells", "rows_over_columns", "dark_surround", "dark_surround_middle"], "free": ["n1_ghost", "n2_spacing", "n3_cells", "n4_grain", "n5_ring", "n6_haze", "n7_gaps", "n8_border"], "single": ["vessel_numbers"]}
P = {}
def programs():
    sys.path[:0] = [HERE + "large", HERE + "power", HERE + "ground"]
    for group in ("layers", "middle", "free", "joints", "single", "large", "ground", "power"):
        for f in [HERE + group + "/" + n + ".py" for n in WHICH[group]] if group in WHICH else sorted(glob.glob(HERE + group + "/n[1-8]_*.py")):
            key = group + "/" + os.path.basename(f)[:-3]; only = os.environ.get("ONLY")
            if only and not any(o in key for o in only.split(",")): continue
            spec = importlib.util.spec_from_file_location(key.replace("/", "_"), f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); P[key] = m
def upper_of(p):
    for a, b in (("_deep.png", "_upper.png"), ("_deep.png", ".png"), ("_deep.png", "_superficial.png")):
        q = p.replace(a, b)
        if q != p and os.path.exists(q): return q
def one(job):
    name, p = job
    if not P: programs()
    u = upper_of(p); out, took = {}, {}
    d = np.asarray(Image.open(p).convert("L"), dtype=float); up = np.asarray(Image.open(u).convert("L"), dtype=float) if u else None
    for key, m in P.items():
        t = time.time()
        try:
            def give(q, _p=p, _d=d, _u=up):
                a = _d if q == _p else _u
                if a is None: raise FileNotFoundError("no upper picture")
                return a.astype(np.float32) if key.startswith("free/") else a.copy()
            if hasattr(m, "read"): m.read = give
            if hasattr(m, "load"): m.load = give
            if key == "single/vessel_numbers":
                if up is None: m.load = lambda q, _d=d: _d.copy()
                for k, v in m.numbers(p).items():
                    if not (up is None and k == "under_upper"): out["single/" + k] = float(v)
            else:
                pars = [q for q in inspect.signature(m.number).parameters.values()]; first = pars[0].name
                if first in ("p", "path"): r = m.number(p)
                elif key.startswith("free/"): r = m.number(give(p), p)
                elif len(pars) > 1 and pars[1].default is inspect.Parameter.empty: r = m.number(give(p), give(p + "?"))
                else: r = m.number(give(p))
                r = np.atleast_1d(r)
                if key.startswith("large/"): r = r[:1]
                for i, v in enumerate(r): out[key + ("" if len(r) == 1 else "." + str(i))] = float(v)
        except FileNotFoundError: pass
        except Exception as e: out.setdefault("_err", []).append(key + ": " + repr(e)[:120])
        took[key] = time.time() - t
    return name, p, out, took
def pictures(folder):
    if folder == "saved":
        leave = {"good062", "good074", "good077", "good053", "good068"}
        return [p for p in sorted(glob.glob(S + "/real/aroma_open/good*_deep.png")) if os.path.basename(p)[:7] not in leave]
    ps = sorted(glob.glob(folder)) if "*" in folder else sorted(glob.glob(folder + "/*_deep.png")); s = os.environ.get("SCAN")
    return [p for p in ps if s is None or re.search(r"_%s_deep\.png$" % s, p)]
def table(res, saved="saved", least=0.0):
    names = list(dict.fromkeys(r[0] for r in res)); keys = list(dict.fromkeys(k for r in res for k in r[2] if k != "_err"))
    col = {(n, k): np.array([r[2].get(k, np.nan) for r in res if r[0] == n]) for n in names for k in keys}
    print("%-50s" % "value, area under the curve against saved", *("%14s" % n[:14] for n in names))
    for k in keys:
        ref = col.get((saved, k)); line = []
        for n in names:
            v = col[n, k]; v = v[np.isfinite(v)]
            if not len(v): line.append("%14s" % "-"); continue
            if ref is None or n == saved: line.append("%7.4g (%.2g)" % (v.mean(), v.std()))
            else: r = ref[np.isfinite(ref)]; line.append("%8.4g %.2f" % (v.mean(), np.mean([(a > r).mean() + .5 * (a == r).mean() for a in v])))
        print("%-50s" % k, *("%14s" % x for x in line))
if __name__ == "__main__":
    if sys.argv[1] == "table":
        table([tuple(r) for f in sys.argv[2:] for r in np.load(f, allow_pickle=True)["res"]]); sys.exit()
    out, sets = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
    jobs = [(n, p) for n, f in sets for p in pictures(f)]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: res = pool.map(one, jobs, chunksize=2)
    errs = {e for r in res for e in r[2].get("_err", [])}
    if errs: print("ERRORS", len(errs), sorted(errs)[:12])
    keep = np.empty(len(res), dtype=object)
    for i, r in enumerate(res): keep[i] = r[:3]
    np.savez(out, res=keep)
    if os.environ.get("TIMES"): print({k: round(np.mean([r[3].get(k, 0) for r in res]), 2) for k in P or res[0][3]})
    if not os.environ.get("QUIET"): table(res)
