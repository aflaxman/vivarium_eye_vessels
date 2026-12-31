"""marks.py : which numbers of my scans go with what the readers said of them? All strict tests of the deep layer (one version alone beside saved scans), the marks by test and by picture, against the numbers of all_stats.py in
spreads of the saved scans. Prints the tests in the order of their marks, the rank correlation over the tests of the mark with the distance by group of numbers, and of single numbers."""
import json, os, sys
import numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from layout_answer import groups_of
from texture import AGAIN
T = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/tasks/"; F = "/dev/shm/d/fit/"; M = F + "marks/"
TESTS = {"A": ("w3wgnyeby", "alone_A", M + "A.npz"), "E1": ("wb4zq68zf", "alone_E1", M + "E1.npz"), "c13": ("whxqayy5e", "alone_c13", M + "c13.npz"), "g7c13": ("wkzkbqzjo", "alone_g7c13b", M + "g7c13.npz"),
         "FW": ("wjv8r6zkp", "alone_c14s", M + "cov2.npz"), "FX": ("wbtguojyk", "alone_T2", M + "T2.npz"), "FZ": ("wasbllikg", "alone_j2b", M + "j2b.npz"), "FY": ("wmddxkqpg", "alone_j2", M + "j2.npz"), "GA": ("wrzq73vxl", "alone_she", M + "sh_e.npz"),
         "GB": ("wn5m2aa5j", "alone_va", F + "all_va.npz"), "GC": ("wjpyexjpb", "alone_r3s", M + "r3s.npz"), "GD": ("wobkzx86g", "GD", F + "s10_w1v.npz"), "GE": ("w4es1jspk", "GE", F + "s10_A6.npz"), "GF": ("wopjn0xeg", "GF", F + "s11_A7.npz"),
         "GG": ("wrppv7z7e", "GG2", M + "T7.npz"), "GH": ("w7v1eadjw", "GH", M + "G3.npz"), "GI": ("w932dpc0d", "GI", M + "G4.npz"), "GJ": ("w38tp6de7", "GJ", M + "GJ.npz"), "GK": ("wbi679sqg", "GK", M + "GK.npz")}


def marks_of(task, kit):
    """(file, kind, reader, called real, leaning, fine) of every picture that a reader saw"""
    out = json.load(open(T + task + ".output"))["result"]["readers"]; key = json.load(open(f"{S}/kits_keys/{kit}/key.json")); rows = []
    for k in key:
        p = next((q for q in (out.get(f"reader_{k['reader']}") or {}).get("pictures", []) if q["picture"] == k["picture"]), None)
        if p: rows.append((k["file"], k["kind"], k["reader"], p["call"] == "real", p["sure"] if p["call"] == "real" else 100 - p["sure"], p["how_real_the_fine_vessels"]))
    return rows


def rank(x): return np.argsort(np.argsort(x)).astype(float)
def spearman(a, b): return float(np.corrcoef(rank(a), rank(b))[0, 1])


def load():
    real = np.load(F + "all_saved.npz", allow_pickle=True); keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R, names = real["v"][keep], real["names"]; data = {}
    for n, (task, kit, stats) in TESTS.items():
        if not os.path.exists(stats): continue
        s = np.load(stats, allow_pickle=True); d = dict(zip(s["names"].tolist(), range(len(s["names"])))); v = s["v"][:, [d[k] for k in names]]; data[n] = (marks_of(task, kit), {os.path.basename(str(f)): v[i] for i, f in enumerate(s["files"])}, v)
    ok = np.isfinite(R).all(0) & (R.std(0, ddof=1) > 1e-9)
    for _, _, v in data.values(): ok &= np.isfinite(v).all(0)
    return data, names, R, ok, {os.path.basename(str(f)): R0 for f, R0 in zip(real["files"][keep], R)}


if __name__ == "__main__":
    data, names, R, ok, saved = load(); mu, sd = R.mean(0), np.where(ok, R.std(0, ddof=1), 1); G = {g: k & ok for g, k in groups_of(names).items()}; tests = list(data)
    lean = np.array([np.mean([r[4] for r in data[n][0] if r[1] != "real"]) for n in tests]); fine = np.array([np.mean([r[5] for r in data[n][0] if r[1] != "real"]) for n in tests]); ls = np.array([np.mean([r[4] for r in data[n][0] if r[1] == "real"]) for n in tests]); fs = np.array([np.mean([r[5] for r in data[n][0] if r[1] == "real"]) for n in tests])
    Z = np.array([((data[n][2] - mu) / sd).mean(0) for n in tests]); E = np.array([((data[n][2] - mu) / sd).var(0, ddof=1) / len(data[n][2]) for n in tests])
    D = np.array([[np.sqrt(max((z[k] ** 2 - e[k]).mean(), 0)) for k in G.values()] for z, e in zip(Z, E)]); all_ = np.sqrt((D ** 2).sum(1)); o = np.argsort(-fine)
    print("test   lean fine (saved)   all  " + " ".join(f"{g[:6]:>6s}" for g in G))
    for i in o: print(f"{tests[i]:6s} {lean[i]:4.0f} {fine[i]:4.0f} ({ls[i]:.0f}/{fs[i]:.0f}) {all_[i]:5.2f}  " + " ".join(f"{x:6.2f}" for x in D[i]))
    print("rank correlation with fine   " + f"{spearman(all_, fine):5.2f}  " + " ".join(f"{spearman(D[:, j], fine):6.2f}" for j in range(len(G)))); print("rank correlation with leaning" + f"{spearman(all_, lean):5.2f}  " + " ".join(f"{spearman(D[:, j], lean):6.2f}" for j in range(len(G))))
    y = (fine + lean) / 2; c = np.array([spearman(np.abs(Z[:, j]), y) if ok[j] else 0 for j in range(len(names))]); s = np.array([spearman(Z[:, j], y) if ok[j] else 0 for j in range(len(names))])
    print("\nnumbers whose distance goes with a low mark (rank correlation of |z| with the mean of both marks; mean z of the five best and the five worst tests):"); b = np.argsort(-y)[:5]; w = np.argsort(y)[:5]; seen = []
    for j in np.argsort(c):
        t = str(names[j]); fam = " ".join(t.split()[:5]) if t.startswith("tex") else t.rstrip("0123456789._")
        if seen.count(fam) >= 2: continue
        seen.append(fam); print(f"  {c[j]:+.2f}  {t:44s} saved {mu[j]:.3g}  best {Z[b, j].mean():+.2f}  worst {Z[w, j].mean():+.2f}")
        if len(seen) >= int(os.environ.get("TOP", 45)): break
