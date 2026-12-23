"""What the runs of a design on the port say: a linear answer of every number to the settings (and
to the square of each), and the settings at which the numbers would lie nearest to the prints.

    python fit2.py DESIGN.json FOLDER OUT.json [most=1.5] [quiet] [fix:NAME=VALUE ...] [weight:GROUP=W ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "probe"))
from design_port import settings_of  # noqa: E402
from numbers3 import targets3 as targets2  # noqa: E402


def coded(of: list, v: np.ndarray) -> np.ndarray:
    how, centre, width, _, _ = of
    if how == "01":
        return 2.0 * np.asarray(v, float) - 1.0
    return (v - centre) / width if how == "lin" else np.log(v / centre) / width


def plain(of: list, c: float) -> float:
    how, centre, width, least, most = of
    if how == "01":
        return float(c > 0)
    v = centre + width * c if how == "lin" else centre * float(np.exp(width * c))
    return float(np.clip(v, least, most))


def rms(z: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))


def main() -> None:
    design = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    vary, names = design["vary"], list(design["vary"])
    options = sys.argv[4:]
    limit = float(next((o[5:] for o in options if o.startswith("most=")), 1.5))
    fixed = dict(o[4:].split("=") for o in options if o.startswith("fix:"))
    weight = {k: float(v) for k, v in (o[7:].split("=") for o in options if o.startswith("weight:"))}
    mean, sd, groups = targets2()
    runs = [r for r in (json.loads(p.read_text()) for p in sorted(Path(sys.argv[2]).glob("*.json"))) if "open net" in r["numbers"]]
    eyes = sorted({r["eye"] for r in runs})
    X = np.column_stack([coded(vary[n], np.array([r["x"][n] for r in runs])) for n in names])
    E = np.array([[r["eye"] == e for e in eyes] for r in runs], dtype=float)
    Y, at = [], {}
    for g in groups:
        y = (np.array([r["numbers"][g] for r in runs], dtype=float) - mean[g]) / sd[g]
        y = np.where(np.isfinite(y), y, np.nanmean(y, axis=0))
        first = sum(a.shape[1] for a in Y)
        at[g] = slice(first, first + y.shape[1])
        Y.append(np.clip(y, -12, 12))
    Y = np.concatenate(Y, axis=1)
    base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]

    def fitted(A: np.ndarray, penalty: np.ndarray) -> tuple[float, np.ndarray]:
        inv = np.linalg.inv(A.T @ A + np.diag(penalty))
        H = A @ inv @ A.T
        rest = (Y - H @ Y) / (1.0 - np.diag(H))[:, None]
        return 1.0 - (rest**2).sum() / (base**2).sum(), inv @ A.T @ Y

    best = None
    for lam in (3.0, 10.0, 30.0):
        for squares in (None, 30.0, 100.0, 300.0):
            A = np.concatenate([E, X] + ([] if squares is None else [X**2 - 1.0]), axis=1)
            penalty = np.array([1e-6] * len(eyes) + [lam] * len(names) + ([] if squares is None else [squares] * len(names)))
            explained, B = fitted(A, penalty)
            if best is None or explained > best[0]:
                best = (explained, lam, squares, B)
    explained, lam, squares, B = best
    print(f"{len(runs)} runs; ridge {lam}, squares {squares}: {100 * explained:.1f} % of the spread explained, left one out")
    a, b = B[: len(eyes)].mean(axis=0), B[len(eyes) : len(eyes) + len(names)]
    q = np.zeros_like(b) if squares is None else B[len(eyes) + len(names) :]
    use = [g for g in groups if weight.get(g, 0.0 if g == "zone" else 1.0) > 0]

    def z_at(x: np.ndarray) -> np.ndarray:
        return a + x @ b + (x**2 - 1.0) @ q

    def cost(x: np.ndarray) -> tuple[float, np.ndarray]:
        z = z_at(x)
        total, grad = 0.0, np.zeros(len(names))
        for g in use:
            part, w = z[at[g]], weight.get(g, 1.0)
            r = np.sqrt(np.mean(part**2) + 1e-6)
            total += w * r
            grad += w * ((b[:, at[g]] + 2 * x[:, None] * q[:, at[g]]) @ part) / (len(part) * r)
        return total + 0.04 * float((x**2).sum()), grad + 0.08 * x

    results = []
    switches = [n for n in names if vary[n][0] == "01"]
    for choice in range(2 ** len(switches)):
        bounds, start = [], np.zeros(len(names))
        for j, n in enumerate(names):
            if n in switches:
                v = 1.0 if choice >> switches.index(n) & 1 else -1.0
                bounds.append((v, v))
                start[j] = v
                continue
            if n in fixed:
                v = float(coded(vary[n], np.array(float(fixed[n]))))
                bounds.append((v, v))
                start[j] = v
                continue
            how, _, _, least, most = vary[n]
            low, high = (float(coded(vary[n], np.array(max(e, 1e-9) if how == "log" else e))) for e in (least, most))
            bounds.append((max(low, -limit), min(high, limit)))
        found = minimize(cost, start, jac=True, bounds=bounds, method="L-BFGS-B")
        results.append((found.fun, found.x, {n: int(choice >> i & 1) for i, n in enumerate(switches)}))
    results.sort(key=lambda r: r[0])
    head = "".join(f"{str(r[2]) if r[2] else 'best':>18s}" for r in results)
    print(f"{'group':18s}{'centre':>10s}{head}")
    zero = z_at(np.zeros(len(names)))
    for g in groups:
        print(f"{g:18s}{rms(zero[at[g]]):10.2f}" + "".join(f"{rms(z_at(r[1])[at[g]]):18.2f}" for r in results))
    print(f"{'mean':18s}{np.mean([rms(zero[at[g]]) for g in use]):10.2f}" + "".join(f"{np.mean([rms(z_at(r[1])[at[g]]) for g in use]):18.2f}" for r in results))
    slope = np.sqrt(np.mean(b**2, axis=1))
    x = results[0][1]
    if "quiet" not in options:
        print(f"\n{'setting':24s}{'steps':>7s}{'from':>9s}{'to':>9s}{'strength':>10s}   second choice")
        for j in np.argsort(-np.abs(x)):
            n = names[j]
            more = f"{plain(vary[n], results[1][1][j]):9.3f}" if len(results) > 1 else ""
            print(f"{n:24s}{x[j]:+7.2f}{vary[n][1]:9.3f}{plain(vary[n], x[j]):9.3f}{slope[j]:10.2f}   {more}")
    for k, r in enumerate(results):
        s = settings_of(design["base"], {n: plain(vary[n], r[1][j]) for j, n in enumerate(names)})
        name = sys.argv[3] if k == 0 else sys.argv[3].replace(".json", f"_{k + 1}.json")
        Path(name).write_text(json.dumps(s, indent=1), encoding="utf-8")
        print("written", name, r[2])


if __name__ == "__main__":
    main()
