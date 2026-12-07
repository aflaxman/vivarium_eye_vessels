"""A test that is NOT in the copy of the mend: tried beside its test file in a copy of my
own. Once an arm was trained again, ``trained_out.json`` also holds the words at 4,000
steps; no test of ``test_step_11_at_the_steps_of_the_row.py`` writes such a file."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import run_queue
from test_step_11_at_the_steps_of_the_row import (
    ARMS,
    LATE,
    ROWS,
    read_at_steps,
    runs_the_reading_reads,
    trainings,
    words,
)


def test_the_words_at_4000_steps_change_no_step_of_a_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # the file as the queue leaves it: at_4000 names the arms that were trained again
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    path = tmp_path / "trained_out.json"
    seen = set()
    for late in LATE:
        again = run_queue.trained_again(set(late), ARMS)
        for word in ("trained out", "not trained out", "not checked"):
            words(tmp_path, late)
            held = json.loads(path.read_text())
            held["at_4000"] = {arm: {"word": word} for arm in again}
            path.write_text(json.dumps(held))
            for row in ROWS:
                case = (late, word, row)
                assert run_queue.steps_of_the_row(row) == read_at_steps(row, late), case
                listed = trainings(run_queue.plan_step_11([row]))
                assert listed == runs_the_reading_reads([row], late), case
                seen.add((bool(set(ROWS[row]) & set(again)), read_at_steps(row, late)))
    # a row one of whose arms was trained again for another row is read at 2,000 steps
    assert seen == {(False, 2000), (True, 2000), (True, 4000)}
    # an arm that is not checked at 2,000 steps and not trained out at 4,000
    for arm in ("N", "Z", "X", "2D-V"):
        words(tmp_path, (), **{arm: "not checked"})
        held = json.loads(path.read_text())
        held["at_4000"] = {arm: {"word": "not trained out"}}
        path.write_text(json.dumps(held))
        for row in ROWS:
            assert run_queue.steps_of_the_row(row) == 2000, (arm, row)
            assert trainings(run_queue.plan_step_11([row])) == runs_the_reading_reads(
                [row], ()
            )
