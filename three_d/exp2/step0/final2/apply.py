"""Mend the text of step 0 from the lists of its two checks.

The text is made of one file and of nothing else: the text as the two checks read it, kept to
the byte beside this script (``text_as_the_two_checks_read_it.md``), with the named changes of
the files ``changes_*.txt`` applied in their order. A change names its old words, which must
stand in the text exactly once when the change is applied, and its new words. Everything else
of the text stays as it is, to the byte. Where old words are not found exactly once, the
script stops and writes nothing.

Three things are not typed in the changes and are read here, by the command that writes the
text: the time of writing, and the free space of the disk with its time. They are kept in
``filled_in.json``. Called with ``--again`` the script makes the text once more from the copy,
the changes and that file, and stops if the bytes are not those of the text that stands.

It reads one file outside this folder, ``../final/text_of_step_0.md``, to hold its copy
against it. It writes into this folder alone: ``text_of_step_0.md``, ``changes.json`` and
``filled_in.json``. It builds nothing of the step.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP = HERE.parent
BASE = HERE / "text_as_the_two_checks_read_it.md"
ORIGINAL = STEP / "final" / "text_of_step_0.md"
OUT = HERE / "text_of_step_0.md"
FILLED = HERE / "filled_in.json"
SHA_OF_THE_TEXT_AS_CHECKED = "ab5621cad6a14e7f58e21568000c1698e18df04a16a990601843b566d59efa38"
KINDS = ("finding", "ruling", "followed through", "own reading")
LONGEST_LINE = 96


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def changes_of(path: Path) -> list[dict[str, str]]:
    """The named changes of one file: its blocks CHANGE, OLD, NEW, END."""
    found: list[dict[str, str]] = []
    part: str | None = None
    current: dict[str, list[str] | str] = {}
    for number, line in enumerate(path.read_text().split("\n"), 1):
        if line.startswith("@@@ CHANGE "):
            if part is not None or current:
                raise SystemExit(f"{path.name}, line {number}: a change begins inside a change.")
            pieces = [piece.strip() for piece in line[len("@@@ CHANGE ") :].split(" | ")]
            if len(pieces) != 5:
                raise SystemExit(f"{path.name}, line {number}: a change has five entries.")
            label, kind, what_for, place, why = pieces
            if kind not in KINDS:
                raise SystemExit(f"{path.name}, line {number}: {kind!r} is no kind of change.")
            current = {
                "label": label,
                "kind": kind,
                "for": what_for,
                "place": place,
                "why": why,
                "file": path.name,
                "old": [],
                "new": [],
            }
        elif line == "@@@ OLD":
            part = "old"
        elif line == "@@@ NEW":
            part = "new"
        elif line == "@@@ END":
            made = {key: value for key, value in current.items() if isinstance(value, str)}
            for key in ("old", "new"):
                lines = current[key]
                assert isinstance(lines, list)
                made[key] = "\n".join(lines)
            found.append(made)
            part, current = None, {}
        elif part is not None:
            lines = current[part]
            assert isinstance(lines, list)
            lines.append(line)
        elif line.strip():
            raise SystemExit(f"{path.name}, line {number}: a line stands outside every change.")
    if part is not None or current:
        raise SystemExit(f"{path.name}: its last change has no end.")
    return found


def read_from_the_clock() -> dict[str, str]:
    """The time of writing, and the free disk in GB of 10^9 bytes with its time."""
    now = time.gmtime()
    free = shutil.disk_usage(STEP).free / 1e9
    return {
        "WRITTEN": time.strftime("%Y-%m-%d %H:%M:%S", now),
        "FREE_GB": f"{free:.1f}",
        "FREE_TIME": time.strftime("%H:%M:%S UTC on %-d %B %Y", now),
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", now),
        "free_bytes_over_1e9": repr(free),
    }


def main() -> int:
    again = "--again" in sys.argv[1:]
    if sha256_of(BASE) != SHA_OF_THE_TEXT_AS_CHECKED:
        raise SystemExit("The copy of the text does not have the digest that the checks read.")
    if BASE.read_bytes() != ORIGINAL.read_bytes():
        raise SystemExit("The copy is not the text of final/ to the byte.")

    text = BASE.read_text().rstrip("\n")
    labels: set[str] = set()
    applied = []
    for path in sorted(HERE.glob("changes_*.txt")):
        for change in changes_of(path):
            if change["label"] in labels:
                raise SystemExit(f"Two changes are named {change['label']!r}.")
            labels.add(change["label"])
            if change["old"] == change["new"]:
                raise SystemExit(f"{change['label']} ({path.name}) changes nothing.")
            found = text.count(change["old"])
            if found != 1:
                raise SystemExit(
                    f"{change['label']} ({path.name}): its old words stand {found} times in "
                    "the text. Nothing was written."
                )
            text = text.replace(change["old"], change["new"])
            applied.append({"number": len(applied) + 1, **change})

    if again:
        if not FILLED.exists() or not OUT.exists():
            raise SystemExit("There is no text to make again.")
        values = json.loads(FILLED.read_text())
    else:
        values = read_from_the_clock()
    for name in ("WRITTEN", "FREE_GB", "FREE_TIME"):
        if text.count(f"@@{name}@@") != 1:
            raise SystemExit(f"{name} is not asked for exactly once.")
        text = text.replace(f"@@{name}@@", values[name])
    left = sorted(set(re.findall(r"@@+[A-Za-z_0-9 ]*", text)))
    if left:
        raise SystemExit(f"Not filled: {left}")
    made = (text + "\n").encode()

    if again:
        if made != OUT.read_bytes():
            raise SystemExit("Made again, the text has other bytes than the text that stands.")
        print("made again: the same bytes,", hashlib.sha256(made).hexdigest())
        return 0

    OUT.write_bytes(made)
    FILLED.write_text(json.dumps(values, indent=1) + "\n")
    (HERE / "changes.json").write_text(json.dumps(applied, indent=1) + "\n")
    long_lines = [
        (number, len(line))
        for number, line in enumerate(text.split("\n"), 1)
        if len(line) > LONGEST_LINE
        and not line.startswith(("|", "    ", "`"))
        and "](" not in line
    ]
    print(
        json.dumps(
            {
                "written_utc": values["written_utc"],
                "sha256_of_the_text": sha256_of(OUT),
                "words": len(text.split()),
                "lines": text.count("\n") + 1,
                "named_changes": len(applied),
                "free_gb": values["FREE_GB"],
            }
        )
    )
    print("lines longer than", LONGEST_LINE, "that are no table and no code:", long_lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
