"""The traits of the eyes measured here against those of many eyes of the model.

plexus.anatomy(rng, params) draws the landmarks and traits of an eye without growing it,
so the traits of thousands of seeds cost seconds. Writes cache/population_traits.json
"""

from __future__ import annotations

import json

import numpy as np

import common as c
from vivarium_eye_vessels.retina import plexus

MANY = range(1, 4001)
MEASURED = range(2001, 2013)
TRAITS = ("caliber", "vein_to_artery", "faz_radius", "faz_oval", "h_macula", "couple_reach", "cup_rel")


def main() -> None:
    p = plexus.parameters(None)

    def eye(seed: int) -> dict:
        anat = plexus.anatomy(np.random.default_rng(seed), p)
        out = dict(anat["eye"])
        theta = np.radians(np.arange(0.0, 360.0, 1.0))
        outline = plexus._faz_outline(np.column_stack([np.cos(theta), np.sin(theta)]), anat["faz"])
        out["faz_planned_area_mm2"] = float(0.5 * np.mean(outline**2) * 2 * np.pi)
        out["disc_fovea_distance_mm"] = float(np.hypot(*anat["disc"]))
        out["disc_radius_mm"] = float(anat["disc_radius"])
        return out

    many = [eye(seed) for seed in MANY]
    measured = {seed: eye(seed) for seed in MEASURED}
    names = TRAITS + ("faz_planned_area_mm2", "disc_fovea_distance_mm", "disc_radius_mm")
    record: dict = {"seeds_of_the_population": [MANY.start, MANY.stop - 1], "population": {}, "measured": {}}
    for name in names:
        values = np.array([e[name] for e in many])
        record["population"][name] = {
            "mean": float(values.mean()),
            "sd": float(values.std(ddof=1)),
            "min": float(values.min()),
            "p05": float(np.percentile(values, 5)),
            "median": float(np.median(values)),
            "p95": float(np.percentile(values, 95)),
            "max": float(values.max()),
        }
        record["measured"][name] = {str(seed): float(e[name]) for seed, e in measured.items()}
    caliber = np.array([e["caliber"] for e in many])
    six = float(np.mean([measured[s]["caliber"] for s in range(2001, 2007)]))
    twelve = float(np.mean([measured[s]["caliber"] for s in MEASURED]))
    windows6 = np.convolve(caliber, np.ones(6) / 6, mode="valid")
    windows12 = np.convolve(caliber, np.ones(12) / 12, mode="valid")
    record["caliber_draw"] = {
        "mean_of_seeds_2001_to_2006": six,
        "mean_of_seeds_2001_to_2012": twelve,
        "share_of_runs_of_6_seeds_with_a_mean_at_least_as_high": float((windows6 >= six).mean()),
        "share_of_runs_of_12_seeds_with_a_mean_at_least_as_high": float((windows12 >= twelve).mean()),
        "upper_limit_of_the_trait": float(np.exp(2 * p["eye_caliber_sd"])),
        "share_of_eyes_at_the_upper_limit": float((caliber >= np.exp(2 * p["eye_caliber_sd"]) - 1e-12).mean()),
    }
    faz = np.array([e["faz_radius"] for e in many])
    six_faz = np.array([measured[s]["faz_radius"] for s in range(2001, 2007)])
    record["faz_draw"] = {
        "mean_of_seeds_2001_to_2006": float(six_faz.mean()),
        "share_of_population_below_the_largest_of_the_six": float((faz < six_faz.max()).mean()),
    }
    with open(c.CACHE / "population_traits.json", "w") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: record[k] for k in ("caliber_draw", "faz_draw")}, indent=1))
    for name in names:
        s = record["population"][name]
        print(f"{name:26s} mean {s['mean']:.4f} sd {s['sd']:.4f} range {s['min']:.4f} to {s['max']:.4f}")


if __name__ == "__main__":
    main()
