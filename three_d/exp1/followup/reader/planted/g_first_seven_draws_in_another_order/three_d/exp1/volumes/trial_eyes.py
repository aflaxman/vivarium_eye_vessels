"""Which eyes the scripts of the volume maker may open.

The test eyes of the experiment are read by one command only, the last step of the
training queue (the coordinator's amendment A14). No script, test, timing or check of
this folder opens them: ``prefix_of`` refuses them by their number.
"""

from __future__ import annotations

from pathlib import Path

NETWORKS = Path(__file__).resolve().parents[3] / "octa" / "round3" / "combined" / "networks"
TEST_EYES = (6007, 6008)


def prefix_of(number: int) -> Path:
    """The prefix of the network files of a prototype eye (3 mm at the fovea).
    ``ValueError`` for a test eye."""
    if int(number) in TEST_EYES:
        raise ValueError(
            f"Eye {number} is a test eye: no trial, test, timing or check reads it "
            "(amendment A14). Use the eyes 6001 to 6006."
        )
    return NETWORKS / f"eye{int(number)}_3mm_fovea"
