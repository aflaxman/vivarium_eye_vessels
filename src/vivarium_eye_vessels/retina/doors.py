"""The door of a rule: what every one of its numbers may be.

The side trees of an eye and the crowns of its deep bed are grown, that bed drains on ways and
is given lumens by what drains through it, and a capillary bed is laid in lines, by a *rule*:
a frozen record of numbers with their defaults
(:class:`~vivarium_eye_vessels.retina.side_trees.Rule`,
:class:`~vivarium_eye_vessels.retina.crowns.Rule`,
:class:`~vivarium_eye_vessels.retina.drains.Rule`,
:class:`~vivarium_eye_vessels.retina.downhill.Rule`,
:class:`~vivarium_eye_vessels.retina.lines.Rule`). A number with which nothing can be
grown is refused when the record is made, by its name. What the numbers of a rule may be one
by one stands in a :class:`Door`, a table beside the record, which is held to it here; what
two numbers are to each other is the module's own that has the rule, and it refuses them in
the same words (:meth:`Door.refused`).

The module knows nothing of vessels and imports nothing of the package.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field, fields
from typing import Any, TypeVar

import numpy as np

_Rule = TypeVar("_Rule")


def as_float(value: object) -> float:
    """One number of Python or of numpy as a 64-bit number of Python, and infinity for what
    is none: text, a truth value, a whole number beyond every 64-bit number."""
    is_number = isinstance(value, (int, float, np.integer, np.floating))
    if not is_number or isinstance(value, bool):
        return math.inf
    try:
        return float(value)
    except OverflowError:
        return math.inf


@dataclass(frozen=True)
class Door:
    """What the numbers of a rule may be, one by one.

    ``of`` says whose rule it is, as a refusal names it. ``whole`` are the whole numbers,
    each with the least and the greatest that it may be; ``above_0`` the numbers that are
    above 0; ``any_sign`` those that may be below 0, as no other may; and ``within`` those
    that have bounds: the least, the greatest and what that is called. A number whose
    default is a pair is a pair, two numbers above 0 of which the first is not above the
    second; its bounds are those of both.
    """

    of: str
    whole: Mapping[str, tuple[int, int]]
    above_0: tuple[str, ...]
    any_sign: tuple[str, ...] = ()
    within: Mapping[str, tuple[float, float, str]] = field(default_factory=dict)

    def refused(self, name: str, what: str, value: object) -> ValueError:
        """The refusal of a number: its name, what it is to be and what it is."""
        return ValueError(
            f"Number {name!r} of the rule of {self.of} is {what}; got {value!r}."
        )

    def check(self, rule: Any) -> None:
        """Refuse, by its name, the first number of a rule that cannot be what it is."""
        for entry in fields(rule):
            self._check_one(entry.name, getattr(rule, entry.name), entry.default)

    def _check_one(self, name: str, value: object, default: object) -> None:
        """Refuse one number by itself."""
        if name in self.whole:
            least, most = self.whole[name]
            whole = isinstance(value, (int, np.integer)) and not isinstance(value, bool)
            if not whole or not least <= value <= most:
                raise self.refused(name, f"a whole number from {least} to {most}", value)
            return
        if isinstance(default, tuple):
            listed = isinstance(value, (tuple, list, np.ndarray)) and len(value) == 2
            low, high = (as_float(one) for one in value) if listed else (math.inf, math.inf)
            if not 0.0 < low <= high < math.inf:
                raise self.refused(
                    name,
                    "two finite numbers above 0, the first not above the second, like "
                    f"{default!r}",
                    value,
                )
            if name in self.within:
                least, most, called = self.within[name]
                if not least <= low <= high <= most:
                    raise self.refused(name, called, value)
            return
        number = as_float(value)
        if not -math.inf < number < math.inf:
            raise self.refused(name, "one finite number", value)
        if name in self.above_0 and not number > 0.0:
            raise self.refused(name, "above 0", value)
        if name not in self.any_sign and number < 0.0:
            raise self.refused(name, "0 or more", value)
        if name in self.within:
            low, high, called = self.within[name]
            if not low <= number <= high:
                raise self.refused(name, called, value)

    def taken(self, rule: _Rule | None, kind: type[_Rule]) -> _Rule:
        """A rule as it is computed with: the defaults where None is given, and every number
        as one of Python. A number of numpy raises in the arithmetic of a door where numpy is
        set to raise, and one that has fewer digits would leave its few digits in what is
        computed with it. What is no rule of this ``kind`` is refused."""
        if rule is None:
            return kind()
        if not isinstance(rule, kind):
            raise ValueError(
                f"The numbers of {self.of} are a {kind.__module__.rpartition('.')[2]}."
                f"{kind.__name__}, or None for the defaults; got {type(rule).__name__}."
            )
        held: dict[str, Any] = {}
        for entry in fields(kind):
            value = getattr(rule, entry.name)
            if isinstance(entry.default, tuple):
                held[entry.name] = tuple(float(one) for one in value)
            else:
                held[entry.name] = (int if entry.name in self.whole else float)(value)
        return kind(**held)
