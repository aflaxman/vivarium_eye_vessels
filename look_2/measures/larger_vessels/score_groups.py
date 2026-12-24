"""All groups against the prints for named settings on eyes: python score_groups.py FOLDER:NAME ... [full:GROUP ...]   (threads and larger vessels are measured where they are missing and kept beside the pictures)"""
import sys, json, os
L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_p"); sys.path[:0] = [L, "/dev/shm/look2"]; sys.path.insert(0, os.environ["LOOK2_SRC"])
from pathlib import Path
import numpy as np
from fit18 import targets_15
from fit14_parts import rms
from outline import G, outline
from wander import wander
from voids import voids
from larger_of_runs import groups_of
m, sd, groups = targets_15(); groups = [g for g in groups if g != "zone"]; t = json.load(open("/dev/shm/look2/prints_groups.json"))
for g in t: m[g], sd[g] = np.array(t[g]["mean"]), np.array(t[g]["sd"]); groups.append(g)


def all_numbers(folder, name):
    f = Path(folder); keep = f / "more.json"; more = json.loads(keep.read_text()) if keep.exists() else {}; out = {}
    for p in sorted(f.glob(f"{name}_*.png")):
        q = json.loads(p.with_suffix(".json").read_text())["numbers"]
        if p.stem not in more:
            raw = G(p); w = wander(raw); b = groups_of(raw); more[p.stem] = {"threads about": [float(v) for v in outline(raw)[4:12]], "wander": [float(v) for v in (*w["along_px"][:2], *w["across_px"][:3])], "voids": [float(v) for v in voids(raw)[:8]], **b}; keep.write_text(json.dumps(more))
        out[p.stem.rsplit("_", 1)[1]] = {**q, **more[p.stem]}
    return out


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("full:")]; full = [x[5:] for x in sys.argv[1:] if x.startswith("full:")]; got = {x: all_numbers(*x.split(":")) for x in a}; eyes = sorted(set.intersection(*[set(v) for v in got.values()])); print(len(eyes), "eyes:", " ".join(eyes)); print(f"{'':15s}" + "".join(f"{x.split('/')[-1][-16:]:>20s}" for x in a) + "     (each eye, the mean eye)"); tot = {x: [[], []] for x in a}
    for g in groups:
        row = ""
        for x in a:
            v = [np.array(got[x][e].get(g, [np.nan] * len(m[g])), float) for e in eyes]; one = float(np.nanmean([rms((q - m[g]) / sd[g]) for q in v])); mean = rms((np.nanmean(v, 0) - m[g]) / sd[g]); tot[x][0].append(one); tot[x][1].append(mean); row += f"{one:10.2f}{mean:10.2f}"
        print(f"{g:15s}{row}")
    print(f"{'mean':15s}" + "".join(f"{np.nanmean(tot[x][0]):10.2f}{np.nanmean(tot[x][1]):10.2f}" for x in a)); np.set_printoptions(linewidth=200, suppress=True)
    for g in full:
        print(g, "\n   prints ", np.round(m[g], 3), "\n   sd     ", np.round(sd[g], 3)); [print(f"   {x[-10:]:10s}", np.round(np.nanmean([np.array(got[x][e][g], float) for e in eyes], 0), 3)) for x in a]
