"""Step 4: each difference between two sets, and how much of it is how MUCH a network marks.

    python -I v6_effects.py

From the histograms of v4_rescore.py (per image: the network's output over all valid pixels and over the labelled
ones) the Dice of every development image and the mean marked fraction follow at any threshold. For a pair of
networks a and b on one test:

  row          a and b each at its own threshold (the threshold of its record): the difference of the report
  b at a's     b's threshold moved until b marks, on average over the development images, what a marks at its own
  a at b's     the same the other way round
  at label     both thresholds moved until each marks, on average, what the graders marked (ONE threshold per
               network for all images: an operating point, not an oracle per image)
  best         each at the single threshold that gives it the best mean Dice on the development part (uses the real
               labels: a diagnosis)
  break even   each marking, IN EACH IMAGE, as many pixels as that image's label holds (the report's reading 3)

"Explained by the fraction" is the row difference minus the difference at equal marked fractions (mean of "b at
a's" and "a at b's"). Thresholds move in steps of 0.02 logits; the fraction reached is printed with every number.
Only tests with a mask label (Dice); the deep test is in v6b_deep.py. Output: out/v6_effects.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib  # noqa: E402

V4 = vlib.OUT / "v4"
PAIRS = [
    ("capillaries against trees only, picture plane", "units_export_svc", "trees_export_svc"),
    ("capillaries against trees only, thin volume (units)", "units_physics_svc", "trees_physics_svc"),
    ("capillaries against trees only, thin volume (mesh)", "mesh_physics_svc", "trees_physics_svc"),
    ("thin twigs (mesh against mesh without twigs), thin volume", "mesh_physics_svc", "meshnotwigs_physics_svc"),
    ("capillary design (units against mesh), thin volume", "units_physics_svc", "mesh_physics_svc"),
    ("instrument (picture plane against thin volume), units", "units_export_svc", "units_physics_svc"),
    ("instrument (picture plane against thin volume), trees only", "trees_export_svc", "trees_physics_svc"),
]
BAR = {"null set": "nullcurves", "earlier simulator": "kreitner", "earlier simulator, stroke label": "kreitnerstroke"}


class Net:
    def __init__(self, record: str) -> None:
        self.record = record
        self.doc = json.loads((V4 / f"{record}.json").read_text())
        h = np.load(V4 / f"hist__{record}.npz")
        self.edges = h["edges"]
        self.n_valid, self.n_label = h["n_valid"].astype(float), h["n_label"].astype(float)
        self.parts = h["parts"]
        ca = np.cumsum(h["hist_all"][:, ::-1].astype(np.int64), axis=1)[:, ::-1]
        cl = np.cumsum(h["hist_lab"][:, ::-1].astype(np.int64), axis=1)[:, ::-1]
        self.marked = ca[:, 1:].astype(float)  # [image, j]: pixels with output >= edges[j]
        self.hit = cl[:, 1:].astype(float)
        den = self.marked + self.n_label[:, None]
        self.dice = np.where(den > 0, 2.0 * self.hit / np.maximum(den, 1.0), 1.0)  # [image, j]
        self.fraction = (self.marked / self.n_valid[:, None]).mean(axis=0)  # mean marked fraction at edge j
        self.thr = self.doc["threshold_of_the_record"]
        self.label_fraction = float((self.n_label / self.n_valid).mean())
        self.own_label = self.doc["set_label_fraction"]["mine"]
        self.rows = {r["sid"]: r for r in self.doc["per_image"]}
        self.sids = [r["sid"] for r in self.doc["per_image"]]

    def own(self) -> dict:
        d = np.array([self.rows[s]["dice"] for s in self.sids])
        f = float(np.mean([self.rows[s]["pred_fraction"] for s in self.sids]))
        return {"threshold": self.thr, "fraction": f, "dice": d}

    def at_fraction(self, f: float) -> dict:
        j = int(np.argmin(np.abs(self.fraction - f)))
        return {"threshold": float(1.0 / (1.0 + np.exp(-self.edges[j]))), "fraction": float(self.fraction[j]), "dice": self.dice[:, j]}

    def best(self) -> dict:
        j = int(np.argmax(self.dice.mean(axis=0)))
        return {"threshold": float(1.0 / (1.0 + np.exp(-self.edges[j]))), "fraction": float(self.fraction[j]), "dice": self.dice[:, j]}

    def break_even(self) -> dict:
        return {"threshold": None, "fraction": self.label_fraction, "dice": np.array([self.rows[s]["break_even_dice"] for s in self.sids])}

    def check(self) -> float:
        """The histogram against the scores at the record's threshold: largest difference of the mean Dice."""
        z = np.log(self.thr / (1.0 - self.thr))
        j = int(np.argmin(np.abs(self.edges - z)))
        return float(abs(self.dice[:, j].mean() - self.own()["dice"].mean()))


def cmp(a: dict, b: dict) -> dict:
    d = a["dice"] - b["dice"]
    return {"a": float(a["dice"].mean()), "b": float(b["dice"].mean()), "difference": float(d.mean()), "sd": float(d.std(ddof=1)), "a_better_on": int((d > 0).sum()), "n": int(len(d)),
            "fraction_a": a["fraction"], "fraction_b": b["fraction"], "threshold_a": a["threshold"], "threshold_b": b["threshold"]}


def pair(a: Net, b: Net) -> dict:
    lf = a.label_fraction
    out = {"row": cmp(a.own(), b.own()), "b_at_a's_fraction": cmp(a.own(), b.at_fraction(a.own()["fraction"])), "a_at_b's_fraction": cmp(a.at_fraction(b.own()["fraction"]), b.own()),
           "both_at_the_labelled_fraction": cmp(a.at_fraction(lf), b.at_fraction(lf)), "each_at_its_best_threshold": cmp(a.best(), b.best()), "break_even_per_image": cmp(a.break_even(), b.break_even()),
           "own_label_fraction": [a.own_label, b.own_label], "real_label_fraction": lf}
    eq = 0.5 * (out["b_at_a's_fraction"]["difference"] + out["a_at_b's_fraction"]["difference"])
    out["at_equal_marked_fractions"] = eq
    out["explained_by_the_fraction"] = out["row"]["difference"] - eq
    return out


def main() -> int:
    doc: dict = {"networks": {}, "pairs": [], "against_the_bar": [], "between_seeds": []}
    nets: dict[tuple[str, str, int], Net] = {}
    for p in sorted(V4.glob("dev__sim__*.json")):
        d = json.loads(p.read_text())
        if d["primary"] != "dice":
            continue
        n = Net(p.stem)
        nets[(d["tag"].removeprefix("pilot_"), d["test"], d["seed"])] = n
        own, lab, best, be = n.own(), n.at_fraction(n.label_fraction), n.best(), n.break_even()
        doc["networks"][p.stem] = {
            "set": d["tag"], "test": d["test"], "seed": d["seed"], "own_label_fraction": n.own_label, "real_label_fraction": n.label_fraction,
            "own_threshold": {"threshold": n.thr, "fraction": own["fraction"], "dice": float(own["dice"].mean())},
            "at_the_labelled_fraction": {"threshold": lab["threshold"], "fraction": lab["fraction"], "dice": float(lab["dice"].mean())},
            "best_single_threshold": {"threshold": best["threshold"], "fraction": best["fraction"], "dice": float(best["dice"].mean())},
            "break_even_per_image": float(np.nanmean(be["dice"])), "histogram_check": n.check(),
            "on_its_own_validation_pictures": d["on_its_own_validation_pictures"],
        }
    for test in ("octa500_3m", "rose1_svc", "giarratano"):
        for what, an, bn in PAIRS:
            for sa in (0, 1):
                for sb in (0, 1):
                    if (an, test, sa) in nets and (bn, test, sb) in nets:
                        doc["pairs"].append({"what": what, "test": test, "a": an, "b": bn, "seed_a": sa, "seed_b": sb, **pair(nets[(an, test, sa)], nets[(bn, test, sb)])})
        for (name, t, seed), n in sorted(nets.items()):
            if t != test or name in BAR.values():
                continue
            for label, tag in BAR.items():
                if (tag, test, 0) in nets:
                    doc["against_the_bar"].append({"test": test, "a": name, "seed_a": seed, "b": label, **pair(n, nets[(tag, test, 0)])})
        for name in ("units_export_svc", "trees_export_svc", "nullcurves", "kreitner"):
            for sa, sb in ((0, 1), (0, 2), (1, 2)):
                if (name, test, sa) in nets and (name, test, sb) in nets:
                    doc["between_seeds"].append({"test": test, "set": name, "seed_a": sa, "seed_b": sb, **pair(nets[(name, test, sa)], nets[(name, test, sb)])})
    (vlib.OUT / "v6_effects.json").write_text(json.dumps(doc, indent=1))

    print("largest difference between a histogram's mean Dice and the scores at the record's threshold:", f"{max(v['histogram_check'] for v in doc['networks'].values()):.1e}")
    for test in ("octa500_3m", "rose1_svc", "giarratano"):
        print(f"\n=== {test}: each network (label of the set / marks on real / graders; Dice at own threshold | at the graders' mean fraction, one threshold | best single threshold | break even per image)")
        for k, v in doc["networks"].items():
            if v["test"] != test:
                continue
            o, l, b = v["own_threshold"], v["at_the_labelled_fraction"], v["best_single_threshold"]
            val = v["on_its_own_validation_pictures"]
            print(f"  {v['set']:32s} s{v['seed']}  {v['own_label_fraction']:.3f} / {o['fraction']:.3f} / {v['real_label_fraction']:.3f}   {o['dice']:.3f} at {o['threshold']:<5} | "
                  f"{l['dice']:.3f} at {l['threshold']:.4f} ({l['fraction']:.3f}) | {b['dice']:.3f} at {b['threshold']:.4f} ({b['fraction']:.3f}) | {v['break_even_per_image']:.3f}"
                  f"   own validation pictures: Dice {val['dice']:.3f}, marks {val['pred_fraction']:.3f} / label {val['label_fraction']:.3f}")
        print(f"--- {test}: pairs (a minus b, points of Dice): row | b at a's fraction | a at b's fraction | both at the graders' fraction | best single thresholds | break even; explained by the fraction")
        for p in doc["pairs"]:
            if p["test"] != test:
                continue
            g = lambda k: 100 * p[k]["difference"]  # noqa: E731
            print(f"  {p['what'][:52]:52s} s{p['seed_a']}-s{p['seed_b']}  {g('row'):+6.1f} ({p['row']['a_better_on']:3d} of {p['row']['n']}) | {g('b_at_a' + chr(39) + 's_fraction'):+5.1f} | "
                  f"{g('a_at_b' + chr(39) + 's_fraction'):+5.1f} | {g('both_at_the_labelled_fraction'):+5.1f} | {g('each_at_its_best_threshold'):+5.1f} | {g('break_even_per_image'):+5.1f} ; "
                  f"{100 * p['explained_by_the_fraction']:+5.1f}   labels {p['own_label_fraction'][0]:.3f} / {p['own_label_fraction'][1]:.3f}, marks {p['row']['fraction_a']:.3f} / {p['row']['fraction_b']:.3f}")
        print(f"--- {test}: between two seeds of a set (seed a minus seed b)")
        for p in doc["between_seeds"]:
            if p["test"] == test:
                print(f"  {p['set']:20s} s{p['seed_a']}-s{p['seed_b']} row {100 * p['row']['difference']:+5.1f} | at equal fractions {100 * p['at_equal_marked_fractions']:+5.1f} | at the graders' fraction "
                      f"{100 * p['both_at_the_labelled_fraction']['difference']:+5.1f} | best {100 * p['each_at_its_best_threshold']['difference']:+5.1f} | break even {100 * p['break_even_per_image']['difference']:+5.1f}")
        print(f"--- {test}: against the bar, seed 0 of the bar (set minus bar): row | at equal marked fractions | both at the graders' fraction | best | break even")
        for p in doc["against_the_bar"]:
            if p["test"] == test:
                print(f"  {p['a']:26s} s{p['seed_a']} minus {p['b']:32s} {100 * p['row']['difference']:+6.1f} | {100 * p['at_equal_marked_fractions']:+6.1f} | "
                      f"{100 * p['both_at_the_labelled_fraction']['difference']:+6.1f} | {100 * p['each_at_its_best_threshold']['difference']:+6.1f} | {100 * p['break_even_per_image']['difference']:+6.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
