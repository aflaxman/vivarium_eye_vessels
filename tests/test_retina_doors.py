"""The door of a rule (``retina/doors.py``), on a rule that is made up here.

The module says of a frozen record of numbers what every one of them may be, and refuses a
number that is not that by its name. The two rules that stand behind such a door are held to
what their numbers may be where they are (``test_retina_side_trees.py``,
``test_retina_lines.py``); here are held the kinds of a number that a door knows, the words
in which it refuses, and that a rule comes out of it as numbers of Python.
"""

import ast
import dataclasses
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from vivarium_eye_vessels.retina import doors


@dataclasses.dataclass(frozen=True)
class Rule:
    """A rule with a number of every kind that a door knows."""

    rounds: int = 3  # a whole number from 0 to 5
    step: float = 0.5  # above 0
    level: float = 0.0  # of any sign
    share: float = 0.25  # from 0 to 1
    long: float = 2.0  # 0 or more
    between: tuple[float, float] = (1.0, 2.0)  # two numbers above 0 that do not fall
    near: tuple[float, float] = (0.2, 0.4)  # and two that have bounds as well


DOOR = doors.Door(
    of="a made-up thing",
    whole={"rounds": (0, 5)},
    above_0=("step",),
    any_sign=("level",),
    within={
        "share": (0.0, 1.0, "a share from 0 to 1"),
        "near": (0.1, 3.0, "two lengths from 0.1 to 3 mm"),
    },
)
NO_NUMBER = ("1", None, True, [1.0], np.nan, np.inf, -np.inf, 10**400, -(10**400))


@pytest.fixture(autouse=True)
def numpy_raises() -> Any:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise."""
    with np.errstate(all="raise"):
        yield


@pytest.mark.parametrize(
    "value, number",
    (
        (2, 2.0),
        (0.1, 0.1),
        (np.int8(-3), -3.0),
        (np.float32(0.5), 0.5),
        (10**400, np.inf),
        (-(10**400), np.inf),
        ("2", np.inf),
        (True, np.inf),
        (np.bool_(True), np.inf),
        (None, np.inf),
        ([2.0], np.inf),
        (np.array([2.0]), np.inf),
    ),
)
def test_one_number_as_a_number_of_python_and_infinity_for_what_is_none(
    value: Any, number: float
) -> None:
    """A number of Python or of numpy, whole or not, as a 64-bit number of Python; and
    infinity, which no number of a rule may be, for text, a truth value, nothing, an array
    and a whole number beyond every 64-bit number."""
    found = doors.as_float(value)
    assert type(found) is float and found == number
    assert np.isnan(doors.as_float(np.nan))


@pytest.mark.parametrize(
    "name, values, what",
    (
        ("rounds", (-1, 6, 2.0, np.float64(2.0)), "a whole number from 0 to 5"),
        ("step", (0.0, -0.1, np.float32(0.0)), "above 0"),
        ("long", (-1e-9, -1), "0 or more"),
        ("share", (1.0001, 2), "a share from 0 to 1"),
        ("share", (-0.1,), "0 or more"),
        (
            "between",
            ((2.0, 1.0), (0.0, 1.0), (1.0, np.inf), (1.0,), (1.0, 2.0, 3.0), 1.0, "ab"),
            r"two finite numbers above 0, the first not above the second, like \(1.0, 2.0\)",
        ),
        (
            "near",
            ((0.4, 0.2), (0.0, 0.2)),
            r"two finite numbers above 0, the first not above the second, like \(0.2, 0.4\)",
        ),
        ("near", ((0.09, 0.2), (0.2, 3.1), (4.0, 5.0)), "two lengths from 0.1 to 3 mm"),
    ),
)
def test_a_number_that_cannot_be_what_it_is_is_refused_by_its_name(
    name: str, values: tuple[Any, ...], what: str
) -> None:
    """Every number is refused in one sentence: its name, whose rule it is of, what it is to
    be and what it is. What is no finite number is refused under every name."""
    for value in values:
        with pytest.raises(ValueError) as refused:
            DOOR.check(dataclasses.replace(Rule(), **{name: value}))
        assert refused.match(
            f"^Number '{name}' of the rule of a made-up thing is {what}; got "
        )
        assert str(refused.value).endswith(f"; got {value!r}.")
    for value in NO_NUMBER:
        with pytest.raises(ValueError, match=f"^Number '{name}' of the rule of a made-up"):
            DOOR.check(dataclasses.replace(Rule(), **{name: value}))
    refusal = DOOR.refused(name, "no smaller than another", 3)
    assert isinstance(refusal, ValueError) and str(refusal) == (
        f"Number '{name}' of the rule of a made-up thing is no smaller than another; got 3."
    )


def test_what_a_door_takes_comes_out_as_numbers_of_python() -> None:
    """Taken are the numbers at their bounds, also one below 0 where it may have any sign.
    What comes out is a rule of the same numbers as 64-bit numbers of Python, a whole number
    whole and a pair a tuple; the defaults where none is given; and nothing that is no rule
    of the kind that is asked."""
    at_the_bounds = Rule(rounds=0, level=-3.0, share=1.0, long=0.0, between=(1.0, 1.0))
    assert DOOR.check(at_the_bounds) is None
    assert DOOR.check(Rule(rounds=5, share=0.0, near=(0.1, 3.0))) is None
    of_numpy = Rule(
        rounds=np.int16(4),
        step=np.float32(0.1),
        level=1,
        share=np.float64(0.5),
        long=np.int8(3),
        between=np.array([1.5, 2.5], dtype=np.float32),
        near=[0.25, 0.5],
    )
    taken = DOOR.taken(of_numpy, Rule)
    assert taken == Rule(4, float(np.float32(0.1)), 1.0, 0.5, 3.0, (1.5, 2.5), (0.25, 0.5))
    kinds = [type(getattr(taken, entry.name)) for entry in dataclasses.fields(Rule)]
    assert kinds == [int, float, float, float, float, tuple, tuple]
    assert DOOR.taken(None, Rule) == Rule()
    for other in ({"step": 1.0}, 3, Rule):
        with pytest.raises(ValueError) as refused:
            DOOR.taken(other, Rule)
        assert str(refused.value) == (
            "The numbers of a made-up thing are a test_retina_doors.Rule, or None for the "
            f"defaults; got {type(other).__name__}."
        )


def test_the_module_of_the_doors_stands_on_nothing_of_the_package() -> None:
    """The module imports the standard library and numpy alone, and gives two names to
    others."""
    tree = ast.parse(Path(doors.__file__).read_text(encoding="utf-8"))
    imported = {
        alias.name if isinstance(node, ast.Import) else node.module
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert imported == {
        *("__future__", "math", "collections.abc", "dataclasses", "typing", "numpy")
    }
    public = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_")
    }
    assert public == {"Door", "as_float"}
