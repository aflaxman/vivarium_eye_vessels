"""The package's anatomy card (vnv.anatomy.anatomy_card) on the node tables of my twelve eyes: the three
distances from the fovea to the nearest vessel, per eye and variant, in DFD and in tolerances from the target.

    py.sh code/card.py      -> work/card.json, work/card.md
"""
import json

import numpy as np

from common import EYES, FRESH_SIX, ORDER, WORK, load_nodes
from vivarium_eye_vessels.vnv import anatomy

targets = anatomy.targets()
QUANTITIES = ("fovea_to_vessel_dfd", "fovea_to_vessel_gt40um_dfd", "fovea_to_vessel_gt60um_dfd")
short = {"U": "U", "S": "S", "Bm": "B-", "B0": "B0", "Bs": "B*"}
result = {}
for seed in EYES:
    result[seed] = {}
    for name in ORDER:
        card = anatomy.anatomy_card(load_nodes(seed, name))
        result[seed][name] = {q: float(card[q]) for q in QUANTITIES}
    print(seed, {n: round(result[seed][n]["fovea_to_vessel_gt40um_dfd"], 3) for n in ORDER}, flush=True)
(WORK / "card.json").write_text(json.dumps(result, indent=1))
lines = ["# The package's anatomy card on my twelve eyes: nearest vessel to the fovea (DFD)", ""]
for q in QUANTITIES:
    row = targets[q]
    target, tolerance = float(getattr(row, "target", getattr(row, "value", float("nan")))), float(row.tolerance)
    lines += [f"**{q}** (target {target:.4f}, tolerance {tolerance:.4f}; two tolerances too near is below {target - 2 * tolerance:.4f})", "", "| eye | " + " | ".join(short[n] for n in ORDER) + " |", "|---|" + "---|" * len(ORDER)]
    values = {n: np.array([result[s][n][q] for s in EYES]) for n in ORDER}
    for i, seed in enumerate(EYES):
        lines.append(f"| {seed}{' (fresh)' if seed in FRESH_SIX else ''} | " + " | ".join(f"{values[n][i]:.3f}" for n in ORDER) + " |")
    lines.append("| **mean** | " + " | ".join(f"{np.nanmean(values[n]):.3f}" for n in ORDER) + " |")
    lines.append("| **least eye** | " + " | ".join(f"{np.nanmin(values[n]):.3f} ({EYES[int(np.nanargmin(values[n]))]})" for n in ORDER) + " |")
    lines.append("| **eyes more than two tolerances too near** | " + " | ".join(f"{int((values[n] < target - 2 * tolerance).sum())} of 12" for n in ORDER) + " |")
    lines.append("| **eyes more than one tolerance too near** | " + " | ".join(f"{int((values[n] < target - tolerance).sum())} of 12" for n in ORDER) + " |")
    lines.append("| **eyes that move by more than half a tolerance against U** | " + " | ".join(f"{int((np.abs(values[n] - values['U']) > 0.5 * tolerance).sum())} of 12" for n in ORDER) + " |")
    lines.append("")
(WORK / "card.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
