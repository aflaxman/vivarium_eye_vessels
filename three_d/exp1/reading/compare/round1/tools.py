"""Tools of the comparison of the two makings of the reading (round 1).

The made-up records of a case are made anew by ``reading/records/make_records.py`` and
kept as one small file a case (``bundles/<case>.json.gz``: the text of every file of the
runs directory but the records of the single runs, which no making reads). A making is
loaded from a file and run on such a bundle through a stand-in for the runs directory,
which gives the same texts as the files. ``caught_nine_in_ten`` of the frozen helper is
called as it stands, once for each distinct (spread, margin, n), and what it gave is kept
in ``caught_nine_in_ten.json``.
"""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import math
import shutil
import subprocess
import sys
import types
from pathlib import Path
from typing import Any, Callable

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
EXPERIMENT = HERE.parents[2]
RECORDS = EXPERIMENT / "reading" / "records"
HELPER = EXPERIMENT / "protocol" / "power_of_the_rule.py"
PYTHON = "/opt/vev/bin/python"
BUNDLES = HERE / "bundles"
KEPT = HERE / "caught_nine_in_ten.json"
ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
SAME_NUMBER = 1e-9


def cases() -> dict[str, dict[str, Any]]:
    return json.loads((RECORDS / "cases.json").read_text())["cases"]


def digests_of_the_cases() -> dict[str, str]:
    return json.loads((RECORDS / "digests_of_the_cases.json").read_text())["cases"]


def make_bundle(case: str) -> str:
    """Make the runs directory of one case anew, keep its texts, remove it. Returns the
    digest that ``make_records.py`` printed for it."""
    out = HERE / "work" / case
    command = ["nice", "-n", "15", PYTHON, "-B", str(RECORDS / "make_records.py"), case]
    done = subprocess.run(
        command + [str(out)], check=True, capture_output=True, text=True, timeout=300
    )
    texts = {}
    for path in sorted(p for p in out.rglob("*") if p.is_file()):
        below = path.relative_to(out).as_posix()
        if below.endswith("/record.json"):
            continue
        texts[below] = path.read_text()
    BUNDLES.mkdir(exist_ok=True)
    with gzip.open(BUNDLES / f"{case}.json.gz", "wt") as handle:
        json.dump(texts, handle)
    shutil.rmtree(out)
    return done.stdout.strip()


def bundle(case: str) -> dict[str, str]:
    with gzip.open(BUNDLES / f"{case}.json.gz", "rt") as handle:
        return json.load(handle)


class Stand:
    """A stand-in for a path of a made-up runs directory: it gives the text of a file
    that the bundle holds and says whether a file stands."""

    def __init__(self, texts: dict[str, str], below: str = "") -> None:
        self.texts, self.below = texts, below

    def __truediv__(self, name: str) -> "Stand":
        return Stand(self.texts, f"{self.below}/{name}" if self.below else name)

    def exists(self) -> bool:
        return self.below in self.texts

    def read_text(self) -> str:
        if self.below not in self.texts:
            raise FileNotFoundError(self.below)
        return self.texts[self.below]

    def __str__(self) -> str:
        return f"<made-up>/{self.below}"


class Kept:
    """The frozen helper, called once for each distinct (spread, margin, n)."""

    def __init__(self) -> None:
        self.held: dict[str, float] = json.loads(KEPT.read_text()) if KEPT.exists() else {}
        self.function: Callable[[float, float, int], float] | None = None
        self.new = 0

    def __call__(self, spread: float, margin: float, n: int) -> float:
        key = f"{spread!r}|{margin!r}|{n!r}"
        if key not in self.held:
            if self.function is None:
                spec = importlib.util.spec_from_file_location("power_of_the_rule", HELPER)
                module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
                spec.loader.exec_module(module)  # type: ignore[union-attr]
                self.function = module.caught_nine_in_ten
            self.held[key] = float(self.function(spread, margin, n))
            self.new += 1
        return self.held[key]

    def save(self) -> None:
        if self.new:
            KEPT.write_text(json.dumps(self.held, indent=0, sort_keys=True) + "\n")
            self.new = 0


def loaded_making(path: Path, name: str) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def loaded_source(source: str, name: str, like: Path) -> types.ModuleType:
    """A making from a changed text, as if it stood where ``like`` stands."""
    module = types.ModuleType(name)
    module.__file__ = str(like)
    sys.modules[name] = module
    exec(compile(source, str(like), "exec"), module.__dict__)
    return module


def read_by(module: types.ModuleType, texts: dict[str, str], kept: Kept) -> dict[str, Any]:
    """What a making gives for a bundle, as it would stand in its file of ``--out``."""
    runs = Stand(texts)
    if hasattr(module, "reading"):  # making A
        found = module.reading(runs, power=module.Power(kept))
    else:  # making B
        module._POWER = types.SimpleNamespace(caught_nine_in_ten=kept)
        module._CAUGHT.clear()
        found = module.reading_of(module.Records.of(runs))
    return json.loads(json.dumps(found, allow_nan=False))


def differences(a: Any, b: Any, name: str = "") -> list[str]:
    """The names of what differs, by the rule of the harness (print_scores.differences):
    words and truth values the same, numbers to 1e-9, lists of one length and order, an
    entry that one alone has is a difference."""
    if isinstance(a, dict) and isinstance(b, dict):
        found = []
        for key in sorted(set(a) | set(b)):
            inner = f"{name}.{key}" if name else str(key)
            if key not in a or key not in b:
                found.append(f"{inner} (one alone)")
            else:
                found += differences(a[key], b[key], inner)
        return found
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{name} (another length)"]
        return [
            found
            for index, (x, y) in enumerate(zip(a, b))
            for found in differences(x, y, f"{name}[{index}]")
        ]
    numbers = (int, float)
    if (
        isinstance(a, numbers)
        and isinstance(b, numbers)
        and not isinstance(a, bool)
        and not isinstance(b, bool)
    ):
        if math.isnan(a) and math.isnan(b):
            return []
        if math.isnan(a) or math.isnan(b) or abs(a - b) > SAME_NUMBER:
            return [name]
        return []
    return [] if type(a) is type(b) and a == b else [name]


def against_the_answer(given: dict[str, Any], answer: dict[str, Any]) -> list[str]:
    """Where a reading differs from the answer by construction of a case."""
    found = []
    for row in ROWS:
        of_row = given.get(row, {})
        for key in ("word", "word_on_three_seeds", "word_on_five_seeds", "two_readings"):
            if key in answer and differences(of_row.get(key, "<absent>"), answer[key][row]):
                found.append(f"{row}.{key}")
        called = of_row.get("seeds_3_and_4", {}).get("arms", "<absent>")
        if differences(called, answer["seeds_3_and_4_called_for"][row]):
            found.append(f"{row}.seeds_3_and_4.arms")
    for name, value in answer.get("extra", {}).items():
        row, _, key = name.partition(".")
        held: Any = given.get(row, {}).get("extra", {})
        if key == "rows_disagree_in_sign":
            # the key of the comparison R-N.L.all (answers/WORKED.md, its head)
            held = given.get(row, {}).get("comparisons", {}).get("R-N.L.all", {})
        for part in key.split("."):
            held = held.get(part, "<absent>") if isinstance(held, dict) else "<absent>"
        if differences(held, value):
            found.append(f"{row}.extra.{key}")
    for shown in answer.get("arithmetic", []):
        name, n = shown["comparison"], len(shown["d"])
        places = ("comparisons",)
        if name.endswith(" on five seeds"):
            name, places = name[: -len(" on five seeds")], ("comparisons_on_five_seeds",)
        elif name.endswith(" at 4,000 steps"):
            name = name[: -len(" at 4,000 steps")]
        seen = False
        for row in ROWS:
            for where in places:
                held = given.get(row, {}).get(where) or {}
                one = held.get(name)
                if one is None and name.rsplit(".", 1)[-1] in ("wide", "capillary"):
                    # the mean of a row beside the row "all" (FORMAT.md, 2.3, ``rows``)
                    front, of_row = name.rsplit(".", 1)
                    beside = held.get(f"{front}.all")
                    if beside is not None and "rows" in beside:
                        seen = True
                        if differences(beside["rows"][of_row]["mean"], shown["mean"]):
                            found.append(f"{row}.{where}.{front}.all.rows.{of_row}.mean")
                    continue
                if one is None or one.get("n") != n:
                    continue
                if not differences(one["d"], shown["d"]):
                    seen = True
                    for key in ("mean", "sd"):
                        if differences(one[key], shown[key]):
                            found.append(f"{row}.{where}.{name}.{key}")
        if not seen:
            found.append(f"arithmetic of {shown['comparison']}: no comparison with these d_i")
    return found


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
