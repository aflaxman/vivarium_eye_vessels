"""Markdown tables for panel.md from panel_scores.json (numbers only; the prose is written by hand)."""

import json
import sys

s = json.load(open(sys.argv[1]))
G = ["real", "mesh", "units", "growth", "standin"]
NAME = {"real": "real exports", "mesh": "mesh", "units": "units", "growth": "growth", "standin": "stand-in"}


def cell(d: dict) -> str:
    return (
        f"{d['p_real_mean']:.1f} ({d['p_real_min']} to {d['p_real_max']}) | "
        f"{100 * d['share_above_50']:.0f} % | {d['anatomy_mean']:.1f} | {d['instrument_mean']:.1f}"
    )


print("TABLE A")
print("| Group | Slab | Tiles | Mean probability of being real (lowest to highest score) | Scored above 50 | Anatomy | Instrument |")
print("|---|---|---|---|---|---|---|")
for g in G:
    for sl in ("superficial", "deep"):
        d = s["by_group_slab"][f"{g}|{sl}"]
        print(f"| {NAME[g]} | {sl} | {d['n_tiles']} | {cell(d)} |")
    d = s["by_group"][g]
    print(f"| {NAME[g]} | both | {d['n_tiles']} | {cell(d)} |")

print("\nTABLE B")
print("| Group | Slab | Topcon (real: Triton; simulated: preset triton_3mm) | Zeiss (real: PLEX Elite; simulated: preset plex_3mm) |")
print("|---|---|---|---|")
for g in G:
    for sl in ("superficial", "deep"):
        a = s["by_group_slab_device"][f"{g}|{sl}|Topcon"]
        b = s["by_group_slab_device"][f"{g}|{sl}|Zeiss"]
        f = lambda d: f"{d['p_real_mean']:.1f}; {100 * d['share_above_50']:.0f} %; {d['anatomy_mean']:.1f}; {d['instrument_mean']:.1f} ({d['n_tiles']} tiles)"
        print(f"| {NAME[g]} | {sl} | {f(a)} | {f(b)} |")

print("\nTABLE C")
print("| Group | Slab | Rater 1 | Rater 2 | Rater 3 |")
print("|---|---|---|---|---|")
for g in G:
    for sl in ("superficial", "deep"):
        row = []
        for r in (1, 2, 3):
            d = s["by_group_slab_rater"][f"{g}|{sl}|rater_{r}"]
            row.append(f"{d['p_real_mean']:.1f}; {100 * d['share_above_50']:.0f} %; {d['anatomy_mean']:.1f}; {d['instrument_mean']:.1f}")
        print(f"| {NAME[g]} | {sl} | " + " | ".join(row) + " |")

print("\nTABLE D (matched tiles: same eye, preset and slab)")
print("| Pair | Slab | First higher | Second higher | Equal | Mean difference |")
print("|---|---|---|---|---|---|")
for k, v in s["matched"]["pairs"].items():
    pair, sl = k.split("|")
    a, b = pair.split("_minus_")
    print(f"| {a} against {b} | {sl} | {v['higher']} | {v['lower']} | {v['equal']} | {v['mean_difference']:+.2f} |")

print("\nTABLE E (matched rows)")
print("| Eye | Preset | Slab | mesh (tile: r1, r2, r3) | units | growth |")
print("|---|---|---|---|---|---|")
for row in s["matched"]["rows"]:
    f = lambda d: f"{d['tile'][5:8]}: {d['p_real'][0]}, {d['p_real'][1]}, {d['p_real'][2]}"
    print(f"| {row['eye']} | {row['preset']} | {row['slab']} | {f(row['mesh'])} | {f(row['units'])} | {f(row['growth'])} |")

print("\nTABLE F (mean rank among the 16 simulated tiles of a slab, 1 = judged most real)")
print("| Group | Slab | Rater 1 | Rater 2 | Rater 3 |")
print("|---|---|---|---|---|")
for g in G[1:]:
    for sl in ("superficial", "deep"):
        print(f"| {NAME[g]} | {sl} | " + " | ".join(f"{s['rank_among_simulated'][f'{g}|{sl}|rater_{r}']:.1f}" for r in (1, 2, 3)) + " |")
print("\nseparation", s["separation"])
print("agreement", s["agreement_spearman"])
# stand-in tiles by device and slab, each score
for t in s["tiles"]:
    if t["group"] == "standin":
        print(t["tile"], t["device"], t["slab"], t["eye"], t["p_real"])
