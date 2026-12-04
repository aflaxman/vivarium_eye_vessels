"""The territories of the unchanged eye, counted by the checker's own walk (vmeasure.first_held):
how many reach into 2.4 mm, how large, how many thin sites hang on a tip, directly on a held site, on a held
site beyond the reach.   vterritories.py -> tables/territories.md"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "code"))
import vmeasure as m  # noqa: E402

SEEDS = [3001, 3002, 3003, 3004, 3005, 3006, 0, 7, 2001, 2004, 2006, 2009, 2011, 103, 104, 108]
lines = ["| eye | held channels within 2.4 mm | of them tips | thin sites within 2.4 mm | territories | sites per territory: median / 90th / most | thin sites on a tip (%) | thin sites whose parent is held (%) | thin sites whose held site lies beyond 2.4 mm (%) | cpu of the stage B- / B* / S (s) |", "|---|" + "---|" * 9]
out = {}
for seed in SEEDS:
    if not (m.EYES / f"bounded_{seed}_U.npz").exists():
        continue
    u = m.Eye(seed, "U")
    held_n = tips_n = thin_n = terr_n = on_tip = direct = beyond = 0
    sizes: list[int] = []
    for kind in (1, 2):
        t = u.trees[kind]
        channel = t["attached"] & (t["par"] >= 0)
        held = channel & (t["flow"] >= m.PHOTO)
        near = u.r_site < m.REACH
        has_held_child = np.zeros(len(held), bool)
        has_held_child[t["par"][held]] = True
        tip = held & ~has_held_child
        label = m.first_held(t["par"], held)
        thin = channel & ~held
        thin_near = thin & near
        labels_in = np.unique(label[thin_near])
        labels_in = labels_in[labels_in >= 0]
        size = np.bincount(label[thin & (label >= 0)], minlength=len(held))
        sizes += size[labels_in].tolist()
        held_n += int((held & near).sum())
        tips_n += int((tip & near).sum())
        thin_n += int(thin_near.sum())
        terr_n += len(labels_in)
        ok = thin_near & (label >= 0)
        on_tip += int(tip[label[ok]].sum())
        direct += int(held[t["par"][thin_near]].sum())
        beyond += int((u.r_site[label[ok]] >= m.REACH).sum())
    cpu = {}
    for v in ("U", "Bm", "Bs", "S"):
        p = m.EYES / f"bounded_{seed}_{v}.json"
        cpu[v] = json.loads(p.read_text())["cpu_growth_s"] if p.exists() else float("nan")
    q = np.percentile(sizes, [50, 90])
    out[seed] = dict(held=held_n, tips=tips_n, thin=thin_n, territories=terr_n, median=float(q[0]), p90=float(q[1]), most=int(max(sizes)),
                     on_tip=on_tip, direct=direct, beyond=beyond, cpu=cpu)
    lines.append(f"| {seed} | {held_n} | {tips_n} | {thin_n} | {terr_n} | {q[0]:.0f} / {q[1]:.0f} / {max(sizes)} | {100 * on_tip / thin_n:.0f} | {100 * direct / thin_n:.0f} | {100 * beyond / thin_n:.0f} | {cpu['Bm'] - cpu['U']:.1f} / {cpu['Bs'] - cpu['U']:.1f} / {cpu['S'] - cpu['U']:.1f} |")
(HERE / "work" / "territories.json").write_text(json.dumps(out, indent=1))
(HERE / "tables" / "territories.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
