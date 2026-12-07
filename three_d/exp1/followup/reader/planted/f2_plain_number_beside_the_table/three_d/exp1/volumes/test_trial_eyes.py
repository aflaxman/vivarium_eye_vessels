"""No script of the volume maker opens a test eye (the coordinator's amendment A14)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

import trial_eyes

HERE = Path(__file__).resolve().parent


def test_the_test_eyes_are_refused_by_their_number() -> None:
    assert trial_eyes.TEST_EYES == (6007, 6008)
    for number in trial_eyes.TEST_EYES:
        with pytest.raises(ValueError, match="test eye"):
            trial_eyes.prefix_of(number)
    for number in (6001, 6002, 6003, 6004, 6005, 6006):
        assert trial_eyes.prefix_of(number).name == f"eye{number}_3mm_fovea"
    for name in ("run_checks.py", "corners.py", "as_built_c3.py", "tail_under_wide.py"):
        source = (HERE / name).read_text()
        assert "trial_eyes.prefix_of(" in source and "NETWORKS /" not in source, name


@pytest.mark.parametrize(
    "command",
    [
        ["measure.py", "eye6007_3mm_fovea", "fixed", "0"],
        ["run_checks.py", "OUT.json", "6008", "0", "fixed"],
        ["corners.py", "OUT.json", "6007", "0"],
    ],
)
def test_a_script_that_is_handed_a_test_eye_stops_before_it_opens_a_file(
    command: list[str], tmp_path: Path
) -> None:
    watched = (
        "import runpy, sys\n"
        "opened = []\n"
        "sys.addaudithook(lambda e, a: opened.append(str(a[0])) if e == 'open' else None)\n"
        "sys.argv = sys.argv[1:]\n"
        "try:\n"
        "    runpy.run_path(sys.argv[0], run_name='__main__')\n"
        "except ValueError as error:\n"
        "    print('REFUSED', error)\n"
        "print('OPENED', sum('6007' in p or '6008' in p for p in opened))\n"
    )
    done = subprocess.run(
        [sys.executable, "-B", "-c", watched, str(HERE / command[0])] + command[1:],
        capture_output=True,
        text=True,
        timeout=120,
        cwd=tmp_path,
        env=dict(os.environ, OMP_NUM_THREADS="2"),
    )
    assert done.returncode == 0, done.stderr[-1500:]
    assert "REFUSED" in done.stdout and "test eye" in done.stdout
    assert "OPENED 0" in done.stdout
    assert not list(tmp_path.iterdir())
