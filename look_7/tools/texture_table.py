"""texture_table.py REAL=PATTERN NAME=PATTERN ... : texture.py in groups: the root mean square of the differences of the family means from the first family, in spreads between its pictures; first line: twelve pictures of the
first family against the rest of it (mean of 20 draws). A diagnostic of where families differ, no measure of how real one is."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from texture import family
GROUPS = {"greys": lambda n: n.startswith("grey"), "low sd": lambda n: n.startswith("low") and n.endswith(" sd"), "low form": lambda n: n.startswith("low") and (n.endswith("skew") or n.endswith("kurt")),
          "corr 20": lambda n: n.startswith("low 40um autocorr"), "corr 40": lambda n: n.startswith("low 80um autocorr"), "corr 80": lambda n: n.startswith("low 160um autocorr"), "energy": lambda n: "mean mag" in n or "finest" in n, "sparse": lambda n: n.endswith("mag cv"),
          "mag ac": lambda n: "mag autocorr" in n, "mag or": lambda n: "mag corr o" in n, "mag par": lambda n: "mag corr parent" in n, "phase": lambda n: "phase" in n}


def main():
    fam = {}
    for a in sys.argv[1:]: n, _, p = a.partition("="); names, v, f = family(p, int(os.environ.get("JOBS", 3))); fam[n] = v.mean(1)
    first = next(iter(fam)); R = fam[first]; mu, sd = R.mean(0), R.std(0, ddof=1); use = sd > 1e-9; names = np.array(names); pick = {g: np.array([f(n) for n in names]) & use for g, f in GROUPS.items()}; rng = np.random.default_rng(0); print(f"{'':10s}" + "".join(f"{g:>9s}" for g in GROUPS) + "      all")
    def line(n, d): print(f"{n:10s}" + "".join(f"{np.sqrt((d[k] ** 2).mean()):9.2f}" for k in pick.values()) + f"{np.sqrt(np.mean([(d[k] ** 2).mean() for k in pick.values()])):9.2f}", flush=True)
    ds = []
    for _ in range(20): i = rng.permutation(len(R)); ds.append((R[i[:12]].mean(0) - R[i[12:]].mean(0)) / np.where(use, sd, 1))
    line("(itself)", np.sqrt(np.mean(np.square(ds), 0)))
    for n, v in fam.items():
        if n != first: line(n, (v.mean(0) - mu) / np.where(use, sd, 1))
    names = names[use]; np.savez("/dev/shm/d/texture_last.npz", names=names, **{n.replace("+", "_"): v[:, use] for n, v in fam.items()})


if __name__ == "__main__": main()
