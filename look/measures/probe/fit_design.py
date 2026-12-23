"""What the runs of a design say about the settings: a linear answer of every number, and the
settings at which the numbers would lie nearest to those of the prints.

    python fit_design.py DESIGN.json FOLDER[,FOLDER...] OUT.json [most]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
T = HERE.parent
sys.path.insert(0, str(T))
sys.path.insert(0, str(HERE))
import assoc  # noqa: E402
from make_tiles import grey  # noqa: E402
from one_run import numbers_of  # noqa: E402
from texture import PICTURES  # noqa: E402

WEIGHT = {"fine-fine much": 1.0, "fine-fine same": 1.0, "wide-wide much": 1.0, "wide-wide same": 1.0, "wide-fine much": 1.0,
          "wide-fine same": 1.0, "correlation": 1.0, "bands": 1.0, "along": 1.0, "belt": 1.0, "belt out": 1.0, "beside": 1.0, "zone": 0.0}


def targets() -> tuple[dict, dict, list[str]]:
    keep = HERE / "targets.json"
    if keep.exists():
        d = json.loads(keep.read_text())
        return {k: np.array(v) for k, v in d["mean"].items()}, {k: np.array(v) for k, v in d["sd"].items()}, d["groups"]
    prints = assoc.Prints()
    of = {}
    for n in prints.names:
        path, barred = PICTURES[n]
        of[n] = numbers_of(grey(str(path)), prints.reference, barred)
    groups = list(of[prints.names[0]])
    mean, sd = {}, {}
    for g in groups:
        table = np.array([of[n][g] for n in prints.names], dtype=float)
        mean[g] = np.nanmean(table, axis=0)
        if g in prints.sd:
            sd[g] = prints.sd[g].ravel()
        else:
            spread = np.array([np.nanstd(c, ddof=1) if np.isfinite(c).sum() > 2 else 0.2 * abs(np.nanmean(c)) for c in table.T])
            sd[g] = np.maximum(spread, 0.05 * np.abs(mean[g]) + 1e-3)
    keep.write_text(json.dumps({"mean": {k: v.tolist() for k, v in mean.items()}, "sd": {k: v.tolist() for k, v in sd.items()},
                                "groups": groups}), encoding="utf-8")
    return mean, sd, groups


def rms(z: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))


def main() -> None:
    design = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    names = list(design["vary"])
    mean, sd, groups = targets()
    runs = []
    for folder in sys.argv[2].split(","):
        runs += [json.loads(p.read_text()) for p in sorted(Path(folder).glob("*.json")) if "settings" not in p.name]
    print(len(runs), "runs")
    eyes = sorted({r["eye"] for r in runs})
    X = np.zeros((len(runs), len(names)))
    for j, name in enumerate(names):
        how, centre, width, least, most = design["vary"][name]
        v = np.array([r["x"][name] for r in runs])
        X[:, j] = (v - centre) / width if how == "lin" else np.log(v / centre) / width
    E = np.array([[r["eye"] == e for e in eyes] for r in runs], dtype=float)
    Y, at = [], {}
    for g in groups:
        y = (np.array([r["numbers"][g] for r in runs], dtype=float) - mean[g]) / sd[g]
        y = np.where(np.isfinite(y), y, np.nanmean(y, axis=0))
        at[g] = slice(sum(a.shape[1] for a in Y), sum(a.shape[1] for a in Y) + y.shape[1])
        Y.append(np.clip(y, -15, 15))
    Y = np.concatenate(Y, axis=1)
    A = np.concatenate([E, X], axis=1)
    best = None
    for lam in (3.0, 10.0, 30.0, 100.0):
        reg = np.diag([1e-6] * len(eyes) + [lam] * len(names))
        inv = np.linalg.inv(A.T @ A + reg)
        H = A @ inv @ A.T
        rest = (Y - H @ Y) / (1.0 - np.diag(H))[:, None]
        base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]
        explained = 1.0 - (rest**2).sum() / (base**2).sum()
        if best is None or explained > best[0]:
            best = (explained, lam, inv @ A.T @ Y)
    explained, lam, B = best
    print(f"ridge {lam}: {100 * explained:.1f} % of the spread between runs explained, left one out")
    a, b = B[: len(eyes)].mean(axis=0), B[len(eyes):]

    def groups_at(x: np.ndarray) -> dict[str, float]:
        z = a + x @ b
        return {g: rms(z[at[g]]) for g in groups}

    use = [g for g in groups if WEIGHT[g] > 0]

    def cost(x: np.ndarray) -> tuple[float, np.ndarray]:
        z = a + x @ b
        total, grad = 0.0, np.zeros(len(names))
        for g in use:
            part = z[at[g]]
            r = np.sqrt(np.mean(part**2) + 1e-6)
            total += WEIGHT[g] * r
            grad += WEIGHT[g] * (b[:, at[g]] @ part) / (len(part) * r)
        total += 0.03 * float((x**2).sum())
        return total, grad + 0.06 * x

    bounds = []
    for name in names:
        how, centre, width, least, most = design["vary"][name]
        low = (least - centre) / width if how == "lin" else np.log(max(least, 1e-9) / centre) / width
        high = (most - centre) / width if how == "lin" else np.log(most / centre) / width
        limit = float(sys.argv[4]) if len(sys.argv) > 4 else 1.8
        bounds.append((max(low, -limit), min(high, limit)))
    found = minimize(cost, np.zeros(len(names)), jac=True, bounds=bounds, method="L-BFGS-B")
    zero, now = groups_at(np.zeros(len(names))), groups_at(found.x)
    print(f"{'group':18s}{'at the centre':>14s}{'at the best':>13s}")
    for g in groups:
        print(f"{g:18s}{zero[g]:14.2f}{now[g]:13.2f}")
    print(f"{'mean':18s}{np.mean([zero[g] for g in use]):14.2f}{np.mean([now[g] for g in use]):13.2f}")
    out = {}
    order = np.argsort(-np.abs(found.x))
    # what each setting does: the change of the mean by one spread of it
    slope = [np.sqrt(np.mean(b[j] ** 2)) for j in range(len(names))]
    print(f"\n{'setting':18s}{'steps':>7s}{'from':>9s}{'to':>9s}{'strength':>10s}")
    for j in order:
        how, centre, width, least, most = design["vary"][names[j]]
        v = centre + width * found.x[j] if how == "lin" else centre * np.exp(width * found.x[j])
        out[names[j]] = float(np.clip(v, least, most))
        print(f"{names[j]:18s}{found.x[j]:+7.2f}{centre:9.3f}{out[names[j]]:9.3f}{slope[j]:10.2f}")
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
