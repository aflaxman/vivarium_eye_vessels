"""Helpers of the report: read the result files, pick numbers by key path, format cells and
say which design is nearest to a target."""

from __future__ import annotations

import json
from typing import Any

import numpy as np

from paths import DESIGNS, EIGHT_EYES, WORK

FILES = {}


def data(name: str) -> dict:
    if name not in FILES:
        path = WORK / f"{name}.json"
        FILES[name] = json.loads(path.read_text()) if path.exists() else {}
    return FILES[name]


def pick(node: Any, *path: str) -> Any:
    for part in path:
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and isinstance(part, int) and part < len(node):
            node = node[part]
        else:
            return None
    return node


def one(name: str, design: str, *path: str) -> Any:
    return pick(data(name).get(design, {}), *path)


def eight(design: str, *path: str) -> tuple[float, float, int] | None:
    """Mean, SD and number of eyes of a number of many.json."""
    values = []
    for seed in EIGHT_EYES:
        v = pick(data("many").get(design, {}).get(str(seed), {}), *path)
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v is not None and np.isfinite(v):
            values.append(float(v))
    if not values:
        return None
    return float(np.mean(values)), float(np.std(values, ddof=1)) if len(values) > 1 else 0.0, len(values)


def eight_values(design: str, *path: str) -> list[float]:
    out = []
    for seed in EIGHT_EYES:
        v = pick(data("many").get(design, {}).get(str(seed), {}), *path)
        if isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v):
            out.append(float(v))
    return out


def num(v: Any, digits: int = 3) -> str:
    if v is None:
        return "n/a"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if not np.isfinite(v):
            return "n/a"
        if v == 0:
            return "0"
        if abs(v) >= 1000:
            return f"{v:,.0f}"
        if abs(v) >= 100:
            return f"{v:.0f}"
        return f"{v:.{digits}g}"
    return str(v)


def pm(stat: tuple[float, float, int] | None, digits: int = 3) -> str:
    if stat is None:
        return "n/a"
    m, s, n = stat
    return f"{num(m, digits)} ± {num(s, 2)}"


def mean_of(stat: tuple[float, float, int] | None) -> float | None:
    return None if stat is None else stat[0]


def distance(value: float | None, target: Any) -> float | None:
    """Relative distance of a value from a target (a number, or an interval as a pair)."""
    if value is None or target is None:
        return None
    if isinstance(target, (tuple, list)):
        lo, hi = float(target[0]), float(target[1])
        if lo <= value <= hi:
            return 0.0
        edge = lo if value < lo else hi
        return abs(value - edge) / max(abs(edge), 1e-12)
    target = float(target)
    if target == 0:
        return abs(value)
    return abs(value - target) / abs(target)


def nearest(values: dict[str, list[float | None]], targets: list[Any]) -> str:
    """The design whose numbers lie nearest to the targets (mean relative distance); a tie within
    2 points of relative distance names both."""
    scores = {}
    for design, nums in values.items():
        d = [distance(v, t) for v, t in zip(nums, targets)]
        if any(x is None for x in d) or not d:
            continue
        scores[design] = float(np.mean(d))
    if not scores:
        return "-"
    best = min(scores.values())
    names = [d for d in DESIGNS if d in scores and scores[d] <= best + 0.02]
    if len(names) == len(scores) and len(names) > 1:
        return "none stands out"
    return " and ".join(names)


class Table:
    def __init__(self) -> None:
        self.rows: list[dict] = []
        self.section = ""

    def head(self, title: str) -> None:
        self.section = title

    def add(self, quantity: str, target: str, cells: dict[str, str], near: str = "-", note: str = "", numbers: dict | None = None, target_numbers: Any = None) -> None:
        self.rows.append({"section": self.section, "quantity": quantity, "target": target, "mesh": cells.get("mesh", "n/a"), "units": cells.get("units", "n/a"), "growth": cells.get("growth", "n/a"), "nearest": near, "note": note, "numbers": numbers, "target_numbers": target_numbers})

    def auto(self, quantity: str, target: str, targets: list[Any], values: dict[str, list[float | None]], cells: dict[str, str] | None = None, digits: int = 3, note: str = "", sep: str = " / ") -> None:
        if cells is None:
            cells = {d: sep.join(num(v, digits) for v in values[d]) for d in values}
        self.add(quantity, target, cells, nearest(values, targets), note, numbers={d: values[d] for d in values}, target_numbers=targets)

    def markdown(self) -> str:
        lines = []
        section = None
        for r in self.rows:
            if r["section"] != section:
                section = r["section"]
                lines += ["", f"### {section}", "", "| Quantity | Target (source) | mesh | units | growth | Nearest |", "|---|---|---|---|---|---|"]
            q = r["quantity"] + (f" *({r['note']})*" if r["note"] else "")
            lines.append(f"| {q} | {r['target']} | {r['mesh']} | {r['units']} | {r['growth']} | {r['nearest']} |")
        return "\n".join(lines) + "\n"
