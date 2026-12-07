"""One line a place of ``reading/SILENCES.md``, for the result of the fixing: the number
and the name of the place, what holds, and whether the two makers had first read it
differently. The lines are cut from the list itself; nothing is added."""

from __future__ import annotations

import json
import re
import sys

import tools


def in_short() -> list[str]:
    text = (tools.READING / "SILENCES.md").read_text()
    places = re.split(r"\n(?=\d+\. \*\*)", text[text.index("\n1. **") :])
    found = []
    for place in places:
        place = re.split(r"\n## ", place)[0]
        flat = " ".join(place.split())
        if not flat:
            continue
        number, name = re.match(r"(\d+)\. \*\*(.+?)\*\*", flat).groups()  # type: ignore[union-attr]
        holds = re.search(r"\b(Holds|Taken|Given|Harder): (.+?)(?:\. [A-Z]|\.$)", flat)
        first = re.search(r"First read differently: (.+)$", flat)
        line = f"{number}. {name.rstrip('.')}."
        if holds:
            line += f" {holds.group(1)}: {holds.group(2)}."
            letter = re.match(r"\(([a-f])\)", holds.group(2))
            reading = letter and re.search(
                rf"\({letter.group(1)}\) (.+?)(?= \([a-f]\) | (?:Holds|Taken|Given|Harder):)",
                flat,
            )
            if reading:
                line += f" ({letter.group(1)}) is: {reading.group(1)}"
        if "NOT DECIDED BY A26" in flat:
            line += " Not decided by A26."
        if first:
            line += f" First read differently: {first.group(1)}"
        found.append(line)
    return found


if __name__ == "__main__":
    lines = in_short()
    (tools.FIX / "silences_in_short.json").write_text(json.dumps(lines, indent=1) + "\n")
    print(len(lines))
    print("\n".join(lines[:6] + lines[26:30] + lines[49:54] + lines[-2:]))
    sys.exit(0)
