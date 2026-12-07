"""Tests of the made-up records: every name against the code of the harness that writes
the real one, the same bytes twice, every case made, an answer for every case."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_records as made  # noqa: E402

import evaluate_source  # noqa: E402,F401  (see conftest: the text of evaluate.py)
import freeze  # noqa: E402
import places  # noqa: E402
import rules  # noqa: E402
import run_queue  # noqa: E402
import scores  # noqa: E402

CASES = made.load_cases()
ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")


def source(name: str) -> str:
    return (made.HARNESS / name).read_text()


def made_up_field() -> tuple[dict, dict, np.ndarray]:
    """A small field of made-up arrays (no eye) and an answer of every kind."""
    rng = np.random.default_rng(1)
    shape = (16, 12, 12)
    klass = rng.choice([0, 0, 0, 1, 2, 3], size=shape).astype(np.uint8)
    k = np.where(klass == 1, 1, np.where(klass == 2, 2, 0)).astype(np.uint8)
    truth = {
        "klass": klass,
        "shown": rng.random(shape) < 0.9,
        "under": rng.random(shape) < 0.3,
        "k": k,
        "calibre_um": rng.uniform(5.0, 30.0, size=shape).astype(np.float32),
        "label_lumen": rng.random(shape[1:]) < 0.6,
        "label_large": rng.random(shape[1:]) < 0.2,
        "label_capillary": rng.random(shape[1:]) < 0.5,
    }
    answer = {
        "lumen_l": rng.random(shape) < 0.4,
        "lumen_u": rng.random(shape) < 0.4,
        "artery": rng.random(shape) < 0.5,
        "tail": rng.random(shape) < 0.3,
        "artery_2d": rng.random(shape[1:]) < 0.5,
        "p_lumen": rng.random(shape[1:]) < 0.5,
        "p_large": rng.random(shape[1:]) < 0.5,
        "p_capillary": rng.random(shape[1:]) < 0.5,
    }
    return truth, answer, rng.random(shape) < 0.4


def names_evaluate_adds() -> set[str]:
    """The names that ``evaluate.run_test`` adds for a 3D arm, read from its text."""
    text = source("evaluate.py")
    found = set(re.findall(r'"(R2\.[^"]+)"', text))
    found |= set(re.findall(r'numbers\["([^"]+)"\]', text))
    return found


def test_the_names_of_a_3d_run_are_those_that_the_harness_writes() -> None:
    truth, answer, tail = made_up_field()
    by_the_harness = set(scores.score_volume(answer, truth, tail)) | names_evaluate_adds()
    planted = set(made.scores_of_a_run("R", 0, {"L.all": 0.5, "U.all": 0.4}))
    assert planted == by_the_harness
    assert set(scores.READ_BY_A_TEST) <= planted and set(scores.BESIDE_E) <= planted


def test_the_names_of_a_2d_run_are_those_that_the_harness_writes() -> None:
    truth, answer, _ = made_up_field()
    flat = {name: value for name, value in answer.items() if value.ndim == 2}
    assert set(made.scores_of_a_run("2D-V", 0, {})) == set(scores.score_volume(flat, truth))


def test_the_names_of_the_rules_are_those_that_the_harness_writes(tmp_path: Path) -> None:
    truth, answer, tail = made_up_field()
    record = made.record_of_the_rules({})
    assert tuple(made.NUMBERS_OF_A_RULE) == tuple(rules.NUMBERS)
    assert record["best_rule"] == rules.best_rule(record["rules"])
    main = record["test"]["main"]
    of_l = set(scores.score_volume({"lumen_l": answer["lumen_l"]}, truth, tail))
    of_u = set(scores.score_volume({"lumen_u": answer["lumen_u"]}, truth, tail))
    adds = names_evaluate_adds()
    r2, once = {n for n in adds if n.startswith("R2.")}, {n for n in adds if "once" in n}
    assert set(main["rule7_L.all"]) == of_l and set(main["rule7_U.all"]) == of_u
    assert set(main["rule6_L.capillary"]) == of_l and set(main["rule3_U.capillary"]) == of_u
    assert set(main["rule1_L.all"]) == of_l | r2 | once
    assert set(main["rule2_L.all"]) == of_l | once and set(main["rule4_L.all"]) == of_l | r2
    of_prior = set(scores.score_volume({"lumen_l": answer["lumen_l"]}, truth, None))
    assert set(main["prior_L.all"]) == of_prior
    one_kind = {"artery": answer["artery"], "artery_2d": answer["artery_2d"]}
    assert set(record["test"]["every_voxel_of_the_commoner_kind"]) == set(
        scores.score_volume(one_kind, truth, None)
    )
    text = source("rules.py")
    for key in list(record["test"]) + [k for k in record if k not in ("made_up", "test")]:
        assert f'"{key}"' in text, key
    assert 'f"{rule}_{number}"' in text and 'f"prior_{number}"' in text


def test_the_parts_of_a_record_are_those_that_the_harness_writes(tmp_path: Path) -> None:
    out = made.make("all_pass", tmp_path / "runs")
    record = json.loads((out / "R_s0" / "record.json").read_text())
    text = source("evaluate.py")
    part = record["test"]["by_threshold_set"]["own"]
    for key in list(record["test"]) + list(part) + list(record["threshold"]["own"]):
        assert f'"{key}"' in text, key
    assert set(json.loads((out / "N_s0" / "record.json").read_text())["threshold"]) == {
        "own",
        "eye6006",
        "seconds",
        "written",
    }
    assert [tag for tag, _, _ in sys.modules["evaluate_source"].THRESHOLD_SETS_OF_N] == [
        "own",
        "eye6006",
    ]
    names = set(part["per_volume"])
    assert "held_field6007_q0.npz" in names and "random_field6008_q1.npz" in names
    assert "f\"{'picture' if arm == '2D-P' else family}_field{field}_q{q}.npz\"" in text
    picture = json.loads((out / "2D-P_s0" / "record.json").read_text())
    assert (
        "picture_field6007_q0.npz" in picture["test"]["by_threshold_set"]["own"]["per_volume"]
    )
    train = source("train.py")
    for key in (k for k in record if k not in ("made_up", "threshold", "test")):
        assert f'"{key}"' in train, key


def test_scores_json_is_what_the_freeze_gathers(tmp_path: Path) -> None:
    out = made.make("S4_five_seeds_pass", tmp_path / "runs")
    held = json.loads((out / "scores.json").read_text())
    assert held.pop("made_up") is True
    gathered = freeze.gathered(out)
    assert json.dumps(held) == json.dumps(gathered)
    later = json.loads((out / "scores_step_11.json").read_text())
    assert (
        set(later["runs"])
        == set(freeze.runs_of_step_11(out))
        == {
            "R_s3",
            "R_s4",
            "N_s3",
            "N_s4",
        }
    )
    assert not set(later["runs"]) & set(held["runs"]) and later["rules"] == {}
    step_11 = json.loads((out / freeze.STEP_11).read_text())
    assert set(step_11) - {"made_up"} == {"starts", "readings", "runs"}
    for name in ("STEP_11_ENDED", "scores_step_11.json", "freeze_step_11.json"):
        assert name in freeze.STEP_11_FILES and (out / name).exists()
    text = source("freeze.py")
    for key in (k for k in json.loads((out / "freeze.json").read_text()) if k != "made_up"):
        assert f'"{key}"' in text, key
    assert (out / "QUEUE_ENDED").exists() and '"QUEUE_ENDED"' in text


@pytest.mark.parametrize("cut", range(7))
def test_the_runs_of_a_cut_are_those_that_the_queue_scores(
    cut: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    name = {0: "all_pass", 1: "cut_1_own_family", 2: "cut_2_2D-P", 3: "cut_3_X"}.get(cut)
    name = name or {4: "cut_4_R0", 5: "cut_5_Z_seeds", 6: "cut_6_N_seeds"}[cut]
    out = made.make(name, tmp_path / "runs")
    three, two = run_queue.arms_of(cut)
    wanted = {f"{arm}_s{seed}" for arm in two for seed in run_queue.SEEDS}
    wanted |= {f"{arm}_s{seed}" for arm in three for seed in run_queue.seeds_of(arm, cut)}
    held = json.loads((out / "scores.json").read_text())
    assert set(held["runs"]) == wanted
    begun = json.loads((out / "test_eyes_begun.json").read_text())
    assert begun["cut"] == cut
    text = source("run_queue.py")
    for key in (k for k in begun if k != "made_up"):
        assert f'"{key}"' in text, key
    own = held["runs"]["R_s0"]["own"]["own_family"]
    assert (own == {}) == (cut >= 1)
    monkeypatch.setenv("EXP3D_RUNS", str(out))
    words = run_queue.trained_out_words(2000, 4000, run_queue.ORDER_3D + places.ARMS_2D)
    planted = json.loads((out / "trained_out.json").read_text())
    assert planted["line"] == run_queue.LINE
    for arm, entry in words.items():
        assert set(entry) == set(planted["at_2000"][arm]), arm
        assert entry["word"] == planted["at_2000"][arm]["word"], arm


def test_an_arm_that_is_not_trained_out_is_trained_again_as_the_queue_does(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = made.make("not_trained_out_at_4000", tmp_path / "runs")
    monkeypatch.setenv("EXP3D_RUNS", str(out))
    planted = json.loads((out / "trained_out.json").read_text())
    words = run_queue.trained_out_words(2000, 4000, run_queue.ORDER_3D + places.ARMS_2D)
    assert words["Z"]["word"] == planted["at_2000"]["Z"]["word"] == "not trained out"
    again = run_queue.trained_again({"Z"}, run_queue.ORDER_3D + places.ARMS_2D)
    assert again == ["R", "Z", "X"] and set(planted["at_4000"]) == set(again)
    late = run_queue.trained_out_words(4000, 8000, tuple(again))
    assert {arm: entry["word"] for arm, entry in late.items()} == {
        arm: entry["word"] for arm, entry in planted["at_4000"].items()
    }
    assert set(late["Z"]) == set(planted["at_4000"]["Z"])
    held = json.loads((out / "scores.json").read_text())["runs"]
    for arm in again:
        assert {f"{arm}_s{seed}_4000" for seed in (0, 1, 2)} <= set(held)
        assert f"{arm}_s0_8000" not in held and (out / f"{arm}_s0_8000").is_dir()
    assert "H_s0_4000" not in held and (out / "H_s0_4000" / "record.json").exists()


def test_a_score_that_is_no_number_stands_as_the_harness_writes_it(tmp_path: Path) -> None:
    out = made.make("edge_no_number_one_seed", tmp_path / "runs")
    text = (out / "scores.json").read_text()
    assert "NaN" in text
    main = json.loads(text)["runs"]["Z_s1"]["own"]["main"]
    assert main["L.all"] != main["L.all"] and main["U.all"] == main["U.all"]
    assert json.dumps(scores.mean_of([{"x": float("nan")}])) == '{"x": NaN}'


def test_main_is_the_mean_of_the_main_volumes(tmp_path: Path) -> None:
    out = made.make("all_pass", tmp_path / "runs")
    for run, sets in json.loads((out / "scores.json").read_text())["runs"].items():
        for part in sets.values():
            main = [
                v
                for n, v in part["per_volume"].items()
                if n.startswith(("held_", "picture_"))
            ]
            assert len(main) == 12
            for name, value in scores.mean_of(main).items():
                assert abs(value - part["main"][name]) < 1e-9, (run, name)


def test_every_case_is_made_twice_with_the_same_bytes(tmp_path: Path) -> None:
    listed = json.loads((HERE / "digests_of_the_cases.json").read_text())["cases"]
    assert set(listed) == set(CASES)
    for name in CASES:
        first = made.digest_of(made.make(name, tmp_path / "a"))
        second = made.digest_of(made.make(name, tmp_path / "b"))
        assert first == second == listed[name], name
        no_json = [tmp_path / "a" / file for file in CASES[name].get("no_json", [])]
        for path in (tmp_path / "a").rglob("*.json"):
            if path in no_json:
                assert path.read_text() == made.NO_JSON
                continue
            assert json.loads(path.read_text()).get("made_up") is True, path


def test_the_cases_file_is_the_one_of_its_writer() -> None:
    import write_cases

    held = json.loads((HERE / "cases.json").read_text())
    assert held == {"made_up": True, "cases": json.loads(json.dumps(write_cases.CASES))}
    for name, case in CASES.items():
        assert case["for"] and case["planted"], name


def test_every_case_has_its_answer_with_a_word_for_every_row() -> None:
    words = {"pass", "fail", "not decided", "no pass and no fail"}
    words |= {"not decided: not trained out", "trained out: not checked"}
    words |= {"not decided: X was cut"}
    halves = ("pass", "fail", "not decided")
    words |= {f"wiring: {a}; depth: {b}" for a in halves for b in halves}
    not_read = {
        "scores.json does not stand or holds no runs",
        "test_eyes_begun.json does not stand or its cut is no number from 0 to 6",
        "a record has a form that the harness does not write",
    }
    said_why = set()
    for name in CASES:
        answer = json.loads((HERE / "answers" / f"{name}.json").read_text())
        assert answer["made_up"] is True and tuple(answer["word"]) == ROWS, name
        why = answer.get("not_read_because", {row: None for row in ROWS})
        assert tuple(why) == ROWS and set(why.values()) - {None} <= not_read, name
        said_why |= set(why.values()) - {None}
        for row in ROWS:
            # A row that cannot be read has no word, and every other row has one.
            assert (answer["word"][row] is None) == (why[row] is not None), (name, row)
            assert answer["word"][row] is None or answer["word"][row] in words, (name, row)
            if why[row] is not None:
                assert not [key for key in answer["extra"] if key.split(".")[0] == row]
    assert said_why == not_read
    said = {
        json.loads((HERE / "answers" / f"{name}.json").read_text())["word"][row]
        for name in CASES
        for row in ("S1", "S2", "S3", "S4", "S5")
    }
    assert {"pass", "fail", "not decided"} <= said
    halves_said = {
        json.loads((HERE / "answers" / f"{name}.json").read_text())["word"]["S4-K"]
        for name in CASES
    }
    for wiring, depth in (
        ("pass", "pass"),
        ("pass", "not decided"),
        ("pass", "fail"),
        ("fail", "pass"),
        ("not decided", "pass"),
        ("not decided", "not decided"),
    ):
        assert f"wiring: {wiring}; depth: {depth}" in halves_said
    for row in ("S1", "S2", "S3", "S4", "S5"):
        of_row = {
            json.loads((HERE / "answers" / f"{name}.json").read_text())["word"][row]
            for name in CASES
        }
        assert {"pass", "fail", "not decided"} <= of_row, row


def test_the_arms_of_a_reading_are_those_of_the_harness() -> None:
    text = (HERE / "FORMAT.md").read_text()
    for row, arms in places.READINGS.items():
        assert f"| {row} | {', '.join(arms)} |" in text, row
    assert run_queue.READINGS_THAT_CALL_NO_SEEDS == ("S2x",)


def test_the_places_that_the_format_names_stand_in_a_made_up_record(tmp_path: Path) -> None:
    out = made.make("S4_five_seeds_pass", tmp_path / "runs")
    held = json.loads((out / "scores.json").read_text())
    best = json.loads((out / "rules" / "rules.json").read_text())["best_rule"]
    assert "best_rule" not in held["rules"]
    for number in rules.NUMBERS:
        assert number in held["rules"]["main"][f"{best[number]}_{number}"]
    main = held["runs"]["R_s0"]["own"]["main"]
    for name in ("L.all", "L.wide.recall", "U.capillary", "K2.without_largest", "e.L", "e.U"):
        assert name in main, name
    for name in ("largest_run_share.artery", "runs.vein", "P.large.every_pixel_marked"):
        assert name in main, name
    assert "area_under_precision_recall.once" in main
    assert set(held["runs"]["N_s0"]) == {"own", "eye6006"}
    assert "P.lumen" in held["runs"]["R_s0"]["own"]["own_family"]
    pictures = held["runs"]["2D-P_s0"]["own"]["per_volume"]
    for field in (6007, 6008):
        for q in (0, 1):
            assert "P.large" in pictures[f"picture_field{field}_q{q}.npz"]
    words = json.loads((out / "trained_out.json").read_text())
    assert words["at_2000"]["Z"]["word"] == "trained out" and "at_4000" not in words
    assert json.loads((out / "test_eyes_begun.json").read_text())["cut"] == 0
    text = (HERE / "FORMAT.md").read_text()
    for name in made.CASES:
        assert (HERE / "answers" / f"{name}.json").exists()
    for name in ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5"):
        assert f"**{name}.**" in text


def test_a_case_can_plant_what_the_harness_does_not_write(tmp_path: Path) -> None:
    """The ways of a made-up record to lack a run or a file (COORDINATOR.md, A26)."""
    out = made.make("edge_run_missing_two_seeds", tmp_path / "runs")
    held = json.loads((out / "scores.json").read_text())["runs"]
    assert "N_s2" not in held and {"N_s0", "N_s1", "R_s2"} <= set(held)
    assert not (out / "N_s2").exists()
    assert json.loads((out / "test_eyes_begun.json").read_text())["cut"] == 0
    for name, file in (
        ("no_scores_json", "scores.json"),
        ("no_test_eyes_begun_json", "test_eyes_begun.json"),
        ("no_trained_out_json", "trained_out.json"),
        ("no_rules_json", "rules/rules.json"),
    ):
        out = made.make(name, tmp_path / "runs")
        assert not (out / file).exists(), name
        others = {"scores.json", "test_eyes_begun.json", "trained_out.json", "QUEUE_ENDED"}
        assert all((out / other).exists() for other in others - {file}), name
    out = made.make("no_rules_json", tmp_path / "runs")
    assert "rule7_L.all" in json.loads((out / "scores.json").read_text())["rules"]["main"]
    out = made.make("scores_json_holds_no_runs", tmp_path / "runs")
    held = json.loads((out / "scores.json").read_text())
    assert held["runs"] == {} and held["rules"]["main"]
    out = made.make("scores_json_is_no_json", tmp_path / "runs")
    with pytest.raises(json.JSONDecodeError):
        json.loads((out / "scores.json").read_text())
    out = made.make("cut_7", tmp_path / "runs")
    assert json.loads((out / "test_eyes_begun.json").read_text())["cut"] == 7
    assert "X_s0" in json.loads((out / "scores.json").read_text())["runs"]
    assert 7 not in range(len(run_queue.CUTS) + 1)


def test_step_11_for_a_row_at_2000_steps_whose_arm_was_trained_again(tmp_path: Path) -> None:
    """The three states of the case of A26, point 5, held by what a making reads from the
    made-up record: R was trained again and has its three seeds at both steps, N at 2,000
    steps alone; seeds 3 and 4 of R stand at the steps that the case plants."""
    name = "S4_calls_and_R_was_trained_again"
    out = made.make(name, tmp_path / "runs")
    held = set(json.loads((out / "scores.json").read_text())["runs"])
    assert {f"R_s{seed}{steps}" for seed in (0, 1, 2) for steps in ("", "_4000")} <= held
    assert {"N_s0", "N_s1", "N_s2"} <= held and not {"N_s0_4000", "N_s1_4000"} & held
    assert not (out / "STEP_11_ENDED").exists() and not (out / freeze.STEP_11).exists()
    words = json.loads((out / "trained_out.json").read_text())
    assert words["at_2000"]["R"]["word"] == "trained out" and set(words["at_4000"]) == {
        "R",
        "H",
    }
    out = made.make(name + "_step_11_at_4000", tmp_path / "runs")
    later = json.loads((out / "scores_step_11.json").read_text())["runs"]
    assert set(later) == {"R_s3_4000", "R_s4_4000", "N_s3", "N_s4"}
    out = made.make(name + "_step_11_at_2000", tmp_path / "runs")
    later = json.loads((out / "scores_step_11.json").read_text())["runs"]
    assert set(later) == {"R_s3", "R_s4", "N_s3", "N_s4"}
    assert {"R_s0", "R_s0_4000", "H_s2_4000"} <= set(
        json.loads((out / "scores.json").read_text())["runs"]
    )


def test_step_11_with_runs_of_one_arm_at_both_steps(tmp_path: Path) -> None:
    """A26, point 17: two rows called that read R at different steps, and each finds the
    runs of seeds 3 and 4 at its own steps in the made-up record."""
    out = made.make("step_11_two_rows_at_different_steps", tmp_path / "runs")
    later = json.loads((out / "scores_step_11.json").read_text())["runs"]
    assert set(later) == {
        "R_s3",
        "R_s4",
        "R_s3_4000",
        "R_s4_4000",
        "H_s3_4000",
        "H_s4_4000",
        "N_s3",
        "N_s4",
    }
    assert json.loads((out / freeze.STEP_11).read_text())["readings"] == ["S1", "S4"]
    assert later["R_s3"]["own"]["main"]["L.all"] == 0.65
    assert later["R_s3_4000"]["own"]["main"]["L.all"] == 0.69
    first = json.loads((out / "scores.json").read_text())["runs"]
    assert not set(later) & set(first) and {"R_s2", "R_s2_4000", "H_s2_4000"} <= set(first)
    words = json.loads((out / "trained_out.json").read_text())
    assert words["at_2000"]["H"]["word"] == "not trained out"
    assert words["at_2000"]["R"]["word"] == "trained out" and set(words["at_4000"]) == {
        "R",
        "H",
    }


def test_a_case_can_plant_what_points_19_and_20_of_a26_speak_of(tmp_path: Path) -> None:
    """Records that the queue cannot write, or has not finished (COORDINATOR.md, A26)."""
    out = made.make("best_rule_without_an_entry", tmp_path / "runs")
    main = json.loads((out / "scores.json").read_text())["rules"]["main"]
    best = json.loads((out / "rules" / "rules.json").read_text())["best_rule"]
    assert best["L.all"] == "rule7" and "rule7_L.all" not in main and "rule7_U.all" in main
    out = made.make("best_rule_without_a_number", tmp_path / "runs")
    main = json.loads((out / "scores.json").read_text())["rules"]["main"]
    entry = main["rule6_L.capillary"]
    assert entry["L.capillary"] != entry["L.capillary"] and entry["L.all"] == entry["L.all"]
    assert main["rule7_L.all"]["L.all"] == 0.5
    out = made.make("best_rule_is_an_empty_text", tmp_path / "runs")
    best = json.loads((out / "rules" / "rules.json").read_text())["best_rule"]
    assert best["L.all"] == "" and best["U.all"] == "rule7"
    assert "rule7_L.all" in json.loads((out / "scores.json").read_text())["rules"]["main"]
    # a word that is no rule's, with the entry of the prior by sample (SILENCES.md, 42)
    out = made.make("best_rule_is_the_prior", tmp_path / "runs")
    best = json.loads((out / "rules" / "rules.json").read_text())["best_rule"]
    main = json.loads((out / "scores.json").read_text())["rules"]["main"]
    assert best["L.all"] == "prior" and best["U.all"] == "rule7"
    assert main["prior_L.all"]["L.all"] == 0.15 and main["rule7_L.all"]["L.all"] == 0.5
    # an empty text, with an entry under the key that it makes (A26, point 21 (b))
    out = made.make("best_rule_is_an_empty_text_with_an_entry", tmp_path / "runs")
    best = json.loads((out / "rules" / "rules.json").read_text())["best_rule"]
    main = json.loads((out / "scores.json").read_text())["rules"]["main"]
    assert best["L.all"] == "" and main["_L.all"]["L.all"] == main["rule7_L.all"]["L.all"]
    # a rule's word with a zero before its number, with an entry (SILENCES.md, 44)
    out = made.make("best_rule_with_a_leading_zero", tmp_path / "runs")
    best = json.loads((out / "rules" / "rules.json").read_text())["best_rule"]
    main = json.loads((out / "scores.json").read_text())["rules"]["main"]
    assert best["L.all"] == "rule07" and best["U.all"] == "rule7"
    assert main["rule07_L.all"]["L.all"] == main["rule7_L.all"]["L.all"] == 0.5
    # a rule's word with a line end after it, with an entry (A26, point 22 (a))
    out = made.make("best_rule_with_a_line_end", tmp_path / "runs")
    best = json.loads((out / "rules" / "rules.json").read_text())["best_rule"]
    main = json.loads((out / "scores.json").read_text())["rules"]["main"]
    assert best["L.capillary"] == "rule6\n" and best["L.all"] == "rule7"
    beside = main["rule6\n_L.capillary"]
    assert beside["L.capillary"] == main["rule6_L.capillary"]["L.capillary"] == 0.4
    assert (
        "_L.all"
        not in json.loads(
            (made.make("all_pass", tmp_path / "runs") / "scores.json").read_text()
        )["rules"]["main"]
    )
    out = made.make("five_seeds_asked_three_d_i", tmp_path / "runs")
    first = set(json.loads((out / "scores.json").read_text())["runs"])
    later = set(json.loads((out / "scores_step_11.json").read_text())["runs"])
    assert {"N_s0", "R_s1", "R_s2"} <= first and not {"N_s1", "N_s2"} & first
    assert later == {"R_s3", "R_s4", "N_s3", "N_s4"}
    out = made.make("cut_written_as_3.0", tmp_path / "runs")
    assert '"cut": 3.0' in (out / "test_eyes_begun.json").read_text()
    out = made.make("cut_written_as_true", tmp_path / "runs")
    assert json.loads((out / "test_eyes_begun.json").read_text())["cut"] is True
    out = made.make("2D-P_not_trained_out_without_runs_of_4000", tmp_path / "runs")
    first = set(json.loads((out / "scores.json").read_text())["runs"])
    assert {"2D-P_s0", "2D-P_s1", "2D-P_s2"} <= first
    assert not [run for run in first if run.startswith("2D-P") and run.endswith("_4000")]
    twin = json.loads((out / "2D-P_s0_4000" / "record.json").read_text())
    assert "test" not in twin and "fixed_windows_lumen_loss" in twin
    words = json.loads((out / "trained_out.json").read_text())
    assert words["at_2000"]["2D-P"]["word"] == "not trained out"
    assert words["at_4000"]["2D-P"]["word"] == "not checked"
    out = made.make("no_rules_json_and_H_without_twin", tmp_path / "runs")
    assert not (out / "rules" / "rules.json").exists()
    words = json.loads((out / "trained_out.json").read_text())
    assert words["at_2000"]["H"]["word"] == "not checked"
    assert not (out / "H_s0_4000").exists()


def test_a_case_can_plant_what_point_24_of_a26_speaks_of(tmp_path: Path) -> None:
    """The name of a best rule is one of seven words (COORDINATOR.md, A26, point 24 (a)):
    a record that the queue can write, in which the search chose four other rules of the
    seven, and four records that it cannot write, each with a word that is none of them."""
    out = made.make("best_rules_are_four_other_rules", tmp_path / "runs")
    record = json.loads((out / "rules" / "rules.json").read_text())
    chosen = {
        "L.all": "rule1",
        "L.capillary": "rule2",
        "U.all": "rule4",
        "U.capillary": "rule5",
    }
    # as the harness chooses: the highest score in the search (rules.best_rule)
    assert record["best_rule"] == chosen == rules.best_rule(record["rules"])
    main = json.loads((out / "scores.json").read_text())["rules"]["main"]
    planted = {"L.all": 0.6, "L.capillary": 0.39, "U.all": 0.31, "U.capillary": 0.24}
    for number, rule in chosen.items():
        assert main[f"{rule}_{number}"][number] == planted[number], number
    assert set(main) == set(
        json.loads((made.make("all_pass", tmp_path / "base") / "scores.json").read_text())[
            "rules"
        ]["main"]
    )
    seven = [f"rule{rule}" for rule in rules.RULES]
    assert seven == ["rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7"]
    named = {
        word
        for case in CASES.values()
        for word in case.get("best_rule_in_the_search", {}).values()
    }
    assert named | set(made.BEST_RULE.values()) == set(seven)
    for case, number, word, like in (
        ("best_rule_is_rule8", "L.all", "rule8", "rule7"),
        ("best_rule_is_rule10", "U.capillary", "rule10", "rule3"),
        ("best_rule_is_rule0", "U.all", "rule0", "rule7"),
        ("best_rule_with_a_blank_before", "L.capillary", " rule6", "rule6"),
    ):
        out = made.make(case, tmp_path / "runs")
        best = json.loads((out / "rules" / "rules.json").read_text())["best_rule"]
        main = json.loads((out / "scores.json").read_text())["rules"]["main"]
        assert best[number] == word and word not in seven, case
        assert main[f"{word}_{number}"][number] == main[f"{like}_{number}"][number], case
        others = {n: b for n, b in best.items() if n != number}
        assert others == {n: b for n, b in made.BEST_RULE.items() if n != number}, case


def test_an_arm_of_no_row_that_is_not_trained_out_is_trained_again_by_itself(
    tmp_path: Path,
) -> None:
    """2D-P enters no reading: late, it is trained again alone (A26, point 9)."""
    assert run_queue.trained_again({"2D-P"}, run_queue.ORDER_3D + places.ARMS_2D) == ["2D-P"]
    out = made.make("2D-P_not_trained_out_at_4000", tmp_path / "runs")
    words = json.loads((out / "trained_out.json").read_text())
    assert words["at_2000"]["2D-P"]["word"] == "not trained out"
    assert {arm: entry["word"] for arm, entry in words["at_4000"].items()} == {
        "2D-P": "not trained out"
    }
    held = json.loads((out / "scores.json").read_text())["runs"]
    assert {"2D-P_s0", "2D-P_s0_4000", "2D-P_s2_4000"} <= set(
        held
    ) and "R_s0_4000" not in held
    pictures = held["2D-P_s1_4000"]["own"]["per_volume"]
    assert "picture_field6008_q1.npz" in pictures


def test_the_sentences_of_a26_stand_in_the_format_as_the_amendment_spells_them() -> None:
    text = (HERE / "FORMAT.md").read_text()
    for name in (
        "S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds",
        "S4-K.wiring.words_by_the_gate",
        "S5.on_about_32_vessels_of_two_eyes",
        "U.what_it_is_made_of_and_the_share_of_each_band",
        "S2.rules_were_set_in_the_held_family",
        "S3.X_less_Z_counts.X_was_taught_a_hard_physics",
        "2D-P_is_not_trained_out",
    ):
        assert text.count(f"| `{name}` |") == 1, name
    assert "seeds_3_and_4_cannot_be_trained_at_the_steps_of_the_row" not in text
    # the form of point 22 (a), whose place point 24 (a) takes
    assert "any other word than `rule` and digits names no best rule" not in text
    for sentence in (
        "scores.json does not stand or holds no runs",
        "test_eyes_begun.json does not stand or its cut is no number from 0 to 6",
        "a record has a form that the harness does not write",
    ):
        assert f"`{sentence}`" in text, sentence
    assert '{"place": "within_ends+within_size", "word": "fail"}' in text
    silences = (HERE / "SILENCES.md").read_text()
    for number in range(1, 51):
        assert f"\n{number}. **" in silences, number
    # points 22 to 24 of A26 decided places 42 to 47; 48 to 50 are not decided by it and
    # are for the report (point 24 (d))
    assert silences.count("NOT DECIDED BY A26") == 3
    # points 17, 19 and 20 of A26
    assert "or with `_4000` where the arm's three seeds" not in text
    for words in (
        "One arm may have runs of both",
        "under `rules` -> `main` or no number",
        "without a point and without an exponent",
        "its runs of 2,000 steps are not read in their place",
        "it has the two keys and no word of the guard",
        "ends with an error",
        # point 21 (b) of A26, and the place that it does not decide (SILENCES.md, 42)
        "An empty text names no rule",
        "neither does a word that is no rule's",
        # what a helper that cannot be loaded covers (SILENCES.md, 43)
        "gives no function of that name",
        # points 22 and 23 of A26
        "a truth value, a text, and an entry that is no object",
        "once loaded, fails in a call",
        # point 24 of A26: seven words; a def of the helper's file; the helper's exit code
        "its name is one of the seven words",
        "spelled exactly so",
        "with anything before or after it",
        "only if it is a function of Python defined in that file (a `def`)",
        "with the exit code that the helper gave, 0 among them",
    ):
        assert words in text, words
