"""Searches a phrase (white space collapsed, bold marks and quote marks of a block removed) in the texts of the experiment."""
import re
import sys
from pathlib import Path

EXP = Path(__file__).resolve().parents[2]
FILES = {
    "P": EXP / "protocol" / "protocol.md",
    "A1": EXP / "protocol" / "addendum_1.md",
    "A2": EXP / "protocol" / "addendum_2.md",
    "F": EXP / "reading" / "records" / "FORMAT.md",
    "S": EXP / "reading" / "SILENCES.md",
    "C": EXP / "COORDINATOR.md",
    "D": EXP / "DISCLOSURES.md",
}


def normal(text: str) -> str:
    text = text.replace("**", "")
    text = re.sub(r"(?m)^\s*>\s?", "", text)
    return re.sub(r"\s+", " ", text).strip()


def main() -> None:
    width = 300
    args = sys.argv[1:]
    if args and args[0].startswith("-w"):
        width = int(args[0][2:])
        args = args[1:]
    only = None
    if args and args[0] in FILES:
        only = args[0]
        args = args[1:]
    for phrase in args:
        wanted = normal(phrase)
        print(f"=== {wanted!r}")
        for key, path in FILES.items():
            if only and key != only:
                continue
            text = normal(path.read_text())
            start = 0
            while True:
                place = text.find(wanted, start)
                if place < 0:
                    break
                print(f"  [{key}] ...{text[max(0, place - width):place + len(wanted) + width]}...")
                start = place + 1


main()
