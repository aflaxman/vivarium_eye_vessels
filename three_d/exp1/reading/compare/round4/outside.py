"""Outside the records: both makings on made-up records that no case holds.

    outside.py [TRIALS]        # writes outside.json

Each trial takes the made-up runs directory of one case and changes it at random, in
memory: planted numbers moved by steps of 0.005 (so that differences fall on 0, on a
margin and on a bound), runs, scores and files taken away, the words "trained out" and
the cut changed, best rules without a name or without a score. Nothing here is a score
of a method. The two makings read the same texts; what differs between them is listed
by name. The helper is not called: one cheap number stands in its place for both, so
that a trial costs no simulation and the arguments that each making hands over are held
against each other all the same.
"""

from __future__ import annotations

import json
import random
import sys
import time
from typing import Any

import tools

sys.dont_write_bytecode = True
NAN = float("nan")
BASES = (
    "all_pass",
    "S4_five_seeds_pass",
    "five_seeds_beside",
    "not_trained_out_at_4000",
    "not_trained_out_then_out",
    "S4_calls_and_R_was_trained_again_step_11_at_2000",
    "step_11_two_rows_at_different_steps",
    "S4K_wiring_did_not_call",
    "S3_five_seeds_e_on_five",
    "cut_3_X",
    "cut_5_Z_trained_again_would_fail",
    "cut_6_N_trained_again_would_pass",
    "R_late_2D-P_is_held_against_R_at_4000",
    "2D-P_trained_again",
    "guard_not_checked_N_five_seeds",
    "S2_not_read_does_not_call_five_seeds",
)
SCORES = (
    "L.all",
    "L.capillary",
    "L.wide",
    "U.all",
    "U.capillary",
    "U.wide",
    "K2",
    "K2.without_largest",
    "P.lumen",
    "P.large",
    "P.capillary",
    "e.L",
    "e.U",
    "area_under_precision_recall.once",
)
WORDS = ("trained out", "not trained out", "not checked")
STEPS = [round(0.005 * k, 3) for k in range(-16, 17)]


class Stand_in:
    """In the place of the helper: one number from what a making hands over."""

    def __call__(self, spread: float, margin: float, n: int) -> float:
        return round(100.0 * spread + margin + n / 10.0, 9)


def changed(texts: dict[str, str], rng: random.Random) -> tuple[dict[str, str], list[str]]:
    held: dict[str, Any] = {}
    for name, text in texts.items():
        try:
            held[name] = json.loads(text) if name.endswith(".json") else text
        except ValueError:
            held[name] = text
    done: list[str] = []
    for _ in range(rng.randint(1, 8)):
        kind = rng.random()
        files = [name for name in ("scores.json", "scores_step_11.json") if name in held]
        file = rng.choice(files)
        runs = held[file].get("runs", {}) if isinstance(held[file], dict) else {}
        if kind < 0.55 and runs:
            run = rng.choice(sorted(runs))
            part = runs[run][rng.choice(sorted(runs[run]))]
            score = rng.choice(SCORES)
            if score in part["main"]:
                step = rng.choice(STEPS)
                part["main"][score] = round(part["main"][score] + step, 6)
                done.append(f"{file}: {run} {score} moved by {step}")
        elif kind < 0.62 and runs:
            run = rng.choice(sorted(runs))
            part = runs[run][rng.choice(sorted(runs[run]))]
            score = rng.choice(SCORES)
            if score in part["main"]:
                if rng.random() < 0.5:
                    part["main"][score] = NAN
                    done.append(f"{file}: {run} {score} is no number")
                else:
                    del part["main"][score]
                    done.append(f"{file}: {run} has no {score}")
        elif kind < 0.67 and runs:
            run = rng.choice(sorted(runs))
            del runs[run]
            done.append(f"{file}: no run {run}")
        elif kind < 0.74:
            main = held["scores.json"].get("rules", {}).get("main", {})
            keys = [key for key in main if key.startswith("rule")]
            if keys:
                key = rng.choice(sorted(keys))
                number = key.split("_", 1)[1]
                roll = rng.random()
                if roll < 0.8:
                    step = rng.choice(STEPS)
                    main[key][number] = round(main[key][number] + step, 6)
                    done.append(f"rule {key} moved by {step}")
                elif roll < 0.9:
                    del main[key]
                    done.append(f"no entry of the rule {key}")
                else:
                    main[key][number] = NAN
                    done.append(f"rule {key} has no number")
        elif kind < 0.82 and isinstance(held.get("trained_out.json"), dict):
            words = held["trained_out.json"]
            at = rng.choice(("at_2000", "at_4000"))
            arm = rng.choice(("R", "H", "N", "X", "Z", "2D-V", "2D-P"))
            if rng.random() < 0.85:
                words.setdefault(at, {})[arm] = {"word": rng.choice(WORDS)}
                done.append(f"trained_out {at} {arm}: {words[at][arm]['word']}")
            elif arm in words.get(at, {}):
                del words[at][arm]
                done.append(f"trained_out {at}: no entry of {arm}")
        elif kind < 0.88 and isinstance(held.get("test_eyes_begun.json"), dict):
            cut = rng.choice((0, 1, 2, 3, 4, 5, 6, 0, 0, 7, 2.0, True, "3", None))
            held["test_eyes_begun.json"]["cut"] = cut
            done.append(f"cut written {cut!r}")
        elif kind < 0.92 and isinstance(held.get("rules/rules.json"), dict):
            best = held["rules/rules.json"].get("best_rule", {})
            number = rng.choice(("L.all", "L.capillary", "U.all", "U.capillary"))
            roll = rng.random()
            if roll < 0.4 and number in best:
                del best[number]
                done.append(f"no best rule of {number}")
            elif roll < 0.7:
                best[number] = rng.choice(("rule1", "rule2", "rule9", "", 7, None))
                done.append(f"best rule of {number}: {best[number]!r}")
            else:
                best[number] = "rule1"
                done.append(f"best rule of {number}: rule1")
        elif kind < 0.95:
            name = rng.choice(
                (
                    "rules/rules.json",
                    "trained_out.json",
                    "STEP_11_ENDED",
                    "scores_step_11.json",
                    "test_eyes_begun.json",
                )
            )
            if name in held:
                del held[name]
                done.append(f"no file {name}")
        else:
            runs_first = held["scores.json"].get("runs", {})
            pictures = [run for run in runs_first if run.startswith(("2D-P", "R_"))]
            if pictures:
                run = rng.choice(sorted(pictures))
                part = runs_first[run]["own"]
                where = "per_volume" if run.startswith("2D-P") else "own_family"
                score = rng.choice(("P.large", "K2", "K2.without_largest", "P.lumen"))
                step = rng.choice(STEPS)
                if where == "own_family" and score in part.get("own_family", {}):
                    part["own_family"][score] = round(part["own_family"][score] + step, 6)
                    done.append(f"{run} own family {score} moved by {step}")
                elif where == "per_volume":
                    volume = rng.choice(sorted(part["per_volume"]))
                    if score in part["per_volume"][volume]:
                        if rng.random() < 0.15:
                            part["per_volume"][volume][score] = NAN
                        else:
                            part["per_volume"][volume][score] = round(
                                part["per_volume"][volume][score] + step, 6
                            )
                        done.append(f"{run} {volume} {score} changed")
    texts_now = {
        name: (value if isinstance(value, str) else json.dumps(value))
        for name, value in held.items()
    }
    return texts_now, done


def main() -> int:
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    started = time.time()
    rng = random.Random(2026120502)
    a = tools.loaded_making(tools.HERE / "a" / "read.py", "making_a")
    b = tools.loaded_making(tools.HERE / "b" / "read.py", "making_b")
    stand_in: Any = Stand_in()
    bundles = {case: tools.bundle(case) for case in BASES}
    differ: list[dict[str, Any]] = []
    words: dict[str, int] = {}
    tried = 0
    for trial in range(trials):
        if time.time() - started > 240:
            break
        case = rng.choice(BASES)
        texts, done = changed(bundles[case], rng)
        given_a = tools.read_by(a, texts, stand_in)
        given_b = tools.read_by(b, texts, stand_in)
        tried += 1
        for row in tools.ROWS:
            word = str(given_a[row].get("word"))
            if "not_read_because" in given_a[row]:
                word = "no word: " + given_a[row]["not_read_because"]
            words[f"{row}: {word}"] = words.get(f"{row}: {word}", 0) + 1
        found = tools.differences(given_a, given_b)
        if found:
            differ.append(
                {
                    "trial": trial,
                    "case": case,
                    "changed": done,
                    "differs_in": found[:12],
                    "how_many_names": len(found),
                }
            )
    result = {
        "what": "both makings on made-up records that no case holds; the helper stood in",
        "trials": tried,
        "trials_in_which_the_two_differ": len(differ),
        "words_of_making_a_in_the_trials": dict(sorted(words.items())),
        "where_the_two_differ": differ[:40],
        "seconds": round(time.time() - started, 1),
    }
    (tools.HERE / "outside.json").write_text(json.dumps(result, indent=1) + "\n")
    print(
        json.dumps({k: v for k, v in result.items() if k != "where_the_two_differ"}, indent=1)
    )
    for one in differ[:12]:
        print(one)
    return 0


if __name__ == "__main__":
    sys.exit(main())
