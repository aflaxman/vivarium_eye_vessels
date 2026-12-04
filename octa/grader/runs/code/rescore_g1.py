"""The networks of stage 2 read again from their saved weights, and what each marks on real pictures against the graders.

    python -I rescore_g1.py --missing [--max N]     the next N networks of this stage that lack a reading (default 3) and
                                                     one comparison network; --max 0: everything that is missing
    python -I rescore_g1.py --list                   what is done and what is missing (no PyTorch)

Two readings per network, both on the real DEVELOPMENT parts (training and validation parts; this file and the
library it uses have no path to a test part):

1. out/rescore/<record>.json and hist__<record>.npz: by the transfer experiment's rescore.py, used UNCHANGED (a copy
   with the checksum of the original: code/transfer_copy/; only its output folder is set to mine). It gives each
   network at its own threshold, at the ONE threshold at which it marks on average what the graders mark, at its best
   single threshold, and on the validation part alone; and it makes the harness's record again from the weights.
   Only for the networks of this stage (the jobs of code/jobs.json). The readings of the round 2 networks and of the
   bar are the transfer experiment's own files (octa/round2/judging/transfer/out/rescore/), read by report_g1.py.

2. out/marks/<record>.json (mine): what the network marks against what the graders mark, at its own threshold and at
   the graders' mean fraction, as means over the development pictures and over the validation part alone:
     marked, label        share of the picture that the network / the graders mark
     missed               share of the label's pixels that the network leaves unmarked
     outside              share of the network's marks that lie outside the label
     far_outside          share of the marks further than 2 px from any label pixel (a vessel the graders did not mark,
                          not a stroke drawn a little wider)
     far_missed           share of the label further than 2 px from any mark (a vessel not found, not a stroke drawn
                          a little narrower)
   ROSE-1 superficial also: the label's two kinds apart (thick pixels unmarked; hand-drawn lines off thick with no mark
   on them or beside them; where the marks lie: on thick, at a line off thick, elsewhere) and the frame of 32 px at the
   border of the picture against the inside (the colleague's reading: the graders mark less towards the border).
   ROSE-1 deep also: the centre-line scores, and the share of the marks that lies in the labelled zone.
   For the networks of this stage and, for comparison, for seed 0 of the round 2 networks trained on the same
   pictures with the labels before, of the lumen-cut large2 sets, of the deep sets of the form "loss", of the earlier
   simulator and of the null set.

ROSE pictures are read; only numbers per picture are written, nothing image-like. PyTorch is loaded: this script
belongs in the queue's slot (run_queue.py starts it after a training); it refuses to run beside another process that
has PyTorch loaded, unless the queue tells it that the other process is a known reading of networks and no training.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "transfer_copy"))
import rescore as tr  # noqa: E402  the transfer experiment's rescore.py, unchanged
import tlib  # noqa: E402  its readers and scores (development parts only)

OUT = HERE.parent / "out"
RES = OUT / "rescore"
MARKS = OUT / "marks"
tr.OUT = RES  # the one thing set: where one_mask / one_deep write their histograms
BORDER = 32  # px: the frame in which ROSE-1's graders mark less (the colleague's border reading)
COMPARE_TAGS = [("r2_units_all_svc", "rose1_svc"), ("r2_sprouts_all_svc", "rose1_svc"), ("r2_units_all_svc", "giarratano"), ("r2_sprouts_all_svc", "giarratano"),
                ("r2_units_all_inner", "octa500_3m"), ("r2_sprouts_all_inner", "octa500_3m"), ("r2_units_loss_inner_large2", "octa500_3m"),
                ("r2_sprouts_loss_inner_large2", "octa500_3m"), ("r2_units_loss_dvc", "rose1_dvc"), ("r2_sprouts_loss_dvc", "rose1_dvc")]
COMPARE_TAGS += [(bar, test) for bar in ("kreitner", "nullcurves") for test in ("rose1_svc", "giarratano", "octa500_3m", "rose1_dvc")]


def count(a: np.ndarray) -> int:
    return int(np.count_nonzero(a))


def share(num: int, den: int) -> float | None:
    return float(num / den) if den else None


def fraction_logit(zs: list[np.ndarray], dev: list, target: float) -> float:
    """The logit at which the mean marked fraction over the pictures is `target` (bisection)."""
    lo, hi = -30.0, 30.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        f = float(np.mean([count((z >= mid) & s.valid) / count(s.valid) for z, s in zip(zs, dev)]))
        if f > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def marks_of(pred: np.ndarray, s, test: str) -> dict:
    v = s.valid
    p, l = pred & v, s.target & v
    n, n_p, n_l = count(v), count(p), count(l)
    hit = count(p & l)
    out = {"marked": n_p / n, "label": n_l / n, "missed": None if not n_l else 1.0 - hit / n_l, "outside": None if not n_p else 1.0 - hit / n_p,
           "far_outside": share(count(p & ~tlib.within(l, 2.0)), n_p), "far_missed": share(count(l & ~tlib.within(p, 2.0)), n_l),
           "dice": tlib.dice(p, l)}
    if test == "rose1_svc":
        thick = s.thick & v
        lines = s.centre & v & ~tlib.within(thick, 1.0)  # the hand-drawn lines that are not the centre line of a thick vessel
        at_lines = tlib.within(lines, 1.0) & ~thick
        out["thick_missed"] = None if not thick.any() else 1.0 - count(p & thick) / count(thick)
        out["lines_off_thick_missed"] = None if not lines.any() else 1.0 - count(lines & tlib.within(p, 1.0)) / count(lines)
        out["marks_on_thick"] = share(count(p & thick), n_p)
        out["marks_at_lines_off_thick"] = share(count(p & at_lines), n_p)
        out["marks_elsewhere"] = share(count(p & ~thick & ~at_lines), n_p)
        ring = np.ones(v.shape, bool)
        ring[BORDER:-BORDER, BORDER:-BORDER] = False
        for name, reg in (("border", ring & v), ("inside", ~ring & v)):
            pr, lr = p & reg, l & reg
            out[f"{name}_marked"] = count(pr) / count(reg)
            out[f"{name}_label"] = count(lr) / count(reg)
            out[f"{name}_outside"] = None if not pr.any() else 1.0 - count(pr & l) / count(pr)
            out[f"{name}_missed"] = None if not lr.any() else 1.0 - count(lr & p) / count(lr)
    if test == "rose1_dvc":
        sc = tlib.scores(pred, s, deep=True)
        for k in ("cl_f1", "cl_precision", "cl_recall", "cl_recall_t1", "zone_cl_precision", "zone_cl_f1", "zone_pred_fraction", "zone_fraction"):
            out[k] = sc[k]
        from skimage.morphology import convex_hull_image

        sl = s.centre & v
        zone = tlib.within(convex_hull_image(sl), 3.0) if sl.any() else np.zeros(sl.shape, bool)
        out["marks_in_zone"] = share(count(p & zone), n_p)
    return out


def mean_of(rows: list[dict]) -> dict:
    return {k: (float(np.mean([r[k] for r in rows if r[k] is not None])) if any(r[k] is not None for r in rows) else None) for k in rows[0]}


def marks_reading(rec: dict, weights: Path, dev: list) -> dict:
    test = rec["test_set"]
    model = tlib.net(weights)
    zs = [tr.logits(model, s) for s in dev]
    label_fraction = float(np.mean([count(s.target & s.valid) / count(s.valid) for s in dev]))
    points = {"own": tr.to_logit(rec["threshold"]), "graders": fraction_logit(zs, dev, label_fraction)}
    doc = {"record": rec["name"], "tag": rec["sim_tag"], "test": test, "seed": rec["seed"], "label_fraction_real": label_fraction,
           "n_pictures": len(dev), "n_validation_part": sum(s.part == "val" for s in dev), "border_px": BORDER if test == "rose1_svc" else None, "at": {}}
    for name, z0 in points.items():
        if name == "own":  # exactly the harness's marks: the probability at or above the record's threshold
            rows = [marks_of(tr.sigmoid32(z) >= rec["threshold"], s, test) for z, s in zip(zs, dev)]
        else:
            rows = [marks_of(z >= z0, s, test) for z, s in zip(zs, dev)]
        doc["at"][name] = {"threshold": rec["threshold"] if name == "own" else tr.to_prob(z0), "logit": z0, "mean": mean_of(rows),
                           "validation_part": mean_of([r for r, s in zip(rows, dev) if s.part == "val"]),
                           "per_picture": [{"sid": s.sid, "part": s.part, **{k: r[k] for k in ("marked", "label", "missed", "outside", "dice")}} for r, s in zip(rows, dev)]}
    doc["written"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    return doc


def my_records() -> list[Path]:
    jobs = json.loads((HERE / "jobs.json").read_text())
    return [tlib.RUNS_DEV / f"dev__sim__{j['tag']}__{j['test']}__unet__s{j['seed']}.json" for j in jobs]


def compare_records() -> list[Path]:
    return [tlib.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s0.json" for tag, test in COMPARE_TAGS]


def units() -> list[tuple[str, Path]]:
    """What is missing, in the order it is done: the two readings of each network of this stage, then the comparison networks' marks."""
    out = []
    for p in my_records():
        if not p.exists():
            continue
        if not (RES / p.name).exists():
            out.append(("rescore", p))
        if not (MARKS / p.name).exists():
            out.append(("marks", p))
    for p in compare_records():
        if p.exists() and not (MARKS / p.name).exists():
            out.append(("marks", p))
    return out


def other_torch() -> list[str]:
    found = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) in (os.getpid(), os.getppid()):
            continue
        try:
            if "libtorch" in (p / "maps").read_text():
                found.append(p.name)
        except OSError:
            continue
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--missing", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--max", type=int, default=3, help="networks per call (0: all); the queue calls this before every training")
    args = ap.parse_args()
    todo = units()
    if args.list:
        mine = [p for p in my_records() if p.exists()]
        print(f"{len(mine)} records of this stage; rescore readings {sum((RES / p.name).exists() for p in mine)}, marks {sum((MARKS / p.name).exists() for p in mine)}; "
              f"comparison marks {sum((MARKS / p.name).exists() for p in compare_records())} of {len(compare_records())}")
        for kind, p in todo:
            print(f"  missing {kind}: {p.stem}")
        return 0
    if not args.missing:
        ap.error("--missing or --list")
    if other_torch() and os.environ.get("G1_BESIDE_READINGS") != "1":  # the queue sets this only beside known READINGS of another session
        print(f"another process has PyTorch loaded ({other_torch()}): not started; this script runs in the queue's slot")
        return 3
    RES.mkdir(parents=True, exist_ok=True)
    MARKS.mkdir(parents=True, exist_ok=True)
    mine, others = [], []
    own = set(my_records())
    for _, p in todo:  # a network is one unit of work, whichever of its readings are missing
        group = mine if p in own else others
        if p not in group:
            group.append(p)
    # per call: the networks of this stage first (at most --max), and ONE comparison network, so that a slot between two
    # trainings stays short; with --max 0 everything that is missing
    networks = mine + others if not args.max else mine[:args.max] + others[:1]
    devs: dict[str, list] = {}
    for p in networks:
        rec = json.loads(p.read_text())
        test = rec["test_set"]
        weights = tlib.WEIGHTS / f"{rec['sim_tag']}__{test}__unet__s{rec['seed']}.pt"
        if not weights.exists():
            print(f"{rec['name']}: no weights file {weights.name}; left out", flush=True)
            continue
        if test not in devs:
            devs[test] = tlib.real_dev(test)
        dev = devs[test]
        for kind in [k for k, q in todo if q == p]:
            t0 = time.perf_counter()
            if kind == "rescore":
                doc = (tr.one_deep if test == "rose1_dvc" else tr.one_mask)(rec, Path(rec["sim_folder"]), weights, dev)
                target = RES / p.name
            else:
                doc = marks_reading(rec, weights, dev)
                target = MARKS / p.name
            doc["time_s"] = time.perf_counter() - t0
            doc.setdefault("written", time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()))
            tmp = target.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc, indent=1))
            tmp.replace(target)
            if kind == "rescore":
                rp = doc["reproduce"]
                key = "cl_f1" if test == "rose1_dvc" else "dice"
                print(f"rescore {rec['name']}: threshold chosen again {doc['threshold']['mine']} (record {doc['threshold']['record']}); record made again to {rp[key]:.1e} "
                      f"({rp[key + '_mean_mine']:.4f} / {rp[key + '_mean_record']:.4f}); at the graders' fraction {doc['readings']['graders'][key]:.4f} ({doc['time_s']:.0f} s)", flush=True)
            else:
                o, g = doc["at"]["own"]["mean"], doc["at"]["graders"]["mean"]
                print(f"marks   {rec['name']}: own threshold: marked {o['marked']:.4f} (graders {o['label']:.4f}), missed {o['missed']:.3f}, outside {o['outside']:.3f}; "
                      f"at the graders' fraction: missed {g['missed']:.3f}, outside {g['outside']:.3f} ({doc['time_s']:.0f} s)", flush=True)
    left = units()
    print(f"{len(left)} readings still missing", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
