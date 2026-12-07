"""Hold the reading as it stood before this mend against the mended one, case by case.

    old_against_new.py

Every made-up case is made anew, both readings read it in this process (the frozen helper
is not asked: one fixed number stands in its place for both), and what differs is written
by its name into ``old_against_new.json``, with a short form in
``old_against_new_in_short.json``: for every kind of difference the cases that show it.
The old reading is ``../a_as_it_stood/read.py``, a copy at the depth of the making.
Nothing but made-up records is read.
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parent
RECORDS = READING / "records"
PYTHON = "/opt/vev/bin/python"


def module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    found = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    sys.modules[name] = found
    spec.loader.exec_module(found)  # type: ignore[union-attr]
    return found


def differences(a: Any, b: Any, name: str = "") -> list[str]:
    """As the harness holds two makings against each other: the names of what differs."""
    if isinstance(a, dict) and isinstance(b, dict):
        found = []
        for key in list(a) + [key for key in b if key not in a]:
            inner = f"{name}.{key}" if name else str(key)
            if key not in a:
                found.append(f"{inner} (new)")
            elif key not in b:
                found.append(f"{inner} (gone)")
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
        same = not (math.isnan(a) or math.isnan(b)) and abs(a - b) <= 1e-9
        return [] if same else [name]
    return [] if type(a) is type(b) and a == b else [f"{name}: {a!r} -> {b!r}"]


def kind_of(one: str) -> str:
    """A difference without its row, its index and the name of its comparison."""
    one = re.sub(r"\[\d+\]", "[i]", one.split(".", 1)[1])
    one = re.sub(
        r"^(comparisons\w*)\.(.+)\.(\w+(\[i\])?)(:.*)?$", r"\1.<a comparison>.\3\5", one
    )
    return re.sub(r"^(comparisons\w*)\.(.+?)\.rows\..*$", r"\1.<a comparison>.rows", one)


def main() -> int:
    old = module("read_as_it_stood", READING / "a_as_it_stood" / "read.py")
    new = module("read_mended", READING / "a" / "read.py")
    cases = list(json.loads((RECORDS / "cases.json").read_text())["cases"])
    in_full: dict[str, list[str]] = {}
    in_short: dict[str, dict[str, list[str]]] = {}
    for case in cases:
        runs = HERE / "tried" / case
        made = ["nice", "-n", "15", PYTHON, "-B", str(RECORDS / "make_records.py")]
        subprocess.run(
            made + [case, str(runs)],
            check=True,
            capture_output=True,
            timeout=300,
            cwd=RECORDS,
        )
        before = old.reading(runs, old.Power(lambda spread, margin, n: 0.5))
        after = new.reading(runs, new.Power(lambda spread, margin, n: 0.5))
        shutil.rmtree(runs)
        in_full[case] = differences(before, after)
        for one in in_full[case]:
            row = one.split(".", 1)[0]
            in_short.setdefault(kind_of(one), {}).setdefault(row, []).append(case)
        print(case, len(in_full[case]), flush=True)
    (HERE / "tried").rmdir()
    (HERE / "old_against_new.json").write_text(json.dumps(in_full, indent=1) + "\n")
    short = {
        kind: {row: sorted(set(where)) for row, where in by_row.items()}
        for kind, by_row in sorted(in_short.items())
    }
    (HERE / "old_against_new_in_short.json").write_text(json.dumps(short, indent=1) + "\n")
    for kind, by_row in short.items():
        where = sorted({case for found in by_row.values() for case in found})
        shown = ", ".join(where[:5]) + (
            f" and {len(where) - 5} more" if len(where) > 5 else ""
        )
        print(f"{kind}\n    rows {sorted(by_row)}; {len(where)} cases: {shown}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
