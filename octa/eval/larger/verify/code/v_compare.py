"""Hold the checker's third computation (third.json) against the build's results.json (the queue's table maker),
value by value.  Written AFTER the third computation had run and after the table maker was read."""
import json, sys
from pathlib import Path

V = Path(__file__).resolve().parent.parent
mine = json.loads((V / "third.json").read_text())
theirs = json.loads((V.parent / "build" / "results.json").read_text())
R, n_num, n_word, worst, bad = mine["rules"], 0, 0, 0.0, []


def num(a, b, what):
    global n_num, worst
    n_num += 1
    d = abs(a - b)
    worst = max(worst, d)
    if d > 1e-12:
        bad.append(f"NUMBER {what}: mine {a!r}, the table maker's {b!r}")


def word(a, b, what):
    global n_word
    n_word += 1
    if a != b:
        bad.append(f"WORD {what}: mine {a!r}, the table maker's {b!r}")


def nums(xs, ys, what):
    if len(xs) != len(ys):
        bad.append(f"LENGTH {what}")
    for i, (a, b) in enumerate(zip(xs, ys)):
        num(a, b, f"{what}[{i}]")


for n in ("unet", "unet_w32"):
    t = theirs["R6"][n]
    num(R["R6"][n]["E"], t["E"], f"R6 E {n}"); nums(R["R6"][n]["per_draw"], t["per_draw"], f"R6 per draw {n}")
    word(R["R6"][n]["trained_out"], t["trained_out"], f"R6 trained out {n}")
    word(f"AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {R['R6'][n]['E']:+.4f}", t["word"], f"R6 sentence {n}")
    t = theirs["R1"][n]; m = R["R1"][n]
    for a, b in (("m", "mean"), ("s", "sd"), ("h", "half_width"), ("lo", "low"), ("hi", "high")):
        num(m["G"][a], t[b], f"R1 {b} {n}")
    nums(m["G"]["x"], t["values"], f"R1 values {n}")
    num(m["G2"], t["G2_against_scratch_with_twice_the_steps"], f"R1 G2 {n}")
    c = t["the_curves_gain_against_the_same_from_scratch_runs_printed_and_no_second_finding"]
    num(m["curves_gain_draws_0_2"]["m"], c["mean"], f"R1 curves' gain {n}"); nums(m["curves_gain_draws_0_2"]["x"], c["per_draw"], f"R1 curves' gain per draw {n}")
    word(m["word"], t["word"], f"R1 word {n}")
    word(mine["marks"][f"R1|{n}"]["marks"], t["marks"], f"R1 marks {n}")
    word(mine["marks"][f"R1|{n}"]["word_wide"], t["word_on_the_wider_grid"], f"R1 word wide {n}")
    word(mine["marks"][f"R1|{n}"]["word_best"], t["word_at_each_runs_best_threshold"], f"R1 word best {n}")
    word(mine["marks"][f"R1|{n}"]["words_without_one_eye"], t["words_without_one_validation_eye"], f"R1 words without one eye {n}")
t = theirs["R2"]; m = R["R2"]
for a, b in (("m", "mean"), ("s", "sd"), ("h", "half_width"), ("lo", "low"), ("hi", "high")):
    num(m["DD"][a], t[b], f"R2 {b}")
nums(m["DD"]["x"], t["values"], "R2 values")
num(m["E_wider_minus_E_small"], t["E_wider_minus_E_small"], "R2 E difference")
word(m["word"], t["word"], "R2 word"); word(mine["marks"]["R2"]["marks"], t["marks"], "R2 marks")
word(mine["marks"]["R2"]["word_wide"], t["word_on_the_wider_grid"], "R2 word wide"); word(mine["marks"]["R2"]["word_best"], t["word_at_each_runs_best_threshold"], "R2 word best")
word(mine["marks"]["R2"]["words_without_one_eye"], t["words_without_one_validation_eye"], "R2 words without one eye")
num(mine["rules_best"]["R2"]["DD"]["m"], t["mean_at_each_runs_best_threshold"], "R2 mean at best thresholds"); num(mine["rules_wide"]["R2"]["DD"]["m"], t["mean_on_the_wider_grid"], "R2 mean wide")
b = t["printed_beside_and_deciding_nothing"]
for mk, tk in (("draws_0_2", "draws 0 to 2 alone"), ("draws_3_5", "draws 3 to 5 alone (the labelled images no experiment has used)")):
    num(m[mk]["m"], b[tk]["mean"], f"R2 {tk} mean"); num(m[mk]["h"], b[tk]["half_width"], f"R2 {tk} half width")
for a, x in b["each start by itself (agreeing counts are not confirmations)"].items():
    num(m["by_start"][a]["m"], x, f"R2 start {a}")
for a, x in b["each initialisation by itself (agreeing counts are not confirmations)"].items():
    num(m["by_initialisation"][a]["m"], x, f"R2 initialisation {a}")
s = b["DD at 0.0003 on draws 0 to 2 (no word)"]
num(m["slow"]["DD"]["m"], s["interval"]["mean"], "R2 slow mean"); num(m["slow"]["DD"]["h"], s["interval"]["half_width"], "R2 slow half width"); word(m["slow"]["sentence"], s["sentence"], "R2 slow sentence")
for key, t in theirs["R3"].items():
    kind, n, v, dr = [x.strip() for x in key.split(",")]
    mk = f"{n}|{v}|{kind}|{'draws 0-2' if dr == 'draws 0 to 2' else 'draws 0-5'}"
    m = R["R3"][mk]
    for a, bb in (("m", "mean"), ("s", "sd"), ("h", "half_width"), ("lo", "low"), ("hi", "high")):
        num(m["x"][a], t[bb], f"R3 {bb} {key}")
    nums(m["by_seed"], t["seed_by_seed"], f"R3 seed by seed {key}"); num(m["beside"], t["resolves"], f"R3 resolves {key}")
    word(m["word"], t["word"], f"R3 word {key}"); word(mine["marks"][f"R3|{mk}"]["marks"], t["marks"], f"R3 marks {key}")
    word(mine["marks"][f"R3|{mk}"]["words_without_one_eye"], t["words_without_one_validation_eye"], f"R3 loo {key}")
    word(mine["marks"][f"R3|{mk}"]["word_best"], t["word_at_each_runs_best_threshold"], f"R3 best {key}")
word(len(theirs["R3"]), len(R["R3"]), "R3 number of cases")
for n in ("unet", "unet_w32"):
    for v in ("fast", "slow"):
        t = theirs["R4"][n][v]; m = R["R4"][f"{n}|{v}"]
        for X in ("U", "N", "C1", "C2"):
            num(m["m_set"][X], t["set_means"][X], f"R4 m({X}) {n} {v}")
        num(m["w_P"], t["w_P"], f"R4 w_P {n} {v}"); num(m["w_C"], t["w_C"], f"R4 w_C {n} {v}"); num(m["D"], t["D"], f"R4 D {n} {v}"); num(m["h_K"], t["h_K"], f"R4 h_K {n} {v}")
        for k2, k3 in (("U-C1", "U minus C1"), ("U-C2", "U minus C2"), ("N-C1", "N minus C1"), ("N-C2", "N minus C2")):
            num(m["across"][k2], t["across"][k3], f"R4 across {k3} {n} {v}")
        num(m["D_seed0"], t["D_with_seed_0_alone"], f"R4 seed 0 {n} {v}"); num(m["D_seed1"], t["D_with_seed_1_alone"], f"R4 seed 1 {n} {v}")
        nums(m["P_minus_C"]["x"], t["P_minus_C_per_draw"], f"R4 P - C {n} {v}")
        word(m["conditions"], list(t["conditions"].values()), f"R4 conditions {n} {v}"); word(m["word"], t["word"], f"R4 word {n} {v}")
        if "resolves" in t:
            num(m["beside"], t["resolves"], f"R4 resolves {n} {v}")
        word(mine["marks"][f"R4|{n}|{v}"]["marks"], t["marks"], f"R4 marks {n} {v}"); word(mine["marks"][f"R4|{n}|{v}"]["words_without_one_eye"], t["words_without_one_validation_eye"], f"R4 loo {n} {v}")
        word(mine["marks"][f"R4|{n}|{v}"]["word_best"], t["word_at_each_runs_best_threshold"], f"R4 best {n} {v}")
        num(mine["rules_best"]["R4"][f"{n}|{v}"]["D"], t["mean_at_each_runs_best_threshold"], f"R4 D at best thresholds {n} {v}")
    word(R["R4"][f"{n}|after five labels"]["word"], theirs["R4"][n]["after_five_labels"]["word"], f"R4 after five labels {n}")
for v in ("fast", "slow"):
    t = theirs["R4"]["wider_minus_small"][v]; m = R["R4"][f"sizes|{v}"]
    for a, bb in (("m", "mean"), ("s", "sd"), ("h", "half_width"), ("lo", "low"), ("hi", "high")):
        num(m["y"][a], t[bb], f"R4 sizes {bb} {v}")
    nums(m["inside"], t["the_four_differences_inside_a_kind_at_the_two_sizes"], f"R4 sizes inside {v}"); num(m["beside"], t["resolves"], f"R4 sizes resolves {v}")
    word(m["word"], t["word"], f"R4 sizes word {v}"); word(mine["marks"][f"R4|sizes|{v}"]["marks"], t["marks"], f"R4 sizes marks {v}")
for n in ("unet", "unet_w32"):
    t = theirs["R5"][n]; m = mine["R5"][n]
    num(m["gap"]["own"], t["lowest_of_this_projects_four_minus_highest_of_the_curves_four"]["own_threshold"], f"R5 gap own {n}")
    num(m["gap"]["train140"], t["lowest_of_this_projects_four_minus_highest_of_the_curves_four"]["threshold_from_the_140_training_eyes"], f"R5 gap 140 {n}")
    nums(m["gap_without_one_eye_own"], t["that_gap_without_one_validation_eye_own_threshold"], f"R5 gap without one eye {n}")
    for a in m["scores_own"]:
        num(m["scores_own"][a], t["own_threshold"][a], f"R5 own {n} {a}"); num(m["scores_train140"][a], t["threshold_from_the_140_training_eyes"][a], f"R5 140 {n} {a}")
        nums([m["thresholds_own"][a], m["thresholds_train140"][a]], t["thresholds"][a], f"R5 thresholds {n} {a}")
    word(m["word"], t["word"], f"R5 word {n}")
t = theirs["R5"]["wider_minus_small"]; m = mine["R5"]["size"]
for a, bb in (("own", "own_threshold"), ("train140", "threshold_from_the_140_training_eyes")):
    num(m["stats"][a]["m"], t[bb]["mean"], f"R5 size {bb}"); num(m["stats"][a]["h"], t[bb]["half_width"], f"R5 size half width {bb}")
word(m["word"], t["word"], "R5 size word")
for key, t in theirs["spreads"]["initialisations"].items():
    n, v, _ = [x.strip() for x in key.split(",")]
    m = mine["initialisations_apart"][f"{n}|{v}"]
    num(m["rms"], t["root_mean_square"], f"spread {key}"); num(m["mean"], t["mean"], f"spread mean {key}")
for key, t in theirs["spreads"]["seeds_of_a_pretraining"].items():
    n, v, nm = [x.strip() for x in key.split(",")]
    X = nm.split("_")[0]
    m = mine["seeds_apart"][f"{n}|{v}|{X}|{'draws 0-5' if t['draws'] == 6 else 'draws 0-2'}"]
    num(m["rms"], t["root_mean_square"], f"seeds {key}")
cells = 0
for row in theirs["cells"]:
    m = mine["cells"][f"{row['net']}|{row['init']}|{row['variant']}|{row['draw']}"]
    cells += 1
    num(m["S"], row["S"], f"cell S {row['net']} {row['variant']} {row['init']} d{row['draw']}"); num(m["S_wide"], row["S_on_the_wider_grid"], "cell S wide"); num(m["S_best"], row["S_at_that_threshold"], "cell S best")
    num(m["threshold"], row["threshold"], "cell threshold"); num(m["threshold_wide"], row["threshold_on_the_wider_grid"], "cell threshold wide"); num(m["loses_to_its_threshold"], row["lost_to_the_threshold_rule"], "cell lost")
    num(m["loss_last"], row["loss_last"], "cell end loss"); num(m["labelled_share_trained"], row["labelled_share_of_the_five_trained_images"], "cell labelled share")
    word(m["ceiling"], row["ceiling"], "cell ceiling")
# the marks of R6: the table maker's against mine
r6marks = {n: theirs["R6"][n]["marks"] for n in ("unet", "unet_w32")}
out = {"numbers_compared": n_num, "words_flags_and_marks_compared": n_word, "largest_difference_of_a_number": worst, "differ": bad, "cells_compared": cells, "cells_in_mine": len(mine["cells"]),
       "marks_beside_R6_in_the_builds_tables": r6marks, "marks_beside_R6_in_mine": {n: mine["marks"][f"R6|{n}"]["marks"] for n in ("unet", "unet_w32")},
       "E_in_the_readings_without_one_eye": {n: [x["R6"][n]["E"] for x in mine["rules_without_one_eye"]] for n in ("unet", "unet_w32")},
       "E_at_best_thresholds": {n: mine["rules_best"]["R6"][n]["E"] for n in ("unet", "unet_w32")}, "E_on_the_wider_grid": {n: mine["rules_wide"]["R6"][n]["E"] for n in ("unet", "unet_w32")},
       "table_maker_sha256_in_results_json": theirs["table_maker_sha256"], "addendum_sha256_in_results_json": theirs["addendum_sha256"], "made_utc": theirs["made_utc"]}
json.dump(out, open(V / "compare_with_the_builds_tables.json", "w"), indent=1)
print(json.dumps(out, indent=1))
