"""Which settings drive a group of numbers: the slopes of a linear answer, in spreads of the prints a step.

    python drives.py DESIGN FOLDER GROUP [HOW_MANY]
"""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
from pathlib import Path
import numpy as np
from fit3 import coded
d = json.loads(Path(sys.argv[1]).read_text()); vary = d["vary"]; names = list(vary)
t = json.loads(Path("targets3.json").read_text()); g = sys.argv[3]
runs = [json.loads(p.read_text()) for p in Path(sys.argv[2]).glob("*.json")]
runs = [r for r in runs if g in r["numbers"]]
eyes = sorted({r["eye"] for r in runs})
X = np.column_stack([coded(vary[n], np.array([r["x"][n] for r in runs])) for n in names])
E = np.array([[r["eye"] == e for e in eyes] for r in runs], float)
Y = (np.array([r["numbers"][g] for r in runs], float) - np.array(t["mean"][g])) / np.array(t["sd"][g])
Y = np.clip(np.where(np.isfinite(Y), Y, np.nanmean(Y, axis=0)), -12, 12)
A = np.concatenate([E, X], axis=1); pen = np.diag([1e-6] * len(eyes) + [8.0] * len(names))
inv = np.linalg.inv(A.T @ A + pen); B = inv @ A.T @ Y; H = A @ inv @ A.T
rest = (Y - H @ Y) / (1 - np.diag(H))[:, None]; base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]
print(len(runs), "runs; mean distance now", np.round(B[: len(eyes)].mean(axis=0), 1).tolist(), "explained", np.round(1 - (rest**2).sum(0) / (base**2).sum(0), 2).tolist())
b = B[len(eyes):]; toward = -(b * np.sign(B[: len(eyes)].mean(axis=0))).mean(axis=1)
for j in np.argsort(-np.abs(toward))[: int(sys.argv[4]) if len(sys.argv) > 4 else 12]:
    print(f"{names[j]:28s} a step up brings it {toward[j]:+6.2f} spreads nearer ", np.round(b[j], 2).tolist())
