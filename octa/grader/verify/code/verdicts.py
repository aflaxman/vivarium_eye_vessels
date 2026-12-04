"""Task 4, second half: the verdicts held against spread, threshold, validation part and filter. Reads my own rescore files
(out/rescore__*.json) and, for the filter, the harness's development records. Numbers only."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib as v

def load(tag, test, seed):
    p = v.OUT / f"rescore__{tag}__{test}__s{seed}.json"
    return json.loads(p.read_text()) if p.exists() else None

def nets(tag, test):
    return [r for r in (load(tag, test, s) for s in (0, 1)) if r is not None]

def readings(r):
    val = np.array([p["part"] == "val" for p in r["per_picture"]])
    own = np.array([p["mine"] for p in r["per_picture"]])
    return dict(own=(r["mine_at_record_threshold"]["dev"], r["mine_at_record_threshold"]["val_part"]),
                fraction=(r["at_graders_fraction"]["dev"], r["at_graders_fraction"]["val_part"]),
                picture_fraction=(r["at_each_pictures_own_fraction"]["dev"], r["at_each_pictures_own_fraction"]["val_part"]),
                best_grid=(r["best_on_grid"][1], None),
                train_fitted=(r["at_threshold_best_on_training_part"]["dev"], r["at_threshold_best_on_training_part"]["val_part"]),
                thr=r["record_threshold"], thr_train=r["threshold_best_on_training_part"], marked=r["marked_at_record_threshold"], graders=r["graders_fraction"])

PAIRS = [("rose1_svc", "g1_units_svc", "r2_units_all_svc"), ("rose1_svc", "g1_sprouts_svc", "r2_sprouts_all_svc"),
         ("giarratano", "g1_units_svc", "r2_units_all_svc"), ("giarratano", "g1_sprouts_svc", "r2_sprouts_all_svc"),
         ("rose1_dvc", "g1_units_dvc", "g1old_units_dvc"), ("rose1_dvc", "g1_sprouts_dvc", "g1old_sprouts_dvc"),
         ("octa500_3m", "g1_units_inner", "r2_units_all_inner"), ("octa500_3m", "g1lumen_units_inner", "r2_units_all_inner"),
         ("octa500_3m", "g1lumen_units_inner", "g1_units_inner"), ("octa500_3m", "g1lumen_units_inner", "r2_units_loss_inner_large2"),
         ("octa500_3m", "g1_sprouts_inner", "r2_sprouts_all_inner"), ("octa500_3m", "g1lumen_sprouts_inner", "r2_sprouts_all_inner"),
         ("octa500_3m", "g1lumen_sprouts_inner", "g1_sprouts_inner"),
         ("rose1_svc", "g1_units_svc", "g1_sprouts_svc"), ("giarratano", "g1_units_svc", "g1_sprouts_svc"), ("rose1_dvc", "g1_units_dvc", "g1_sprouts_dvc"),
         ("octa500_3m", "g1_units_inner", "g1_sprouts_inner")]
out = {"pairs": [], "networks": {}}
for test, a, b in PAIRS:
    A, B = nets(a, test), nets(b, test)
    if not A or not B:
        continue
    row = dict(test=test, new=a, old=b, seeds_new=[r["seed"] for r in A], seeds_old=[r["seed"] for r in B])
    ra, rb = [readings(r) for r in A], [readings(r) for r in B]
    for key in ("own", "fraction", "picture_fraction", "train_fitted"):
        for part, i in (("dev", 0), ("val", 1)):
            xa, xb = [x[key][i] for x in ra], [x[key][i] for x in rb]
            row[f"{key}_{part}"] = dict(new=[round(x, 4) for x in xa], old=[round(x, 4) for x in xb], difference_of_means=round(100 * (np.mean(xa) - np.mean(xb)), 2),
                                        smallest_and_largest_pairing=[round(100 * min(p - q for p in xa for q in xb), 2), round(100 * max(p - q for p in xa for q in xb), 2)],
                                        spread_between_seeds=[round(100 * (max(xa) - min(xa)), 2) if len(xa) > 1 else None, round(100 * (max(xb) - min(xb)), 2) if len(xb) > 1 else None])
    row["best_threshold_on_the_grid_dev"] = dict(new=[round(x["best_grid"][0], 4) for x in ra], old=[round(x["best_grid"][0], 4) for x in rb],
                                                 difference_of_means=round(100 * (np.mean([x["best_grid"][0] for x in ra]) - np.mean([x["best_grid"][0] for x in rb])), 2))
    row["new_at_its_own_threshold_minus_old_at_its_best_threshold"] = round(100 * (np.mean([x["own"][0] for x in ra]) - np.mean([x["best_grid"][0] for x in rb])), 2)
    row["thresholds"] = dict(new=[x["thr"] for x in ra], old=[x["thr"] for x in rb], new_fitted_on_training_part=[x["thr_train"] for x in ra], old_fitted_on_training_part=[x["thr_train"] for x in rb])
    row["marked_fraction_of_a_real_picture"] = dict(new=[round(x["marked"], 4) for x in ra], old=[round(x["marked"], 4) for x in rb], graders=round(ra[0]["graders"], 4))
    # picture by picture, seed 0 against seed 0, at the graders' fraction and at the own thresholds
    da = np.array(A[0]["per_picture_at_graders_fraction"]) - np.array(B[0]["per_picture_at_graders_fraction"])
    do = np.array([p["mine"] for p in A[0]["per_picture"]]) - np.array([p["mine"] for p in B[0]["per_picture"]])
    val = np.array([p["part"] == "val" for p in A[0]["per_picture"]])
    for name, d in (("at_graders_fraction", da), ("at_own_thresholds", do)):
        row[f"picture_by_picture_seed0_{name}"] = dict(mean=round(100 * float(d.mean()), 2), standard_error=round(100 * float(d.std(ddof=1) / np.sqrt(len(d))), 2),
                                                       pictures_where_new_is_higher=f"{int((d > 0).sum())} of {len(d)}", validation_part_mean=round(100 * float(d[val].mean()), 2),
                                                       validation_pictures_where_new_is_higher=f"{int((d[val] > 0).sum())} of {int(val.sum())}")
    out["pairs"].append(row)
for p in sorted(v.OUT.glob("rescore__*.json")):
    r = json.loads(p.read_text())
    out["networks"][f"{r['tag']}__{r['test']}__s{r['seed']}"] = dict(record=round(r["record_mean"], 4), mine=round(r["mine_at_record_threshold"]["dev"], 4), largest_difference=r["largest_difference_per_picture"],
                                                                    **{k: (x if not isinstance(x, tuple) else [None if y is None else round(y, 4) for y in x]) for k, x in readings(r).items()})
# the filter: its parameters were searched on the real training part; its validation number against the networks'
flt = {}
for test in ("giarratano", "rose1_svc", "rose1_dvc", "octa500_3m"):
    best = None
    for f in ("vesselness", "adaptive_threshold"):
        r = json.loads((v.RUNS_DEV / f"dev__filter__{test}__{f}.json").read_text())
        key = r["primary"]
        vals = set(r["dev_parts"]["val"])
        a = np.array([x[key] for x in r["per_image"]])
        isval = np.array([x["sid"] in vals for x in r["per_image"]])
        row = dict(filter=f, searched_on=f"{r.get('n_search_images')} real pictures with their labels ({r.get('search')})", dev=round(float(a.mean()), 4), training_part=round(float(a[~isval].mean()), 4),
                   validation_part=round(float(a[isval].mean()), 4) if isval.any() else None, n_val=int(isval.sum()))
        flt.setdefault(test, []).append(row)
out["filters"] = flt
(v.OUT / "verdicts.json").write_text(json.dumps(out, indent=1))
for row in out["pairs"]:
    print(f"\n{row['test']}: {row['new']} {row['seeds_new']} minus {row['old']} {row['seeds_old']}")
    for key in ("own_dev", "own_val", "fraction_dev", "fraction_val", "picture_fraction_dev", "train_fitted_val"):
        x = row[key]
        print(f"  {key:22s} new {x['new']} old {x['old']} diff {x['difference_of_means']:+.2f} pairings {x['smallest_and_largest_pairing']} seed spread {x['spread_between_seeds']}")
    print("  best grid dev", row["best_threshold_on_the_grid_dev"], "| new@own - old@best", row["new_at_its_own_threshold_minus_old_at_its_best_threshold"])
    print("  thresholds", row["thresholds"], "| marked", row["marked_fraction_of_a_real_picture"])
    print("  by picture at fraction", row["picture_by_picture_seed0_at_graders_fraction"], "\n  by picture at own", row["picture_by_picture_seed0_at_own_thresholds"])
print("\nfilters", json.dumps(flt))
