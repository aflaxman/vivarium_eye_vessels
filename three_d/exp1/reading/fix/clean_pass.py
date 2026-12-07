"""From clean copies: every made-up case made anew and read by both makings.

    clean_pass.py        # goes on where the call before ended; exit code 3 until all are read

The copies lie in ``clean/reading`` (``a``, ``b``, ``records``), with the bytes of the
files in place and without anything else that the makers' folders hold. Every case of the
copy's ``cases.json`` is made anew by the copy's ``make_records.py`` in a process of its
own, and both copies of the makings read it in this process. The frozen helper is called
as it stands, once for each distinct (spread, margin, n); what it gave is kept in
``caught_nine_in_ten.json``. Held for every case: the digest of the made-up runs directory
against the list of the records; the two makings against each other by the rule of the
harness; each against the answer by construction; the form that the harness asks. What
each making would write into ``--out`` is kept in ``out_of_the_clean_copies/``.
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import lzma
import shutil
import sys
import time
import types
from pathlib import Path
from typing import Any, Callable

import tools

HELPER = tools.FIX / "clean" / "protocol" / "power_of_the_rule.py"
HELPER_SHA256 = "f1b6694ca34946f36c2c6237df4a1899cc91cffe4cc344845f2979b610dc485e"
KEPT = tools.FIX / "caught_nine_in_ten.json"
FOUND = tools.FIX / "clean_pass.json"
OUT = tools.FIX / "out_of_the_clean_copies"
SECONDS_OF_A_CALL = 200


class Kept:
    """The frozen helper, called once for each distinct (spread, margin, n)."""

    def __init__(self) -> None:
        self.held: dict[str, float] = json.loads(KEPT.read_text()) if KEPT.exists() else {}
        self.function: Callable[[float, float, int], float] | None = None

    def __call__(self, spread: float, margin: float, n: int) -> float:
        key = f"{spread!r}|{margin!r}|{n!r}"
        if key not in self.held:
            if self.function is None:
                self.function = loaded(HELPER, "power_of_the_rule").caught_nine_in_ten
            self.held[key] = float(self.function(spread, margin, n))
            KEPT.write_text(json.dumps(self.held, indent=0, sort_keys=True) + "\n")
        return self.held[key]


def loaded(path: Path, name: str) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def read_by(making: str, module: types.ModuleType, runs: Path, kept: Kept) -> str:
    """What a making would write into ``--out`` for a runs directory: the text."""
    if making == "a":
        found = module.reading(runs, power=module.Power(kept))
    else:
        module._HELPER = kept
        module._CAUGHT.clear()
        found = module.reading_of(module.Records.of(runs))
    return json.dumps(found, indent=1, allow_nan=False) + "\n"


def main() -> int:
    begun = time.monotonic()
    if tools.sha256_of(HELPER) != HELPER_SHA256:
        print("the helper is not the frozen one")
        return 2
    records = tools.CLEAN / "records"
    names = tools.cases(records)
    listed = json.loads((records / "digests_of_the_cases.json").read_text())["cases"]
    found: dict[str, Any] = json.loads(FOUND.read_text()) if FOUND.exists() else {"cases": {}}
    of_round_5 = loaded(tools.READING / "compare" / "round5" / "tools.py", "tools_of_round_5")
    makings = {
        making: loaded(tools.CLEAN / making / "read.py", f"making_{making}")
        for making in ("a", "b")
    }
    kept = Kept()
    for case in names:
        if case in found["cases"]:
            continue
        if time.monotonic() - begun > SECONDS_OF_A_CALL:
            break
        started = time.monotonic()
        runs = tools.WORK / "clean" / case
        digest = tools.make_case(records, case, runs)
        answer = json.loads((records / "answers" / f"{case}.json").read_text())
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed), contextlib.redirect_stderr(printed):
            texts = {
                making: read_by(making, module, runs, kept)
                for making, module in makings.items()
            }
        given = {making: json.loads(text) for making, text in texts.items()}
        of_case: dict[str, Any] = {
            "digest_of_the_runs_directory": digest,
            "is_the_digest_that_the_records_list": digest == listed.get(case),
            "the_two_differ_in": tools.differences(given["a"], given["b"]),
            "the_two_wrote_the_same_bytes": texts["a"] == texts["b"],
            "names_in_another_order": tools.order_of_names(given["a"], given["b"]),
            "printed": printed.getvalue()[-2000:],
        }
        for making, text in texts.items():
            of_case[making] = {
                "sha256": hashlib.sha256(text.encode()).hexdigest(),
                "bytes": len(text.encode()),
                "not_of_the_form_of_the_harness": tools.form_of_the_harness(given[making]),
                "words_differ_from_the_answer_in": tools.words_against_the_answer(
                    given[making], answer
                ),
                "differs_from_the_answer_in": of_round_5.against_the_answer(
                    given[making], answer
                ),
            }
            (OUT / making).mkdir(parents=True, exist_ok=True)
            with lzma.open(OUT / making / f"{case}.json.xz", "wt") as handle:
                handle.write(text)
        shutil.rmtree(runs)
        of_case["seconds"] = round(time.monotonic() - started, 1)
        found["cases"][case] = of_case
        FOUND.write_text(json.dumps(found, indent=1) + "\n")
    print(f"{len(found['cases'])} of {len(names)} cases are read")
    return 0 if len(found["cases"]) == len(names) else 3


if __name__ == "__main__":
    sys.exit(main())
