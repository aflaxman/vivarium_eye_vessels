"""views.py : every view of a strict readers' test (one version alone beside saved scans) against the measured numbers of that very picture. Within each test and kind (mine, saved) the leaning to "real" less the mean of the test and kind and less the reader's own mean; its correlation with every number (z in spreads of the saved scans), for my pictures and for the saved ones apart, and by group a ridge model that is judged on tests left out. A diagnostic: what do readers respond to? env LAST=first test to use, TOP."""
import glob, json, os, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from texture import AGAIN
from more import loaded, all_groups, key
from marks import marks_of
F = "/dev/shm/d/fit/"; M = F + "marks/"
TESTS = {"FS": ("w3wgnyeby", "alone_A", M + "A.npz"), "FT": ("wb4zq68zf", "alone_E1", M + "E1.npz"), "FU": ("whxqayy5e", "alone_c13", M + "c13.npz"), "FV": ("wkzkbqzjo", "alone_g7c13b", M + "g7c13.npz"), "FW": ("wjv8r6zkp", "alone_c14s", M + "cov2.npz"), "FY": ("wmddxkqpg", "alone_j2", M + "j2.npz"), "FZ": ("wasbllikg", "alone_j2b", M + "j2b.npz"), "GA": ("wrzq73vxl", "alone_she", M + "sh_e.npz"),
         "GB": ("wn5m2aa5j", "alone_va", F + "all_va.npz"), "GC": ("wjpyexjpb", "alone_r3s", M + "r3s.npz"), "GD": ("wobkzx86g", "GD", F + "s10_w1v.npz"), "GE": ("w4es1jspk", "GE", F + "s10_A6.npz"), "GF": ("wopjn0xeg", "GF", F + "s11_A7.npz"), "GG": ("wrppv7z7e", "GG2", M + "T7.npz"), "GH": ("w7v1eadjw", "GH", M + "G3.npz"), "GI": ("w932dpc0d", "GI", M + "G4.npz"), "GJ": ("w38tp6de7", "GJ", M + "GJ.npz"), "GK": ("wbi679sqg", "GK", M + "GK.npz"),
         "GM": ("wwnczyz6k", "GM", M + "GM.npz"), "GN": ("w59wvof8d", "GN", M + "GN.npz"), "GP": ("wrogfio94", "GP", M + "GP.npz"), "GQ": ("w5ekvyso2", "GQ", M + "GQ.npz"), "GR": ("woljqlei3", "GR", M + "x6c18.npz"), "GS": ("w1u53o1zq", "GS", M + "x3rc18.npz"), "GT": ("wolniqgr4", "GT", M + "x3c19.npz"), "GU": ("wosx21zn8", "GU", M + "x3rc21.npz"), "GV": ("wz0h4vi3n", "GV", M + "st3c21.npz"),
         **{h: (t, h, M + "resp_shown.npz") for h, t in dict(HA="wbxz62w63", HB="wxz9lqu48", HC="w9zhn0x61", HD="w0yf11fmg", HE="wfn75f3or", HF="wuy2ytqvt").items()}}


def views(only=None):
    real = loaded(F + "all_saved.npz"); names = [str(n) for n in real["names"]]; R = {os.path.basename(str(f)): v for f, v in zip(real["files"], real["v"])}; keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); mu, sd = np.nanmean(real["v"][keep], 0), np.nanstd(real["v"][keep], 0, ddof=1); rows, X = [], []
    for t, (task, kit, stats) in TESTS.items():
        if only and t not in only: continue
        if not os.path.exists(stats): print("no", stats); continue
        s = loaded(stats); d = {str(n): i for i, n in enumerate(s["names"])}; at = [d[n] for n in names]; mine = {os.path.basename(str(f)): v[at] for f, v in zip(s["files"], s["v"])}
        for f, kind, reader, call, lean, fine in marks_of(task, kit):
            v = (R if kind == "real" else mine).get(f)
            if v is None: print("lost", t, f); continue
            rows.append((t, kind == "real", reader, call, lean, fine, f)); X.append((v - mu) / np.where(sd > 1e-9, sd, 1))
    return rows, np.clip(np.array(X), -6, 6), names


if __name__ == "__main__":
    rows, X, names = views(os.environ["ONLY"].split(",") if os.environ.get("ONLY") else None); t = np.array([r[0] for r in rows]); real = np.array([r[1] for r in rows]); who = np.array([f"{r[0]}{r[2]}" for r in rows]); y = np.array([(r[4] + r[5]) / 2 for r in rows], float); ok = np.isfinite(X).all(0); G = {g: k & ok for g, k in all_groups(names).items()}; top = int(os.environ.get("TOP", 30)); C = {}
    for tag, m in (("mine", ~real), ("saved", real)):
        z, Z = y[m].copy(), X[m].copy(); w = who[m]
        for u in np.unique(w): k = w == u; z[k] -= z[k].mean(); Z[k] -= Z[k].mean(0)
        n = len(z); c = np.array([np.corrcoef(Z[:, j], z)[0, 1] if ok[j] and Z[:, j].std() > 1e-9 else 0 for j in range(len(names))]); C[tag] = c * np.sqrt(n - len(np.unique(w)) - 1) / np.sqrt(1 - c ** 2); print(tag, n, "views, sd of the mark within a reader", round(z.std(), 1))
        # ridge by group, tests left out
        line = []
        for g, k in G.items():
            A = Z[:, k]; A = A / (A.std(0) + 1e-9) / np.sqrt(k.sum()); p = np.zeros(n)
            for f in np.unique(t[m]): h = t[m] == f; B = A[~h]; K = B @ B.T; p[h] = A[h] @ B.T @ np.linalg.solve(K + 1.0 * np.eye(len(B)) * 1.0, z[~h])
            line.append(f"{g} {np.corrcoef(p, z)[0, 1]:+.2f}")
        print("   by group, tests left out (correlation of what is foretold with the mark):", "  ".join(line))
    a, b = C["mine"], C["saved"]; print("\nnumbers with the strongest t in my pictures (t mine, t saved):"); o = np.argsort(-np.abs(a)); seen = []
    for j in o:
        fam = " ".join(names[j].split()[:4]) if names[j].startswith("tex") else names[j].rstrip("0123456789._% ")
        if seen.count(fam) >= 2: continue
        seen.append(fam); print(f"  {a[j]:+5.1f} {b[j]:+5.1f}  {names[j]}")
        if len(seen) >= top: break
    print("\nnumbers with both t of one sign and strong (by the lesser):"); q = np.where(a * b > 0, np.minimum(np.abs(a), np.abs(b)), 0); seen = []
    for j in np.argsort(-q):
        fam = " ".join(names[j].split()[:4]) if names[j].startswith("tex") else names[j].rstrip("0123456789._% ")
        if seen.count(fam) >= 2: continue
        seen.append(fam); print(f"  {a[j]:+5.1f} {b[j]:+5.1f}  {names[j]}")
        if len(seen) >= top: break
