"""Check 3 (fairness): are the sets made from the same eyes and the same acquisitions, so that a
difference between two sets is a difference of capillary design or of instrument?

    /opt/vev/bin/python -I -B 05_fairness.py

From the colleague's records (one JSON per network, instrument and acquisition) and from the stored
files, which do not depend on the records:

  records    acquisition seed = 10 x seed + acquisition in every record; what the sampler drew (the
             strengths, and for the thin-volume instrument the changed preset) identical for every
             network of one instrument; mirrored exactly for the even seeds
  pictures   two networks rendered with the same acquisition seed share the instrument's noise where
             neither has a vessel: the grey values inside the avascular zone (a disc of 12 px at the
             middle of the picture) of two sets are correlated for the same sample and not for
             another acquisition of the same eye
  labels     labels/large of two networks of one instrument, same sample: share of identical files,
             Dice, and the length that differs; labels/large and the deep label of the two instruments
             on the same network: identical where no B-scan was displaced, by parity of the seed
             (a mirror applied in one instrument only would leave the even seeds different)

Writes out/fairness.json.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

import checklib as cl  # noqa: E402

SVC_NETWORKS = {"physics": ("mesh", "units", "growth", "trees", "meshnotwigs"), "export": ("mesh", "units", "growth", "trees")}


def dice(a: np.ndarray, b: np.ndarray) -> float:
    total = a.sum() + b.sum()
    return float(2.0 * (a & b).sum() / total) if total else 1.0


def records_check() -> dict:
    out: dict = {"problems": []}
    samples = [f"e{s}_a{a}" for s in cl.SEEDS for a in range(cl.ACQUISITIONS)]
    counts = {}
    for instrument, networks in SVC_NETWORKS.items():
        drawn_by_sample: dict[str, dict[str, str]] = {}
        for network in networks:
            n = 0
            for sample in samples:
                path = cl.RECORDS / f"render_{instrument}_{network}_{sample}.json"
                if not path.exists():
                    out["problems"].append(f"no record {path.name}")
                    continue
                r = json.loads(path.read_text())
                n += 1
                seed, a = cl.seed_of(sample), cl.acquisition_of(sample)
                if r["acquisition_seed"] != 10 * seed + a or r["seed"] != seed or r["acquisition"] != a:
                    out["problems"].append(f"{path.name}: acquisition seed {r['acquisition_seed']}")
                if r["mirrored"] != (seed % 2 == 0):
                    out["problems"].append(f"{path.name}: mirrored {r['mirrored']}")
                drawn = json.dumps({"strengths": r["strengths"], "preset": r.get("preset")}, sort_keys=True)
                drawn_by_sample.setdefault(sample, {})[network] = drawn
            counts[f"{instrument}/{network}"] = n
        differing = [s for s, by in drawn_by_sample.items() if len(set(by.values())) > 1]
        out[f"{instrument}: samples whose sampler draw differs between networks"] = len(differing)
        if differing:
            out["problems"].append(f"{instrument}: the sampler's draw differs between networks for {differing[:5]}")
    out["records"] = counts
    return out


def zone_noise() -> dict:
    """Correlation of the grey values in the middle of the avascular zone between two networks, same instrument."""
    out = {}
    yy, xx = np.indices((cl.PIXELS, cl.PIXELS))
    disc = np.hypot(yy - 151.5, xx - 151.5) <= 12
    for instrument, networks in SVC_NETWORKS.items():
        for slab in ("svc", "dvc"):
            for a, b in combinations(networks, 2):
                same, other, used = [], [], 0
                for seed in cl.SEEDS:
                    pa = {k: cl.image(f"{a}_{instrument}_{slab}", f"e{seed}_a{k}")[disc] for k in range(cl.ACQUISITIONS)}
                    pb = {k: cl.image(f"{b}_{instrument}_{slab}", f"e{seed}_a{k}")[disc] for k in range(cl.ACQUISITIONS)}
                    for k in range(cl.ACQUISITIONS):
                        if pa[k].std() < 1e-9 or pb[k].std() < 1e-9:
                            continue  # a zone without any noise (a clean scan of the thin-volume instrument)
                        used += 1
                        same.append(float(np.corrcoef(pa[k], pb[k])[0, 1]))
                        j = (k + 1) % cl.ACQUISITIONS
                        if pb[j].std() > 1e-9:
                            other.append(float(np.corrcoef(pa[k], pb[j])[0, 1]))
                out[f"{instrument} {slab}: {a} with {b}"] = dict(
                    pictures_with_noise_in_the_zone=used, same_sample_median=float(np.median(same)) if same else None,
                    same_sample_min=float(np.min(same)) if same else None, other_acquisition_median=float(np.median(other)) if other else None)
    return out


def large_between_networks() -> dict:
    out = {}
    for instrument, networks in SVC_NETWORKS.items():
        for a, b in combinations(networks, 2):
            identical, dices, only_a, only_b = 0, [], [], []
            for sample in cl.ids(f"{a}_{instrument}_svc"):
                la, lb = cl.label(f"{a}_{instrument}_svc", "large", sample), cl.label(f"{b}_{instrument}_svc", "large", sample)
                identical += int(np.array_equal(la, lb))
                dices.append(dice(la, lb))
                only_a.append(float((la & ~lb).mean()))
                only_b.append(float((lb & ~la).mean()))
            out[f"{instrument}: {a} with {b}"] = dict(identical=identical, dice_median=float(np.median(dices)), dice_min=float(np.min(dices)),
                                                      fraction_only_in_first=float(np.mean(only_a)), fraction_only_in_second=float(np.mean(only_b)))
    return out


def between_instruments() -> dict:
    out = {}
    for network in ("mesh", "units", "growth", "trees"):
        for kind, slab in (("large", "svc"), ("thin", "dvc")):
            rows = []
            for sample in cl.ids(f"{network}_physics_{slab}"):
                lp, le = cl.label(f"{network}_physics_{slab}", kind, sample), cl.label(f"{network}_export_{slab}", kind, sample)
                differing_rows = np.flatnonzero((lp != le).any(axis=1))
                record = cl.record(f"{network}_export_{slab}", sample)
                rows.append(dict(sample=sample, even=cl.seed_of(sample) % 2 == 0, identical=bool(np.array_equal(lp, le)), dice=dice(lp, le),
                                 differing_rows=int(differing_rows.size), first_volume_breaks=int(record["events"][0]["breaks"]),
                                 label_bands=int(record["info"]["bands"])))
            for parity in ("odd", "even"):
                part = [r for r in rows if r["even"] == (parity == "even")]
                undisplaced = [r for r in part if r["label_bands"] == 1]
                displaced = [r for r in part if r["label_bands"] > 1]
                out[f"{network} {slab} {kind}, {parity} seeds"] = dict(
                    samples=len(part), without_displaced_scans=len(undisplaced), identical_among_them=sum(r["identical"] for r in undisplaced),
                    with_displaced_scans=len(displaced), identical_among_those=sum(r["identical"] for r in displaced),
                    dice_min_without=float(min((r["dice"] for r in undisplaced), default=1.0)), dice_median_with=float(np.median([r["dice"] for r in displaced])) if displaced else None)
    return out


def main() -> None:
    result = dict(records=records_check())
    print("records:", json.dumps(result["records"], indent=1))
    result["large_between_networks"] = large_between_networks()
    print("\nlabels/large between networks of one instrument (128 samples):")
    for k, v in result["large_between_networks"].items():
        print(f"  {k:32s} identical {v['identical']:3d}  Dice median {v['dice_median']:.4f} min {v['dice_min']:.4f}  "
              f"pixels only in the first {v['fraction_only_in_first']:.5f}, only in the second {v['fraction_only_in_second']:.5f}")
    result["between_instruments"] = between_instruments()
    print("\nthe pilot's two labels between the instruments, same network and sample:")
    for k, v in result["between_instruments"].items():
        print(f"  {k:34s} {v}")
    result["zone_noise"] = zone_noise()
    print("\ngrey values in the middle of the zone, correlation between two networks of one instrument:")
    for k, v in result["zone_noise"].items():
        print(f"  {k:44s} {v}")
    cl.write_json(cl.OUT / "fairness.json", result)


if __name__ == "__main__":
    main()
