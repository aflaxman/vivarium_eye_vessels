"""Tools of the comparison of the two makings of the reading (round 4).

The made-up records of a case are made anew by ``reading/records/make_records.py`` and
kept as one small file a case (``bundles/<case>.json.xz``: the text of every file of the
runs directory but the records of the single runs, which no making reads). A making is
loaded from a file and run on such a bundle through a stand-in for the runs directory,
which gives the same texts as the files. ``caught_nine_in_ten`` of the frozen helper is
called as it stands, once for each distinct (spread, margin, n), and what it gave is kept
in ``caught_nine_in_ten.json``.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import lzma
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
BUNDLES_BEFORE = (HERE.parent / "round3" / "bundles", HERE.parent / "round2" / "bundles")
KEPT = HERE / "caught_nine_in_ten.json"
KEPT_BEFORE = HERE / "caught_nine_in_ten_of_rounds_1_to_3.json"
ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
SAME_NUMBER = 1e-9


def cases() -> dict[str, dict[str, Any]]:
    return json.loads((RECORDS / "cases.json").read_text())["cases"]


def digests_of_the_cases() -> dict[str, str]:
    return json.loads((RECORDS / "digests_of_the_cases.json").read_text())["cases"]


def answer_of(case: str) -> dict[str, Any]:
    return json.loads((RECORDS / "answers" / f"{case}.json").read_text())


def kept_bundle(case: str) -> Path | None:
    """The file in which an earlier round or this one keeps the texts of a case."""
    for folder in (BUNDLES, *BUNDLES_BEFORE):
        if (folder / f"{case}.json.xz").exists():
            return folder / f"{case}.json.xz"
    return None


def make_bundle(case: str) -> tuple[str, str]:
    """Make the runs directory of one case anew, hold its texts against the texts that are
    kept for the case, remove it. Returns the digest that ``make_records.py`` printed and
    'the texts that were kept' or 'kept anew'. Texts that an earlier round keeps and that
    are the same, file by file, are not kept twice (reading/ stays under 30 MB)."""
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
    shutil.rmtree(out)
    before = kept_bundle(case)
    if before is not None:
        with lzma.open(before, "rt") as handle:
            if json.load(handle) == texts:
                return done.stdout.strip(), "the texts that were kept"
    BUNDLES.mkdir(exist_ok=True)
    with lzma.open(BUNDLES / f"{case}.json.xz", "wt") as handle:
        json.dump(texts, handle)
    return done.stdout.strip(), "kept anew"


def bundle(case: str) -> dict[str, str]:
    """The texts of the made-up runs directory of a case. Every case was made anew in this
    round and its texts held, file by file, against the texts kept (bundles_made.json)."""
    here = kept_bundle(case)
    if here is None:
        raise FileNotFoundError(case)
    with lzma.open(here, "rt") as handle:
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

    def is_file(self) -> bool:
        return self.below in self.texts

    def read_text(self, *args: Any, **kwargs: Any) -> str:
        if self.below not in self.texts:
            raise FileNotFoundError(self.below)
        return self.texts[self.below]

    def __str__(self) -> str:
        return f"<made-up>/{self.below}"


class Kept:
    """The frozen helper, called once for each distinct (spread, margin, n)."""

    def __init__(self) -> None:
        self.held: dict[str, float] = {}
        for path in (KEPT_BEFORE, KEPT):
            if path.exists():
                self.held.update(json.loads(path.read_text()))
        self.function: Callable[[float, float, int], float] | None = None
        self.new = 0
        self.called_anew = 0
        self.asked: set[str] = set()

    def __call__(self, spread: float, margin: float, n: int) -> float:
        key = f"{spread!r}|{margin!r}|{n!r}"
        self.asked.add(key)
        if key not in self.held:
            if self.function is None:
                spec = importlib.util.spec_from_file_location("power_of_the_rule", HELPER)
                module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
                spec.loader.exec_module(module)  # type: ignore[union-attr]
                self.function = module.caught_nine_in_ten
            self.held[key] = float(self.function(spread, margin, n))
            self.new += 1
            self.called_anew += 1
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
        module._HELPER = kept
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


def order_of_keys(a: Any, b: Any, name: str = "") -> list[str]:
    """Where two objects hold the same keys in another order (the harness does not ask
    the order; FORMAT.md, 2.3, does)."""
    found = []
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) == set(b) and list(a) != list(b):
            found.append(name or "<the object>")
        for key in a:
            if key in b:
                found += order_of_keys(a[key], b[key], f"{name}.{key}" if name else key)
    elif isinstance(a, list) and isinstance(b, list):
        for index, (x, y) in enumerate(zip(a, b)):
            found += order_of_keys(x, y, f"{name}[{index}]")
    return found


def against_the_answer(given: dict[str, Any], answer: dict[str, Any]) -> list[str]:
    """Where a reading differs from the answer by construction of a case."""
    found = []
    # by row the sentence, or None for a row that is read
    not_read = {
        row: why for row, why in answer.get("not_read_because", {}).items() if why is not None
    }
    for row in ROWS:
        of_row = given.get(row, {})
        if row in not_read:
            if of_row != {"word": None, "not_read_because": not_read[row]}:
                found.append(f"{row} (a row that cannot be read: two keys, to the letter)")
            continue
        if "not_read_because" in of_row:
            found.append(f"{row}.not_read_because (the answer reads the row)")
            continue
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
        for part in _parts(key, held):
            held = held.get(part, "<absent>") if isinstance(held, dict) else "<absent>"
        if differences(held, value):
            found.append(f"{row}.extra.{key}")
    for shown in answer.get("arithmetic", []):
        name, n = shown["comparison"], len(shown["d"])
        if " less " in name:
            # a line that names no comparison of the format: it is held by its d_i, in
            # the comparisons that the words are read from; a line "(not read)" shows
            # what no comparison may hold
            hits = [
                (row, key, one)
                for row in ROWS
                for key, one in (given.get(row, {}).get("comparisons") or {}).items()
                if one.get("n") == n and not differences(one["d"], shown["d"])
            ]
            if name.endswith("(not read)"):
                found += [
                    f"arithmetic of {name}: these d_i stand in {row}.comparisons.{key}"
                    for row, key, _ in hits
                ]
            elif not hits:
                found.append(f"arithmetic of {name}: no comparison with these d_i")
            for row, key, one in [] if name.endswith("(not read)") else hits:
                for part in ("mean", "sd"):
                    if differences(one[part], shown[part]):
                        found.append(f"{row}.comparisons.{key}.{part}")
            continue
        places = ("comparisons",)
        if name.endswith(" on five seeds"):
            name, places = name[: -len(" on five seeds")], ("comparisons_on_five_seeds",)
        elif name.endswith(" at 4,000 steps"):
            name = name[: -len(" at 4,000 steps")]
        elif name.endswith(" at 2,000 steps"):
            name, places = name[: -len(" at 2,000 steps")], ("comparisons_at_2000_steps",)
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


def _parts(key: str, held: Any) -> list[str]:
    """The keys of ``extra`` hold points themselves (``sign_against_2D-P_differs``,
    ``every_pixel_marked.P.lumen``): the longest key that stands is taken first."""
    parts: list[str] = []
    rest = key
    while rest:
        taken = None
        if isinstance(held, dict):
            pieces = rest.split(".")
            for count in range(len(pieces), 0, -1):
                front = ".".join(pieces[:count])
                if front in held:
                    taken = front
                    break
        if taken is None:
            taken = rest.split(".")[0]
        parts.append(taken)
        held = held.get(taken) if isinstance(held, dict) else None
        rest = rest[len(taken) + 1 :]
    return parts


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
