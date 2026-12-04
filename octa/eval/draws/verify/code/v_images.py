"""A look of the checker's own: the difference between the draws IMAGE BY IMAGE of the validation part, cell by cell and
seed by seed, before and after labels. No PyTorch. A description; no word."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

VERIFY = Path(__file__).resolve().parent.parent
RUNS = VERIFY.parent / "build" / "runs"
TEST = "octa500_3m"
VAL = [str(i) for i in range(10441, 10451)]


def rows(name: str) -> np.ndarray:
    r = json.loads((RUNS / f"{name}.json").read_text())
    assert [x["sid"] for x in r["per_image"]] == VAL
    return np.array([x["dice"] for x in r["per_image"]])


def main() -> int:
    out: dict = {"images": VAL}
    zero1 = {i: rows(f"draws__zero__{TEST}__unet__{i}") for i in [f"{s}_s{j}" for s in ("U", "null") for j in range(3)]}
    zp = json.loads((VERIFY / "work" / "zero_probe.json").read_text())
    zero2 = {i: np.array(zp["starts"][i]["reading_2"]["dice_per_image"]) for i in zero1}
    d0_1 = np.mean([zero1[f"null_s{j}"] for j in range(3)], 0) - np.mean([zero1[f"U_s{j}"] for j in range(3)], 0)
    d0_2 = np.mean([zero2[f"null_s{j}"] for j in range(3)], 0) - np.mean([zero2[f"U_s{j}"] for j in range(3)], 0)
    out["no_label_reading_1"] = d0_1.tolist()
    out["no_label_reading_2"] = d0_2.tolist()
    print("image            " + "  ".join(VAL))
    print("no label (r. 1)  " + "  ".join(f"{x:+.4f}"[:7] for x in d0_1) + f"   mean {d0_1.mean():+.4f}")
    print("no label (r. 2)  " + "  ".join(f"{x:+.4f}"[:7] for x in d0_2) + f"   mean {d0_2.mean():+.4f}")
    cells = {}
    seed_sign = np.zeros((10, 3), int)
    all_pairs = []
    for v in ("fast", "slow"):
        for k in (1, 5, 20):
            per_seed = []
            for j in range(3):
                per_seed.append(np.mean([rows(f"draws__{v}__{TEST}__unet__k{k}__d{d}__null_s{j}") - rows(f"draws__{v}__{TEST}__unet__k{k}__d{d}__U_s{j}") for d in range(3)], 0))
            per_seed = np.array(per_seed)  # seed pairs x images
            d = per_seed.mean(0)
            cells[f"{v}|{k}"] = {"D_per_image": d.tolist(), "per_seed_pair": per_seed.tolist(), "corr_with_no_label_reading_2": float(np.corrcoef(d, d0_2)[0, 1]),
                                 "corr_with_no_label_reading_1": float(np.corrcoef(d, d0_1)[0, 1])}
            all_pairs.append(per_seed)
            print(f"{v}|{k:<2}          " + "  ".join(f"{x:+.4f}"[:7] for x in d) + f"   mean {d.mean():+.4f}   correlation with the no-label differences (r. 2) {np.corrcoef(d, d0_2)[0, 1]:+.2f}")
    allp = np.array(all_pairs)  # cells x seed pairs x images
    out["cells"] = cells
    per_cell = allp.mean(1)  # cells x images
    out["cells_with_null_above_per_image"] = (per_cell > 0).sum(0).tolist()
    out["seed_pairs_times_cells_with_null_above_per_image"] = (allp > 0).sum((0, 1)).tolist()
    print("cells (of 6) with null above U:            " + "  ".join(f"{x:>5d}" for x in (per_cell > 0).sum(0)))
    print("seed pairs x cells (of 18) with null above: " + "  ".join(f"{x:>5d}" for x in (allp > 0).sum((0, 1))))
    for j in range(3):
        print(f"   seed pair {j}: cells (of 6) with null above: " + "  ".join(f"{x:>5d}" for x in (allp[:, j, :] > 0).sum(0)))
    # correlation of the image pattern between the cells
    c = np.corrcoef(per_cell)
    off = c[np.triu_indices(6, 1)]
    out["correlation_of_the_image_pattern_between_cells"] = {"mean": float(off.mean()), "min": float(off.min()), "max": float(off.max())}
    print(f"correlation of the pattern over the ten images between two cells: mean {off.mean():+.2f} (from {off.min():+.2f} to {off.max():+.2f})")
    # the same pattern between seed pairs within a cell (is it the draw, or three networks?)
    within = []
    for ci in range(6):
        cc = np.corrcoef(allp[ci])
        within += list(cc[np.triu_indices(3, 1)])
    out["correlation_of_the_image_pattern_between_seed_pairs_within_a_cell"] = {"mean": float(np.mean(within)), "min": float(np.min(within)), "max": float(np.max(within))}
    print(f"correlation of the pattern between two seed pairs of one cell: mean {np.mean(within):+.2f} (from {np.min(within):+.2f} to {np.max(within):+.2f})")
    # a yardstick: the same for two trainings of ONE draw (U_s0 minus U_s1 and so on): is an image pattern there too?
    yard = []
    for v in ("fast", "slow"):
        for k in (1, 5, 20):
            for s in ("U", "null"):
                for a, b in ((0, 1), (0, 2), (1, 2)):
                    yard.append(np.mean([rows(f"draws__{v}__{TEST}__unet__k{k}__d{d}__{s}_s{a}") - rows(f"draws__{v}__{TEST}__unet__k{k}__d{d}__{s}_s{b}") for d in range(3)], 0))
    yard = np.array(yard)
    out["sd_over_images_of_a_difference"] = {"between_the_draws_set_means": float(np.mean([np.std(x, ddof=1) for x in per_cell])), "between_draws_one_seed_pair": float(np.mean([np.std(x, ddof=1) for x in allp.reshape(-1, 10)])),
                                              "two_trainings_of_one_draw": float(np.mean([np.std(x, ddof=1) for x in yard]))}
    print("SD over the ten images of a difference: set means of the two draws %.4f; one seed pair of the two draws %.4f; two trainings of ONE draw %.4f" % (
        out["sd_over_images_of_a_difference"]["between_the_draws_set_means"], out["sd_over_images_of_a_difference"]["between_draws_one_seed_pair"], out["sd_over_images_of_a_difference"]["two_trainings_of_one_draw"]))
    (VERIFY / "work" / "v_images.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
