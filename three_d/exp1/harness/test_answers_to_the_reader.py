"""Tests of what was mended after a reader who built neither the maker nor the harness
held both against addendum 1: no cut by hand and no late budget (amendment A19, point
5), the coordinator's file against the addenda in force (A12, point 3), a check that
reads no pair, the tests with PyTorch as a step of the gate, the reads of a test eye that
the record of processes cannot hold, and what the gate prints from the maker."""

from __future__ import annotations

import inspect
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

import gate
import make_cache
import places
import printed_by_the_maker as printed
import run_queue
from test_harness import rows_as_the_addendum_asks


@pytest.fixture()
def queue(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A runs directory and a place for the budget file of their own."""
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path / "runs"))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "budget.txt")
    return tmp_path


# ----------------------------------------------------------------------------
# no cut by hand, no late budget (amendment A19, point 5)
# ----------------------------------------------------------------------------
def test_no_cut_is_taken_by_hand(queue: Path) -> None:
    assert list(inspect.signature(run_queue.decided_cut).parameters) == ["write"]
    for script in ("run_queue.py", "progress.py"):
        done = subprocess.run(
            [sys.executable, "-B", script, "--cut", "3", "--list"],
            cwd=places.HARNESS,
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert done.returncode == 2 and "unrecognized arguments" in done.stderr, script
    assert "--cut" not in (places.HARNESS / "start_queue.sh").read_text().replace(
        "no option that cuts", ""
    )
    # a record of cuts that somebody wrote by hand cuts nothing where no budget stood
    run_queue.write_first_start()
    (queue / "runs" / "cut.json").write_text(json.dumps({"cut": 3}))
    assert run_queue.decided_cut() == 0


def test_the_first_start_writes_whether_a_budget_stood_and_its_number(queue: Path) -> None:
    assert run_queue.first_start() is None and run_queue.budget_refusal() is None
    start = run_queue.write_first_start()
    assert start["budget_stood"] is False and start["budget_hours"] is None
    assert json.loads((queue / "runs" / run_queue.FIRST_START).read_text()) == start
    # a second start changes nothing of it
    assert run_queue.write_first_start() == start


def test_the_first_start_with_a_budget_holds_its_hours(queue: Path) -> None:
    (queue / "budget.txt").write_text("30 hours, written before the queue\n")
    start = run_queue.write_first_start()
    assert start["budget_stood"] is True and start["budget_hours"] == 30.0
    assert run_queue.budget_refusal() is None and run_queue.decided_cut() == 0


def test_a_budget_that_appears_after_the_first_start_is_refused_and_cuts_nothing(
    queue: Path,
) -> None:
    run_queue.write_first_start()
    assert run_queue.decided_cut() == 0
    (queue / "budget.txt").write_text("0.01\n")
    assert run_queue.decided_cut() == 0
    assert not (queue / "runs" / "cut.json").exists()
    assert "appeared after" in (run_queue.budget_refusal() or "")
    (queue / "budget.txt").unlink()
    assert run_queue.budget_refusal() is None


def test_a_budget_that_changes_or_goes_after_the_first_start_is_refused(queue: Path) -> None:
    (queue / "budget.txt").write_text("100000\n")
    run_queue.write_first_start()
    assert run_queue.decided_cut() == 0 and run_queue.budget_refusal() is None
    (queue / "budget.txt").write_text("0.01\n")
    assert "was changed after" in (run_queue.budget_refusal() or "")
    # the hours of the first start hold: nothing is cut by the new number
    assert run_queue.decided_cut() == 0
    (queue / "budget.txt").unlink()
    assert "went after" in (run_queue.budget_refusal() or "")
    (queue / "budget.txt").write_text("100000\n")
    assert run_queue.budget_refusal() is None


def test_a_budget_that_is_no_number_starts_no_queue(queue: Path) -> None:
    (queue / "budget.txt").write_text("many hours\n")
    with pytest.raises(ValueError, match="number of hours"):
        run_queue.write_first_start()
    assert run_queue.first_start() is None


def test_the_queue_stops_before_a_job_when_the_budget_is_not_as_at_its_first_start(
    queue: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_queue.write_first_start()
    (queue / "budget.txt").write_text("0.01\n")
    started = []
    monkeypatch.setattr(run_queue, "run_job", lambda *a, **k: started.append(a) or 0)
    monkeypatch.setattr(sys, "argv", ["run_queue.py", "--trial"])
    assert run_queue.main() == 4
    assert not started
    log = (queue / "runs" / "queue.log").read_text()
    assert "queue stopped: harness/budget.txt appeared after" in log
    assert "no harness/budget.txt stood: nothing is cut" in log


# ----------------------------------------------------------------------------
# the coordinator's file names the addenda in force (amendment A12, point 3)
# ----------------------------------------------------------------------------
@pytest.fixture()
def ready(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "READY_FOR_THE_CACHE.md"
    monkeypatch.setattr(places, "READY", path)
    return path


def test_the_ready_file_names_exactly_the_addenda_in_force(ready: Path) -> None:
    # amendment A20, point 1: the addenda with digest files, each with its digest, and
    # the digest of the protocol
    in_force = places.addenda_in_force()
    assert [entry["file"] for entry in in_force] == ["addendum_1.md", "addendum_2.md"]
    assert "does not exist" in (places.ready_refusal() or "")
    lines = [f"- {entry['file']}, SHA-256 {entry['sha256']}" for entry in in_force]
    head = f"The protocol: {places.PROTOCOL_SHA256}\nIn force:\n"
    ready.write_text(head + "\n".join(lines) + "\n")
    assert places.ready_refusal() is None
    named = places.ready_names()
    assert named is not None and named["addenda"] == [1, 2]
    assert named["digests_beside_an_addendum"] == sorted(e["sha256"] for e in in_force)
    # the maker as it stands may be named beside them
    maker = places.maker_digest()
    ready.write_text(head + "\n".join(lines) + f"\nThe maker: {maker['maker_sha256']}\n")
    assert places.ready_refusal() is None
    # without the digest of the protocol
    ready.write_text("In force:\n" + "\n".join(lines) + "\n")
    assert "does not name the protocol" in (places.ready_refusal() or "")
    # the name of an addendum without the digest of its text: each of the two in turn
    ready.write_text(head + lines[1] + "\n- addendum_1.md\n")
    assert "does not name ['addendum_1.md']" in (places.ready_refusal() or "")
    ready.write_text(head + lines[0] + "\n- addendum_2.md\n")
    assert "does not name ['addendum_2.md']" in (places.ready_refusal() or "")
    # the first addendum alone, as the file would have said before the second was fixed
    ready.write_text(head + lines[0] + "\n")
    assert "does not name ['addendum_2.md']" in (places.ready_refusal() or "")
    # another text under the same name
    ready.write_text(head + lines[1] + "\n- addendum_1.md, SHA-256 " + "0" * 64 + "\n")
    assert "does not name ['addendum_1.md']" in (places.ready_refusal() or "")
    # one addendum more than has a digest file, by its name
    ready.write_text(head + "\n".join(lines) + "\n- addendum 3, to come\n")
    assert "names addendum [3]" in (places.ready_refusal() or "")
    # a digest more, wherever it stands: of another text, of another maker, of any file
    ready.write_text(
        head + "\n".join(lines + [lines[0].replace(in_force[0]["sha256"], "2" * 64)])
    )
    assert "names the digest ['222222222222...']" in (places.ready_refusal() or "")
    ready.write_text(head + "\n".join(lines) + "\nThe gate's file: " + "4" * 64 + "\n")
    assert "names the digest ['444444444444...']" in (places.ready_refusal() or "")


def named_as_a20_asks() -> str:
    """A coordinator's file as amendment A20 asks it: the protocol and every addendum
    with a digest file, each with its digest."""
    lines = [f"protocol.md {places.PROTOCOL_SHA256}\n"]
    lines += [f"{entry['file']} {entry['sha256']}\n" for entry in places.addenda_in_force()]
    return "".join(lines)


def test_the_ready_file_is_held_against_the_makers_table(
    ready: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ready.write_text(named_as_a20_asks())
    assert places.ready_refusal() is None
    table = json.loads((places.VOLUMES_CODE / "families.json").read_text())
    code = (places.VOLUMES_CODE / "volumes.py").read_bytes()
    maker = tmp_path / "volumes"
    maker.mkdir()
    (maker / "volumes.py").write_bytes(code)
    monkeypatch.setattr(places, "VOLUMES_CODE", maker)
    assert [entry["name"] for entry in table["addenda_in_force"]] == [
        "addendum_1",
        "addendum_2",
    ]
    more = table["addenda_in_force"] + [{"name": "addendum_3", "sha256": "3" * 64}]
    (maker / "families.json").write_text(json.dumps({**table, "addenda_in_force": more}))
    assert "table of the volume maker names an addendum" in (places.ready_refusal() or "")
    (maker / "families.json").write_text(json.dumps({**table, "addenda_in_force": []}))
    assert "table of the volume maker does not name" in (places.ready_refusal() or "")
    # the table as it stood before addendum 2 was fixed: its first entry alone
    first = table["addenda_in_force"][:1]
    (maker / "families.json").write_text(json.dumps({**table, "addenda_in_force": first}))
    assert "does not name ['addendum_2.md']" in (places.ready_refusal() or "")


def test_the_gate_and_the_cache_maker_read_what_the_ready_file_names(
    ready: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture,
) -> None:
    # absent: the gate on a few volumes passes its first step, and no whole cache is made
    found = gate.step_protocol()
    assert found["passes"] and found["ready_for_the_cache_is_refused_because"] is None
    monkeypatch.setattr(sys, "argv", ["make_cache.py", "--root", str(tmp_path / "cache")])
    assert make_cache.main() == 2
    assert "does not exist" in capsys.readouterr().out
    # there, and naming another set of addenda than the digest files
    second = places.addenda_in_force()[1]
    ready.write_text(
        f"protocol.md {places.PROTOCOL_SHA256}\naddendum_1.md " + "0" * 64 + "\n"
        f"{second['file']} {second['sha256']}\n"
    )
    found = gate.step_protocol()
    assert not found["passes"]
    assert "does not name" in found["ready_for_the_cache_is_refused_because"]
    assert make_cache.main() == 2
    assert "does not name ['addendum_1.md']" in capsys.readouterr().out
    assert not (tmp_path / "cache").exists()
    # there, and naming the protocol and the addenda in force
    ready.write_text(named_as_a20_asks())
    found = gate.step_protocol()
    assert found["passes"] and found["ready_for_the_cache_names"]["addenda"] == [1, 2]


# ----------------------------------------------------------------------------
# a check that reads no pair passes unread
# ----------------------------------------------------------------------------
def test_a_formed_family_whose_check_reads_no_pair_does_not_pass_the_gate() -> None:
    rows = rows_as_the_addendum_asks()
    found = gate.verdict_of_the_checks(rows)
    assert found["passes"] and found["fixed_random_held_read_a_pair_in_every_scan"]
    assert found["pairs_of_samples_read_by_family"]["held"]["C2b"] == [13] * 6
    for family, check, key in (
        ("fixed", "C1", "pairs_read"),
        ("random", "C2", "pairs_of_neighbours_read"),
        ("held", "C2", "pairs_three_apart_read"),
    ):
        again = json.loads(json.dumps(rows))
        one = next(row for row in again if row["family"] == family and row["q"] == 4)
        one["checks"][check][key] = 0
        found = gate.verdict_of_the_checks(again)
        assert not found["passes"] and found["fixed_random_held_pass_C1_to_C4"]
        assert not found["fixed_random_held_read_a_pair_in_every_scan"]
    # a row that does not say how many pairs it read has read none
    again = json.loads(json.dumps(rows))
    del next(row for row in again if row["family"] == "random")["checks"]
    assert not gate.verdict_of_the_checks(again)["passes"]
    # the scans without tails have no tail to read, and the stack as built is not asked
    again = json.loads(json.dumps(rows))
    for row in again:
        if row["family"] in ("random_notail", "as_built"):
            row["checks"]["C1"]["pairs_read"] = 0
    assert gate.verdict_of_the_checks(again)["passes"]


def test_the_makers_rows_of_eye_6006_say_how_many_pairs_each_check_read() -> None:
    made = places.VOLUMES_CODE / "numbers_addendum_1" / "checks_eye_6006_q0_to_q5.json"
    if not made.exists():
        pytest.skip("the maker's rows of eye 6006 are not there")
    found = gate.verdict_of_the_checks(json.loads(made.read_text()))
    assert found["fixed_random_held_read_a_pair_in_every_scan"]
    for family in gate.FORMED:
        counts = found["pairs_of_samples_read_by_family"][family]
        assert all(min(counts[name]) >= 1 for name in ("C1", "C2a", "C2b"))


# ----------------------------------------------------------------------------
# the tests with PyTorch are a step of the gate
# ----------------------------------------------------------------------------
def test_the_gate_runs_the_tests_with_pytorch() -> None:
    assert '"2b the tests with PyTorch", step_torch_tests' in inspect.getsource(gate.main)
    good = "passed  test_a (0.1 s)\npassed  test_b (2.0 s)\n2 passed, 0 failed, 0 skipped\n"
    found = gate.torch_tests_verdict(0, good)
    assert found["passes"] and found["passed"] == 2 and not found["failed_tests"]
    bad = "passed  test_a (0.1 s)\nFAILED  test_the_kind\nTraceback\n"
    bad += "1 passed, 1 failed, 0 skipped\n"
    found = gate.torch_tests_verdict(1, bad)
    assert not found["passes"] and found["failed_tests"] == ["test_the_kind"]
    # a run in which nothing ran, or that ended badly, is no pass
    assert not gate.torch_tests_verdict(0, "0 passed, 0 failed, 12 skipped\n")["passes"]
    assert not gate.torch_tests_verdict(1, "12 passed, 0 failed, 0 skipped\n")["passes"]
    assert not gate.torch_tests_verdict(0, "")["passes"]


# ----------------------------------------------------------------------------
# the reads of a test eye that the record of processes cannot hold
# ----------------------------------------------------------------------------
def test_the_gate_names_the_reads_of_a_test_eye_that_its_record_cannot_hold() -> None:
    found = gate.step_reads_of_a_test_eye()
    assert "PyTorch" in found["what_this_step_reads"]
    known = found["known_reads_that_the_record_cannot_hold"]
    assert [read["shown_in"] for read in known] == [
        "volumes/as_built_c3_eight_eyes_q0.log",
        "harness/make_cache_few.log",
        "protocol/addendum_work/attack/noise_rule_attack.py",
    ]
    for read in known:
        if not (places.EXP / read["shown_in"]).exists():
            pytest.skip(f"{read['shown_in']} is not beside this copy")
        assert read["the_lines_name_a_test_eye"] is True, read["shown_in"]
        # where a read shows is named; nothing of the lines themselves is taken
        assert set(read) == {"when", "what", "shown_in", "lines", "the_lines_name_a_test_eye"}
    # they are listed and are no fault of the step: the record holds no other read
    assert found["passes"] == (not found["faults"])


# ----------------------------------------------------------------------------
# what the gate prints from the maker
# ----------------------------------------------------------------------------
def test_strong_signal_on_planted_voxels() -> None:
    strongest = np.array([[[0.49, 0.5], [0.9, 0.0]]], dtype=np.float32)
    klass = np.array([[[1, 0], [2, 1]]], dtype=np.uint8)
    assert printed.strong_signal(strongest, klass) == {
        "voxels_with_half_of_free_flow_or_more": 2,
        "of_them_class_voxels": 1,
        "class_voxels": 3,
    }


def test_the_count_of_eye_6006_is_the_count_of_the_protocols_section_3_3() -> None:
    counted = places.EXP / "protocol" / "answer" / "counts_eye6006.json"
    truth = places.truth_path(places.EYE_THRESHOLD)
    prefix = places.network_prefix(places.EYE_THRESHOLD)
    if not counted.exists() or not truth.exists() or not Path(str(prefix) + ".json").exists():
        pytest.skip("the count of the protocol, the truth or the network is not there")
    by_the_protocol = json.loads(counted.read_text())["signal_of_half_free_flow_or_more"]
    eye = printed.volumes.open_eye(prefix, places.EYE_THRESHOLD)
    with np.load(truth, allow_pickle=False) as held:
        klass = held["klass"]
    found = printed.strong_signal(printed.strongest_cell_signal(eye), klass)
    assert found["voxels_with_half_of_free_flow_or_more"] == by_the_protocol["voxels"]
    assert found["of_them_class_voxels"] == by_the_protocol["in_class"]


def test_the_numbers_of_the_scans_without_the_test_eyes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked = []
    drawn = printed.volumes.scan_numbers

    def noted(field: int, q: int, family: str) -> dict:
        asked.append(field)
        return drawn(field, q, family)

    monkeypatch.setattr(printed.volumes, "scan_numbers", noted)
    found = printed.drawn_numbers(with_test_eyes=False)
    assert not set(asked) & set(places.EYES_TEST)
    # the 222 scans less the 24 of the test eyes
    assert found["scans"] == len(found["rows"]) == 198
    assert found["scans_of_the_test_eyes_left_to_the_gate_on_the_whole_cache"] == 24
    assert {row["family"] for row in found["rows"]} == set(places.CACHE_FAMILIES)
    one = next(
        row
        for row in found["rows"]
        if (row["family"], row["field"], row["q"]) == ("random", 6006, 0)
    )
    assert one["instrument_seed"] == 600600 and one["generator_seed"] == [6006, 0, 2]
    assert one["G_um"] == round(drawn(6006, 0, "random")["G_um"], 4)
    fixed = next(row for row in found["rows"] if row["family"] == "fixed")
    assert (fixed["G_um"], fixed["D_um"], fixed["noise_r"]) == (12.8, 930.0, 0.6)
    longest = found["the_scans_with_the_longest_grain"]
    assert len(longest) == 10
    assert longest[0]["G_um"] == max(row["G_um"] or 0.0 for row in found["rows"])
    with pytest.raises(ValueError, match="test eye"):
        printed.not_a_test_eye(6008)


def test_the_numbers_of_all_222_scans_open_no_file_of_an_eye(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # amendment A20, point 4: on the whole cache the gate prints the drawn numbers of all
    # 222 scans. Here the draw itself is made up, so that no number of a scan of a test
    # eye is drawn in a test; what is held is that every scan is asked and nothing opened.
    asked, opened = [], []

    def made_up(field: int, q: int, family: str) -> dict:
        asked.append((field, q, family))
        return {"instrument_seed": 100 * field + q, "generator_seed": [field, q, 0]}

    monkeypatch.setattr(printed.volumes, "scan_numbers", made_up)
    monkeypatch.setattr(printed.volumes, "open_eye", lambda *a, **k: opened.append(a))
    found = printed.drawn_numbers(with_test_eyes=True)
    assert found["scans"] == len(asked) == 222 and not opened
    assert found["scans_of_the_test_eyes_left_to_the_gate_on_the_whole_cache"] == 0
    assert sum(field in places.EYES_TEST for field, _, _ in asked) == 24
    # a cache of a few volumes says so itself, and the test eyes are then left out
    assert printed.few_volumes_only(places.HARNESS / "cache_few") is True
    assert printed.few_volumes_only(places.HARNESS / "no_such_cache") is False


def planted_row(**changed: object) -> dict:
    row = {
        "field": 6001,
        "family": "random",
        "q": 0,
        "instrument_seed": 600100,
        "passes": {"C1": True, "C2": True, "C3": True, "C4": True},
        "passes_by_part": dict.fromkeys(("C2a", "C2b", "C2c", "C3i", "C3ii"), True),
        "C1": 0.60,
        "C2a": 0.50,
        "C2b": 0.10,
        "C2c": [["inner", 1.02, 1.01], ["outer", 0.96, 0.99]],
        "C2c_asked": True,
        "C3i": [0.40, 0.12],
        "C3ii": 0.0,
        "C4_dice_on_the_tail_label": 0.15,
        "C4_lift": 0.001,
    }
    row.update(changed)
    return row


def test_the_least_room_of_each_bound_and_the_scans_outside_one() -> None:
    rows = [
        planted_row(),
        planted_row(field=6005, q=4, C1=0.9317),
        # a tube field whose outer zone reads 0.8975 of the chain's mean: outside (c)
        planted_row(
            field=7001,
            q=1,
            instrument_seed=700101,
            C2c=[["inner", 0.9865, 0.9964], ["outer", 0.8975, 0.993]],
            passes={"C1": True, "C2": False, "C3": True, "C4": True},
            passes_by_part={
                "C2a": True,
                "C2b": True,
                "C2c": False,
                "C3i": True,
                "C3ii": True,
            },
        ),
        # another law of the noise: (c) is far off and is not asked; no tail: C1 unread
        planted_row(
            field=6004,
            family="held",
            C2c=[["inner", 0.73, 0.9], ["outer", 0.68, 0.9]],
            C2c_asked=False,
            C1=None,
        ),
    ]
    room = printed.least_room(rows)
    assert room["C1"] == {"room": 0.0183, "scan": [6005, "random", 4], "scans_read": 3}
    assert room["C2a"]["room"] == 0.35 and room["C2b"]["room"] == 0.4
    assert room["C2c"] == {"room": -0.0025, "scan": [7001, "random", 1], "scans_read": 3}
    assert room["C3i"]["room"] == 0.28 and room["C3ii"]["room"] == 0.1
    assert room["C4_dice"]["room"] == 0.35 and room["C4_lift"]["room"] == 0.049
    assert printed.outside_a_bound(rows) == [
        {
            "scan": [7001, "random", 1],
            "instrument_seed": 700101,
            "checks": ["C2"],
            "parts": ["C2c"],
        }
    ]
    assert printed.least_room([])["C1"] is None


def test_the_checks_are_printed_for_the_training_scans_and_asked_of_the_gates_only() -> None:
    root = places.cache_root()
    scans = printed.scans_printed(root)
    if not scans:
        pytest.skip("the cache holds no scan of a training eye or of a tube field")
    fields = {field for field, _, _ in scans}
    assert fields <= set(places.EYES_TRAIN) | set(places.TUBES_TRAIN) | {
        places.TUBE_THRESHOLD
    }
    assert {family for _, family, _ in scans} <= {"fixed", "random", "held"}
    assert any(places.is_tube_field(field) for field in fields)
    # no test eye and not the gate's own eye, whose scans the verdict reads
    assert not fields & (set(places.EYES_TEST) | {places.EYE_THRESHOLD})
    assert not set(printed.fields_with_truth(root)) & set(places.EYES_TEST)
    # the gate's verdict reads the rows of its own eye: a tube field is printed beside
    assert "printed_by_the_maker" in inspect.getsource(gate.step_printed)
    assert "by_the_maker" not in inspect.getsource(gate.verdict_of_the_checks)
