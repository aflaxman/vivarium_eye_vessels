"""Records that the harness does not write, and one that it can: what each making gives.

Every record here is a made-up case with one thing changed in memory. Nothing is written
but ``outside.json``.
"""

import json, sys
import tools

kept = tools.Kept()
a = tools.loaded_making(tools.HERE / "a" / "read.py", "making_a")
b = tools.loaded_making(tools.HERE / "b" / "read.py", "making_b")


def both(texts):
    by_a, by_b = tools.read_by(a, texts, kept), tools.read_by(b, texts, kept)
    return {
        "differs": tools.differences(by_a, by_b),
        "words_a": {row: by_a[row].get("word") for row in tools.ROWS},
        "words_b": {row: by_b[row].get("word") for row in tools.ROWS},
        "sentences_S4_a": by_a["S4"].get("sentences"),
        "keys_of_S1_a": sorted(by_a["S1"]),
        "keys_of_S1_b": sorted(by_b["S1"]),
        "sentences_S1_b": by_b["S1"].get("sentences"),
    }


def without(case, name):
    texts = dict(tools.bundle(case))
    del texts[name]
    return texts


def changed(case, name, change):
    texts = dict(tools.bundle(case))
    held = json.loads(texts[name])
    change(held)
    texts[name] = json.dumps(held)
    return texts


def no_runs_of(arm):
    def change(held):
        for run in [r for r in held["runs"] if r.startswith(arm + "_s")]:
            del held["runs"][run]

    return change


def n_counts_at_4000(held):
    # R less N in L becomes 0.05, 0.05, 0.04 at 4,000 steps: it counts at +0.02
    for seed, value in enumerate((0.61, 0.62, 0.64)):
        held["runs"][f"N_s{seed}_4000"]["own"]["main"]["L.all"] = value


def r_stays_at_4000(held):
    # cut 5 with Z trained again: R less Z becomes 0.01, 0.005, 0.01 in L and in U
    for seed in range(3):
        for score, less in (("L.all", (0.01, 0.005, 0.01)), ("U.all", (0.01, 0.005, 0.01))):
            r = held["runs"][f"R_s{seed}_4000"]["own"]["main"][score]
            held["runs"][f"Z_s{seed}_4000"]["own"]["main"][score] = round(r - less[seed], 6)


found = {
    "cut_6_N_trained_again_no_seeds with R less N counting in L at 4,000 steps": both(
        changed("cut_6_N_trained_again_no_seeds", "scores.json", n_counts_at_4000)
    ),
    "all_pass without test_eyes_begun.json": both(
        without("all_pass", "test_eyes_begun.json")
    ),
    "all_pass with cut 7": both(
        changed("all_pass", "test_eyes_begun.json", lambda h: h.update(cut=7))
    ),
    "all_pass without scores.json": both(without("all_pass", "scores.json")),
    "all_pass without rules/rules.json": both(without("all_pass", "rules/rules.json")),
    "all_pass without trained_out.json": both(without("all_pass", "trained_out.json")),
    "all_pass without the runs of H": both(
        changed("all_pass", "scores.json", no_runs_of("H"))
    ),
    "S4_five_seeds_pass without STEP_11_ENDED": both(
        without("S4_five_seeds_pass", "STEP_11_ENDED")
    ),
    "S4_five_seeds_pass without scores_step_11.json": both(
        without("S4_five_seeds_pass", "scores_step_11.json")
    ),
    "all_pass with scores.json that is no JSON": both(
        dict(tools.bundle("all_pass"), **{"scores.json": "{"})
    ),
}
kept.save()
for name, one in found.items():
    print(name, "| differs in", len(one["differs"]), "names |", one["differs"][:6])
    if one["differs"] or name.startswith("cut_6"):
        print("    a:", one["words_a"])
        print("    S4 sentences of a:", one["sentences_S4_a"])
        print(
            "    b:",
            one["words_b"],
            one["sentences_S1_b"] if one["words_b"]["S1"] is None else "",
        )
(tools.HERE / "outside.json").write_text(json.dumps(found, indent=1) + "\n")
