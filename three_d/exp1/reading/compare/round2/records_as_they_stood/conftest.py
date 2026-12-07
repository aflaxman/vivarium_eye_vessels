"""For the tests of the made-up records: the harness's modules are read, never changed,
and no bytecode is written beside them. ``evaluate.py`` loads PyTorch, which this Python
does not have: its text is read, and the one function that the tests need of it
(``threshold_sets``) is run from its text."""

from __future__ import annotations

import ast
import sys
import types
from pathlib import Path

sys.dont_write_bytecode = True
HARNESS = Path(__file__).resolve().parents[2] / "harness"
sys.path.insert(0, str(HARNESS))

import places  # noqa: E402

_text = (HARNESS / "evaluate.py").read_text()
_tree = ast.parse(_text)
_function = next(
    node
    for node in _tree.body
    if isinstance(node, ast.FunctionDef) and node.name == "threshold_sets"
)
_scope: dict = {"places": places}
exec(compile(ast.Module(body=[_function], type_ignores=[]), "evaluate.py", "exec"), _scope)
_module = types.ModuleType("evaluate_source")
_module.TEXT = _text
_module.THRESHOLD_SETS_OF_N = _scope["threshold_sets"]("N")
sys.modules["evaluate_source"] = _module


# The tests make their folders below the folder of the reading and nowhere else, and each
# made-up runs directory goes when its test has ended.
import shutil  # noqa: E402

import pytest  # noqa: E402

SCRATCH = Path(__file__).resolve().parents[1] / "scratch_of_the_tests"


def pytest_configure(config: pytest.Config) -> None:
    if not config.option.basetemp:
        config.option.basetemp = str(SCRATCH)


@pytest.fixture(autouse=True)
def made_up_folders_go(request: pytest.FixtureRequest):  # type: ignore[no-untyped-def]
    folder = (
        request.getfixturevalue("tmp_path") if "tmp_path" in request.fixturenames else None
    )
    yield
    if folder is not None:
        shutil.rmtree(folder, ignore_errors=True)


def pytest_sessionfinish(session: pytest.Session) -> None:
    shutil.rmtree(SCRATCH, ignore_errors=True)
