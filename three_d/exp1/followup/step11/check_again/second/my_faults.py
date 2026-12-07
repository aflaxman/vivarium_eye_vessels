"""Faults of my own around the word of an arm in ``run_queue.steps_of_the_row``, planted
one at a time by the first check's own function and run by its own loop.

    my_faults.py --mended COPY --before COPY_AS_IT_STANDS --work DIR --out FILE [NAME ...]

The table of ``plant_faults.py`` gets these faults added and its ``main`` is called: for
each fault the mended files are copied afresh, one text is replaced (it must stand there
exactly once), the tests of the new file that start no process are run, the list test
where none of them failed, and then ``quick.py``. What pytest said is kept in a log
beside the result, and what was planted as a diff. Every runs folder is made up.
"""

from __future__ import annotations

import difflib
import sys
from pathlib import Path

import plant_faults

HERE = Path(__file__).resolve().parent
LATE = '    late = {name for name, found in words.items() if found["word"] == "not trained out"}\n'
BACK = "    return TWIN if late & set(places.READINGS[reading]) else STEPS\n"
READ = (
    '    words = (json.loads(path.read_text()) if path.exists() else {}).get("at_2000", {})\n'
)
BY_THE_ROW = (
    "    late = {\n"
    "        arm\n"
    "        for arm in places.READINGS[reading]\n"
    '        if words.get(arm, unknown)["word"] == "not trained out"\n'
    "    }\n"
    "    return TWIN if late else STEPS\n"
)
HELD = "    held = json.loads(path.read_text()) if path.exists() else {}\n"

MINE: dict[str, tuple[str, bool, str, list[plant_faults.Change]]] = {
    "m1_no_entry_read_as_late": (
        "an arm of the row without an entry, in a file that has entries, counts as not "
        "trained out",
        True,
        "run_queue.py",
        [
            (
                LATE + BACK,
                '    unknown = {"word": "not trained out" if words else "trained out"}\n'
                + BY_THE_ROW,
            )
        ],
    ),
    "m1x_no_entry_read_as_late_also_without_a_file": (
        "an arm of the row without an entry counts as not trained out, also where no "
        "arm has an entry or the file does not stand",
        True,
        "run_queue.py",
        [(LATE + BACK, '    unknown = {"word": "not trained out"}\n' + BY_THE_ROW)],
    ),
    "m2_not_checked_read_from_at_4000": (
        "the word of an arm that is 'not checked' at 2,000 steps is read from at_4000",
        True,
        "run_queue.py",
        [
            (
                READ + LATE + BACK,
                HELD
                + '    words = dict(held.get("at_2000", {}))\n'
                + '    for name, found in held.get("at_4000", {}).items():\n'
                + '        if words.get(name, {}).get("word") == "not checked":\n'
                + "            words[name] = found\n"
                + LATE
                + BACK,
            )
        ],
    ),
    "m2x_an_entry_at_4000_read_as_late": (
        "an arm that has an entry at 4,000 steps, which is an arm that was trained again, "
        "counts as not trained out: step 11 as it was built, read from the file",
        True,
        "run_queue.py",
        [
            (
                READ + LATE + BACK,
                HELD
                + '    words = held.get("at_2000", {})\n'
                + LATE
                + '    late |= set(held.get("at_4000", {}))\n'
                + BACK,
            )
        ],
    ),
    "m3_the_word_by_its_first_letters": (
        "the word compared by its first letters: every word that starts with 'not' "
        "counts as not trained out",
        True,
        "run_queue.py",
        [(LATE + BACK, LATE.replace(' == "not trained out"', '.startswith("not")') + BACK)],
    ),
    "m3x_the_word_in_any_case": (
        "the word compared loosely with the same answer for the three words that can "
        "stand: 'not trained out' anywhere in it, in any case",
        False,
        "run_queue.py",
        [
            (
                LATE + BACK,
                LATE.replace(
                    'found["word"] == "not trained out"',
                    '"not trained out" in found["word"].lower()',
                )
                + BACK,
            )
        ],
    ),
}


def the_diff(mended: Path, name: str) -> str:
    """What the fault changes, as a diff of the mended file."""
    _, _, file, changes = MINE[name]
    before = (mended / file).read_text()
    after = before
    for old, new in changes:
        assert after.count(old) == 1, (name, old[:50])
        after = after.replace(old, new)
    lines = difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        f"tree/harness/{file}",
        f"{file} with fault {name}",
    )
    return "".join(lines)


def main() -> int:
    arguments = sys.argv[1:]
    mended = Path(arguments[arguments.index("--mended") + 1]).resolve()
    out = Path(arguments[arguments.index("--out") + 1]).resolve()
    plant_faults.FAULTS.update(MINE)
    for name in MINE:
        (HERE / f"my_fault_{name}.diff").write_text(the_diff(mended, name))
    run = plant_faults.run
    log = out.with_suffix(".log")

    def run_and_keep(command: list[str], cwd: Path, env: dict[str, str]) -> tuple[int, str]:
        code, said = run(command, cwd, env)
        with open(log, "a") as handle:
            handle.write(f"$ {' '.join(command[-4:])}\n{said}\n(exit {code})\n\n")
        return code, said

    plant_faults.run = run_and_keep
    return plant_faults.main()


if __name__ == "__main__":
    sys.exit(main())
