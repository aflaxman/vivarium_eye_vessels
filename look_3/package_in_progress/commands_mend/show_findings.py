"""The findings of the readers as text, one file for each list."""

import json
import sys
from pathlib import Path

home = Path(__file__).resolve().parents[1]
data = json.loads((home / "what_the_readers_found.json").read_text())
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)


def lines(value, indent=0):
    pad = "  " * indent
    if isinstance(value, dict):
        for key, inner in value.items():
            if isinstance(inner, (dict, list)):
                yield f"{pad}{key}:"
                yield from lines(inner, indent + 1)
            else:
                yield f"{pad}{key}: {inner}"
    elif isinstance(value, list):
        for number, inner in enumerate(value):
            yield f"{pad}[{number}]"
            yield from lines(inner, indent + 1)
    else:
        yield f"{pad}{value}"


for number, part in enumerate(data):
    text = "\n".join(lines(part)) + "\n"
    (out / f"part_{number}.txt").write_text(text)
    print(number, type(part).__name__, list(part) if isinstance(part, dict) else len(part), len(text))
