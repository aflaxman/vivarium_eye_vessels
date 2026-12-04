"""My own data model of the test: every network by its record and by my reading of its weights (out/v4), and the
comparisons of two networks and of two sets by the definitions that the report states.

Nothing of the colleague's code or outputs is read here (not results.json, not out/rescore).

Readings of a network with a mask label, on the real development images:
  own       at the threshold of its record: the per-image Dice of the record
  graders   at ONE threshold for all images at which it marks on average what the graders mark. Two forms: `grid`, the
            nearest edge of a grid of 0.02 in logits (the colleague's way, from my histograms), and `exact` (the k-th
            largest output of the pooled pixels; v4_rescore.py)
  best      at the single threshold with the best mean Dice (grid of 0.02 as the colleague's; and my grid of 0.01)
  at(f)     at the threshold at which it marks the share f on average (nearest edge of the 0.02 grid)
a minus b:  row (own thresholds), equal (one moved to the other's marked fraction, mean of both ways), graders, best,
            and row and graders on the validation part of the real set alone.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

import mylib as L

V4 = L.OUT / "v4"
BAR = {"nullcurves": "NULL SET", "kreitner": "earlier simulator", "kreitnerstroke": "earlier simulator's pictures with stroke labels"}
DESIGNS = ["units", "lobules", "sprouts", "fitted"]
MASK_TESTS = ["octa500_3m", "rose1_svc", "giarratano"]
READINGS = ("row", "equal", "graders", "best")
ALL_READINGS = READINGS + ("row_val", "graders_val")


class Net:
    def __init__(self, rec: dict) -> None:
        self.rec = rec
        self.name, self.tag, self.test, self.seed, self.thr = rec["name"], rec["sim_tag"], rec["test_set"], rec["seed"], rec["threshold"]
        self.primary = rec["primary"]
        self.sids = [r["sid"] for r in rec["per_image"]]
        val = set(L.dev_ids(self.test)["val"])
        self.is_val = np.array([s in val for s in self.sids])
        self.own = np.array([r[self.primary] for r in rec["per_image"]])
        self.own_fraction = float(np.mean([r["pred_fraction"] for r in rec["per_image"]]))
        self.label_fraction = float(np.mean([r["label_fraction"] for r in rec["per_image"]]))
        p = V4 / f"{self.name}.json"
        self.doc = json.loads(p.read_text()) if p.exists() else None
        self._curves = None

    def curves(self):
        """Dice [image, edge] and mean marked fraction [edge] on the grid of 0.02 in logits, from my histograms."""
        if self._curves is None:
            h = np.load(V4 / f"hist__{self.name}.npz")
            assert [str(s) for s in h["sids"]] == self.sids
            edges = h["edges"]
            marked = np.cumsum(h["hist_all"][:, ::-1].astype(np.int64), axis=1)[:, ::-1][:, 1:].astype(float)
            hit = np.cumsum(h["hist_lab"][:, ::-1].astype(np.int64), axis=1)[:, ::-1][:, 1:].astype(float)
            nl, nv = h["n_label"].astype(float), h["n_valid"].astype(float)
            den = marked + nl[:, None]
            dice = np.where(den > 0, 2.0 * hit / np.maximum(den, 1.0), 1.0)
            frac = (marked / nv[:, None]).mean(axis=0)
            coarse = np.round(np.arange(-20.0, 20.0 + 1e-9, 0.02), 2)
            idx = np.searchsorted(edges, coarse - 1e-6)
            assert np.allclose(edges[idx], coarse)
            self._curves = {"edges": edges[idx], "dice": dice[:, idx], "frac": frac[idx], "label_fraction": float((nl / nv).mean()),
                            "fine_edges": edges, "fine_dice_mean": dice.mean(axis=0), "fine_frac": frac}
        return self._curves

    def reading_own(self) -> dict:
        return {"threshold": self.thr, "fraction": self.own_fraction, "dice": self.own}

    def at_edge(self, j: int) -> dict:
        c = self.curves()
        return {"threshold": L.to_prob(float(c["edges"][j])), "logit": float(c["edges"][j]), "fraction": float(c["frac"][j]), "dice": c["dice"][:, j]}

    def at_fraction(self, f: float) -> dict:
        return self.at_edge(int(np.argmin(np.abs(self.curves()["frac"] - f))))

    def graders(self) -> dict:
        return self.at_fraction(self.curves()["label_fraction"])

    def best(self) -> dict:
        return self.at_edge(int(np.argmax(self.curves()["dice"].mean(axis=0))))

    def graders_exact(self) -> dict:
        g = self.doc["graders_exact"]
        return {"threshold": g["threshold"], "logit": g["logit"], "fraction": g["fraction"], "dice": np.array(g["primary_per_image"])}


@lru_cache(maxsize=1)
def nets() -> dict:
    out = {}
    for p in sorted(L.RUNS_DEV.glob("dev__sim__*__unet__s*.json")):
        rec = json.loads(p.read_text())
        t = rec["sim_tag"]
        if t.startswith("r2_") or t in BAR or t.startswith("pilot_units_"):
            out[(t, rec["test_set"], rec["seed"])] = Net(rec)
    return out


def of(tag: str, test: str) -> list[Net]:
    n = nets()
    return [n[k] for k in sorted(n) if k[0] == tag and k[1] == test]


def tags_of(test: str) -> list[str]:
    return sorted({k[0] for k in nets() if k[1] == test})


def pair(a: Net, b: Net, exact: bool = False) -> dict:
    """a minus b, in Dice (not points), by every reading."""
    v = a.is_val
    ao, bo = a.reading_own(), b.reading_own()
    out = {"row": float((ao["dice"] - bo["dice"]).mean()), "row_val": float((ao["dice"] - bo["dice"])[v].mean())}
    ga, gb = (a.graders_exact(), b.graders_exact()) if exact else (a.graders(), b.graders())
    out["graders"] = float((ga["dice"] - gb["dice"]).mean())
    out["graders_val"] = float((ga["dice"] - gb["dice"])[v].mean())
    b_at_a = float((ao["dice"] - b.at_fraction(a.own_fraction)["dice"]).mean())
    a_at_b = float((a.at_fraction(b.own_fraction)["dice"] - bo["dice"]).mean())
    out["equal"] = 0.5 * (b_at_a + a_at_b)
    out["b_at_a"], out["a_at_b"] = b_at_a, a_at_b
    out["best"] = float((a.best()["dice"] - b.best()["dice"]).mean())
    out["a_better_on_row"] = int(((ao["dice"] - bo["dice"]) > 0).sum())
    return out


def between_seeds(tag: str, test: str, exact: bool = False) -> dict | None:
    """What two trainings of one set differ by: per reading the difference of the pair farthest apart by that reading."""
    mine = of(tag, test)
    if len(mine) < 2:
        return None
    worst: dict = {"n_seeds": len(mine)}
    for i in range(len(mine)):
        for j in range(i + 1, len(mine)):
            p = pair(mine[i], mine[j], exact)
            for r in ALL_READINGS:
                if r not in worst or abs(p[r]) > abs(worst[r]):
                    worst[r] = p[r]
    return worst


def set_pair(a_tag: str, b_tag: str, test: str, exact: bool = False) -> dict | None:
    a, b = of(a_tag, test), of(b_tag, test)
    if not a or not b:
        return None
    ps = [pair(x, y, exact) for x in a for y in b]
    out: dict = {"a": a_tag, "b": b_tag, "test": test, "n_a": len(a), "n_b": len(b), "pairings": ps,
                 "marks_real_a": [x.own_fraction for x in a], "marks_real_b": [y.own_fraction for y in b]}
    for r in ALL_READINGS:
        vals = [p[r] for p in ps]
        out[r] = {"mean": float(np.mean(vals)), "min": float(min(vals)), "max": float(max(vals)), "n": len(vals)}
    sa, sb = between_seeds(a_tag, test, exact), between_seeds(b_tag, test, exact)
    out["spread"] = {r: (max(abs(s[r]) for s in (sa, sb) if s) if (sa or sb) else None) for r in ALL_READINGS}
    out["between_seeds_a"], out["between_seeds_b"] = sa, sb
    return out


def summarise(pairs: list[dict]) -> dict:
    """Several pairs of sets that answer one question: the mean of their means, the range over every pairing."""
    out: dict = {"pairings": sum(len(p["pairings"]) for p in pairs)}
    for r in ALL_READINGS:
        out[r] = {"mean": float(np.mean([p[r]["mean"] for p in pairs])), "min": min(p[r]["min"] for p in pairs), "max": max(p[r]["max"] for p in pairs),
                  "spread": max((p["spread"][r] for p in pairs if p["spread"][r] is not None), default=None)}
    for side in ("a", "b"):
        v = [x for p in pairs for x in p[f"marks_real_{side}"]]
        out[f"marks_real_{side}"] = {"mean": float(np.mean(v)), "min": min(v), "max": max(v)}
    return out


def set_row(tag: str, test: str) -> dict | None:
    """Every seed of a set on a test with a mask label."""
    mine = of(tag, test)
    if not mine:
        return None
    g, b, ge = [n.graders() for n in mine], [n.best() for n in mine], [n.graders_exact() for n in mine]
    return {"tag": tag, "test": test, "seeds": [n.seed for n in mine], "thresholds": [n.thr for n in mine],
            "own": [float(n.own.mean()) for n in mine], "own_val": [float(n.own[n.is_val].mean()) for n in mine],
            "marks_real": [n.own_fraction for n in mine], "graders_mark": mine[0].label_fraction,
            "marks_own": [n.doc["own"]["val"]["marks"] for n in mine], "label_own": [n.doc["own"]["val"]["label"] for n in mine],
            "marks_train": [n.doc["own"]["train"]["marks"] for n in mine if "train" in n.doc["own"]], "label_train": [n.doc["own"]["train"]["label"] for n in mine if "train" in n.doc["own"]],
            "graders": [float(x["dice"].mean()) for x in g], "graders_val": [float(x["dice"][n.is_val].mean()) for x, n in zip(g, mine)],
            "graders_threshold": [x["threshold"] for x in g], "graders_logit": [x["logit"] for x in g],
            "graders_exact": [float(x["dice"].mean()) for x in ge], "graders_exact_threshold": [x["threshold"] for x in ge],
            "best": [float(x["dice"].mean()) for x in b], "best_threshold": [x["threshold"] for x in b], "best_logit": [x["logit"] for x in b],
            "best_fine": [n.doc["best"]["dice"] for n in mine],
            "cldice_own": [n.rec["summary"]["cldice"]["mean"] for n in mine], "cldice_graders": [n.doc["graders_exact"]["cldice"] for n in mine],
            "cl_recall_graders": [n.doc["graders_exact"]["cl_recall"] for n in mine], "cl_precision_graders": [n.doc["graders_exact"]["cl_precision"] for n in mine],
            "set_label_fraction": mine[0].rec.get("sim_label_fraction")}


def filter_row(test: str) -> dict:
    """The best of the two tuned filters: the one whose search reached the higher score on its training images."""
    recs = [json.loads(p.read_text()) for p in sorted(L.RUNS_DEV.glob(f"dev__filter__{test}__*.json"))]
    best = max(recs, key=lambda r: r["train_score"])
    prim = best["primary"]
    val = set(L.dev_ids(test)["val"])
    v = np.array([r[prim] for r in best["per_image"]])
    iv = np.array([r["sid"] in val for r in best["per_image"]])
    s = best["summary"]
    out = {"method": best["method"], "whole": float(v.mean()), "val": float(v[iv].mean()), "train": float(v[~iv].mean()), "marks_real": s["pred_fraction"]["mean"],
           "cldice": s["cldice"]["mean"], "cl_recall": s["cl_recall"]["mean"], "cl_precision": s["cl_precision"]["mean"], "record": best}
    if "zone_fraction" in s:
        out["cl_recall_t1"], out["zone_pred_fraction"] = s["cl_recall_t1"]["mean"], s["zone_pred_fraction"]["mean"]
        out["share_in_zone_colleagues_formula"] = float(np.mean([r["zone_pred_fraction"] * r["zone_fraction"] / r["pred_fraction"] for r in best["per_image"] if r["pred_fraction"] > 0]))
        out["zone_cl_precision"] = s["zone_cl_precision"]["mean"]
    return out


def mean(v):
    return None if v is None or len(v) == 0 else float(np.mean(v))
