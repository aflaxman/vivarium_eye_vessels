"""Holds every sentence that the list of fixes quotes as new against the built files.

A quoted passage of an entry (between double quotes in its field `new`) is cut at every ' ... ' and each piece of
25 characters or more must stand in report.md, in summary_for_the_owner.md or in met.md (white space collapsed,
all kinds of quotation marks read as one).
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
sys.path.insert(0, str(HERE))
from entries_claims import CLAIMS  # noqa: E402
from entries_missing import MISSING, THIRD  # noqa: E402


def normal(text: str) -> str:
    for mark in "“”\"‘’":
        text = text.replace(mark, "'")
    text = text.replace("**", "").replace("*", "")
    return re.sub(r"\s+", " ", text).strip()


def main() -> None:
    built = " ".join(
        normal((REPORT / name).read_text()) for name in ("report.md", "summary_for_the_owner.md", "met.md")
    )
    missing = []
    pieces_held = 0
    for entry in CLAIMS + MISSING + THIRD:
        for passage in re.findall(r'"((?:[^"\\]|\\.)*)"', entry.get("new", "")):
            for piece in passage.split(" ... "):
                piece = normal(piece).strip(" .")
                piece = re.sub(r"\s*\.\.\.$", "", piece).strip()
                if len(piece) < 25:
                    continue
                pieces_held += 1
                if piece not in built:
                    missing.append((entry["id"], piece[:110]))
    print("pieces held:", pieces_held, "; not found:", len(missing))
    for where, piece in missing:
        print("  ", where, "|", piece)


main()
