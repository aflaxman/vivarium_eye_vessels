"""The probes of the bound (work/probe): the held vessels, the tail and the invariants of every probe run,
against the unchanged eye of the same seed.   vprobe.py -> tables/probes.md, work/probes.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "code"))
import vmeasure as m  # noqa: E402

PROBE = HERE / "work" / "probe"
out, lines = {}, ["| eye | probe | parameters beside the stage's | held channels (whole eye) | keep parent | flow to 1e-9 | least / greatest flow ratio | lost | new of 0.485 mm2 | thin sites within 2.4 mm on another held channel | shared edges (engine) | invariants | nearest 40 um (mm), U -> probe | rows across 1.2 mm | last round with a move / rounds |", "|---|" + "---|" * 14]
for path in sorted(PROBE.glob("bounded_*.npz")):
    _, seed, variant = path.stem.split("_", 2)
    seed = int(seed)
    u = m.Eye(seed, "U")
    e = m.Eye(seed, variant, folder=PROBE)
    h = m.held(u, e)
    inv = m.invariants(e)
    t, tu = m.tail(e), m.tail(u)
    b = m.built_for(e)
    moved = e.report.get("refine_moved") or {}
    total = [a + c for a, c in zip(*moved.values())] if moved else []
    last = max([i + 1 for i, x in enumerate(total) if x > 0], default=0)
    params = e.report["params"]
    rec = dict(held=h, invariants=inv, tail=t, built_for=b, last_round=last, rounds=len(total), params=params)
    out[f"{seed}_{variant}"] = rec
    w = h["whole_eye"]
    lines.append(
        f"| {seed} | {variant} | {json.dumps({k: v for k, v in params.items() if k not in ('fine_gain', 'refine_rounds', 'refine_template', 'refine_touch', 'refine_hold') or (k, v) not in (('fine_gain', 1.5), ('refine_rounds', 40), ('refine_template', -1.0), ('refine_touch', 0.0), ('refine_hold', 1))})} "
        f"| {w['channels']} | {w['same_parent']} | {'all' if h['held_largest_relative_change'] <= 1e-9 else 'no'} | {h['held_least_flow_ratio']:.4f} / {h['held_largest_flow_ratio']:.4f} "
        f"| {w['lost_photo']} | {w['new_photo']} | {h['within_2.4']['thin_on_another_held']} of {h['within_2.4']['thin_sites']} | {inv['shared_edges_left_engine']} | {'hold' if inv['holds'] else 'FAIL'} "
        f"| {tu['nearest_ge40_mm']:.3f} -> {t['nearest_ge40_mm']:.3f} | {b['rows_on_1.2']} | {last} / {len(total)} |"
    )
(HERE / "work" / "probes.json").write_text(json.dumps(out, indent=1))
(HERE / "tables" / "probes.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# ---- a short table of the probes of the settings
NAMES = {
    "P_nohold": "the bound without the hold (`refine_hold` 0)",
    "P_touch": "the bound with the touch penalty (`refine_touch` 1)",
    "P_stress": "the bound at `fine_gain` 6 and 120 rounds",
    "P_below03": "the bound with `refine_below` 0.3",
    "P_b1": "no cap (`refine_bound` 1)",
    "P_b1_slack": "slack 0.3 without the cap (`refine_bound` 1)",
    "P_slack05_t0": "slack 0.05, template 0",
    "P_slack1": "slack 1.0",
    "P_below1": "the bound with `refine_below` 1.0",
}
short = ["| setting | eye | held channels of the eye that keep their parent | least / greatest flow of a held channel over what it was | photographed channels lost / new | thin sites within 2.4 mm on another held channel | invariants |", "|---|---|---|---|---|---|---|"]
for name, text in NAMES.items():
    for seed in (3001, 2011):
        rec = out.get(f"{seed}_{name}")
        if rec is None:
            continue
        h, w = rec["held"], rec["held"]["whole_eye"]
        exact = h["held_largest_relative_change"] <= 1e-9
        short.append(f"| {text} | {seed} | {w['same_parent']} of {w['channels']} | {'1 / 1 (to 1e-9)' if exact else '%.3f / %.3f' % (h['held_least_flow_ratio'], h['held_largest_flow_ratio'])} | {w['lost_photo']} / {w['new_photo']} | {h['within_2.4']['thin_on_another_held']} of {h['within_2.4']['thin_sites']} | {'hold' if rec['invariants']['holds'] else 'FAIL'} |")
(HERE / "tables" / "probes_short.md").write_text("\n".join(short) + "\n")

# ---- the stopping round: the stage at 80 and 120 rounds against the stage at 40
import numpy as np  # noqa: E402

rounds = ["| eye | variant | rounds | last round with a move | sites within 2.4 mm with another parent than after 40 rounds | held channels of the eye whose flow is another than after 40 rounds (by over 1 % / over 10 %) | rows of held channels with another lumen than after 40 rounds (over 1 %) | nearest row of 40 um (mm): 40 rounds -> these | rows across 1.2 mm | supplying vessels | thin rows more than 60 degrees off the radius |", "|---|" + "---|" * 10]
for seed in (3001, 2011, 2004):
    for base, probes in (("Bs", ("P_Bs_r80", "P_Bs_r120")), ("Bm", ("P_Bm_r120",))):
        if not (m.EYES / f"bounded_{seed}_{base}.npz").exists():
            continue
        e40 = m.Eye(seed, base)
        u = m.Eye(seed, "U")
        t40, b40, d40 = m.tail(e40), m.built_for(e40), m.thin_directions(e40)
        moved40 = e40.report["refine_moved"]
        last40 = max([i + 1 for i, x in enumerate(a + c for a, c in zip(*moved40.values())) if x > 0], default=0)
        rounds.append(f"| {seed} | {'B*' if base == 'Bs' else 'B-'} | 40 | {last40} | - | - | - | {t40['nearest_ge40_mm']:.3f} | {b40['rows_on_1.2']} | {b40['supplying']} | {d40['beyond_60']:.2f} |")
        for probe in probes:
            if not (PROBE / f"bounded_{seed}_{probe}.npz").exists():
                continue
            e = m.Eye(seed, probe, folder=PROBE)
            other_parent = off1 = off10 = held_n = 0
            for kind in (1, 2):
                a, b, uu = e40.trees[kind], e.trees[kind], u.trees[kind]
                near = u.r_site < m.REACH
                other_parent += int((near & (a["par"] != b["par"])).sum())
                held = uu["attached"] & (uu["par"] >= 0) & (uu["flow"] >= m.PHOTO)
                ratio = np.abs(b["flow"][held] / a["flow"][held] - 1.0)
                off1 += int((ratio > 0.01).sum())
                off10 += int((ratio > 0.10).sum())
                held_n += int(held.sum())
            hr = m.held_rows(e40, e)
            t, b, d = m.tail(e), m.built_for(e), m.thin_directions(e)
            moved = e.report["refine_moved"]
            total = [a + c for a, c in zip(*moved.values())]
            last = max([i + 1 for i, x in enumerate(total) if x > 0], default=0)
            rounds.append(f"| {seed} | {'B*' if base == 'Bs' else 'B-'} | {len(total)} | {last} | {other_parent} | {off1} / {off10} of {held_n} | {hr['lumen_off_1pct']} of {hr['rows']} | {t40['nearest_ge40_mm']:.3f} -> {t['nearest_ge40_mm']:.3f} | {b['rows_on_1.2']} | {b['supplying']} | {d['beyond_60']:.2f} |")
(HERE / "tables" / "rounds.md").write_text("\n".join(rounds) + "\n")
print("\n".join(short))
print("\n".join(rounds))
