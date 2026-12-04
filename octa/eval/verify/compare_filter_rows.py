"""Item 1: my own joint search (verify/out/own_filter_search.json) against the eight filter records of runs/."""
import json
import sys
from pathlib import Path

import numpy as np

EVAL = Path(__file__).resolve().parent.parent
mine = json.loads((EVAL / "verify" / "out" / "own_filter_search.json").read_text())
TRAIN = {"giarratano": {str(i) for i in range(1, 22)}, "rose1_svc": {f"train_{i:02d}" for i in range(1, 26)}, "rose1_dvc": {f"train_{i:02d}" for i in range(1, 26)},
         "octa500_3m": {str(i) for i in range(10301, 10441)}}
TEST = {"giarratano": [str(i) for i in range(31, 56)], "rose1_svc": [f"test_{i:02d}" for i in range(1, 10)], "rose1_dvc": [f"test_{i:02d}" for i in range(1, 10)],
        "octa500_3m": [str(i) for i in range(10451, 10501)]}
out = {}
ok_all = True
for key, m in mine.items():
    test, method = key.split("/")
    rec = json.loads((EVAL / "runs" / f"filter__{test}__{method}.json").read_text())
    p = rec["primary"]
    w = m["winner"]
    same_params = ({k: (list(v) if isinstance(v, (list, tuple)) else v) for k, v in w["params"].items()} == rec["params"] and abs(w["cut"] - rec["cut"]) < 1e-12
                   and w["min_size"] == rec["min_size"])
    theirs = {r["sid"]: r for r in rec["per_image"]}
    d = [abs(r[p] - theirs[r["sid"]][p]) for r in m["test_per_image"]]
    row = {
        "same_parameters_cut_and_smallest_component": same_params,
        "training_score": {"mine": w["score"], "record": rec["train_score"], "difference": w["score"] - rec["train_score"]},
        "winner_by_plain_computation": m["winner_score_by_plain_computation"],
        "search_ids_equal_the_record's": m["search_ids"] == rec["search_ids"],
        "search_ids_all_in_the_training_part": set(rec["search_ids"]) <= TRAIN[test] and not (set(rec["search_ids"]) & set(TEST[test])),
        "n_search_images": len(m["search_ids"]), "n_training_images": m["n_train"],
        "test_ids_are_the_test_part": [r["sid"] for r in rec["per_image"]] == TEST[test],
        "test_primary": {"mine": m["test_mean"][p], "record": rec["summary"][p]["mean"], "largest_difference_per_image": max(d), "images_differing_by_more_than_1e-4": int(sum(x > 1e-4 for x in d))},
        "other_test_scores_mine_vs_record": {k: [round(m["test_mean"][k], 4), round(rec["summary"][k]["mean"], 4)] for k in ("dice", "cldice", "cl_f1", "cl_f1_t1", "pred_fraction", "label_fraction")},
        "runner_up": {"score": m["runners_up"][1]["score"], "params": m["runners_up"][1]["params"], "cut": m["runners_up"][1]["cut"], "min_size": m["runners_up"][1]["min_size"]},
        "margin_of_the_winner_on_training_images": m["runners_up"][0]["score"] - m["runners_up"][1]["score"],
        "wide_grid_80_160": {"winner": m["winner_wide"], "test_primary": m.get("test_mean_wide", m["test_mean"])[p], "same_as_harness_grid": "test_mean_wide" not in m},
    }
    out[key] = row
    ok = same_params and abs(row["training_score"]["difference"]) < 5e-5 and abs(row["test_primary"]["mine"] - row["test_primary"]["record"]) < 5e-5 and row["search_ids_equal_the_record's"] \
        and row["search_ids_all_in_the_training_part"] and row["test_ids_are_the_test_part"]
    ok_all &= ok
    print(f"{key:32s} {'SAME' if same_params else 'OTHER'} parameters; training {w['score']:.6f} / record {rec['train_score']:.6f}; test {p} {m['test_mean'][p]:.6f} / record {rec['summary'][p]['mean']:.6f} "
          f"(largest per image {max(d):.1e}); search ids: {len(m['search_ids'])} of {m['n_train']} training images, equal to the record's: {row[chr(115) + 'earch_ids_equal_the_record' + chr(39) + 's']}; "
          f"margin to the runner-up {row['margin_of_the_winner_on_training_images']:.4f}")
    ww = m["winner_wide"]
    if "test_mean_wide" in m:
        print(f"{'':32s} with 80 and 160 px allowed: {ww['params']} cut {ww['cut']} min {ww['min_size']}: training {ww['score']:.4f}, test {m['test_mean_wide'][p]:.4f}")
# best filter per set by training score, mine and the records'
for test in ("giarratano", "rose1_svc", "octa500_3m", "rose1_dvc"):
    ks = [k for k in mine if k.startswith(test + "/")]
    if len(ks) == 2:
        b = max(ks, key=lambda k: mine[k]["winner"]["score"])
        p = "cl_f1" if test == "rose1_dvc" else "dice"
        bw = max(ks, key=lambda k: mine[k]["winner_wide"]["score"])
        print(f"best filter of {test} by training score: {b.split('/')[1]}, test {p} {mine[b]['test_mean'][p]:.4f}; with the wide grid: {bw.split('/')[1]}, "
              f"training {mine[bw]['winner_wide']['score']:.4f}, test {mine[bw].get('test_mean_wide', mine[bw]['test_mean'])[p]:.4f}")
        out[f"best/{test}"] = {"method": b.split("/")[1], "test": mine[b]["test_mean"][p], "wide_method": bw.split("/")[1], "wide_test": mine[bw].get("test_mean_wide", mine[bw]["test_mean"])[p]}
(EVAL / "verify" / "out" / "filter_rows_mine_vs_records.json").write_text(json.dumps(out, indent=1))
print("all rows of the file reproduce the records:", ok_all, f"({len(mine)} of 8 rows searched so far)")
sys.exit(0 if ok_all else 1)
