"""Search every quoted passage of quotes.py in the file that it names.

A passage is found when its words stand in the file in the same order, with line breaks and
the '>' marks of a quoted block taken as spaces. Prints every passage that is not found and
ends with an exit code that is not 0 if there is one. Reads text files only.
"""
import re
import sys

import quotes


def plain(text: str) -> str:
    """The text with quote marks of a block removed and every run of white space as one space."""
    without_marks = re.sub(r"^[ \t]*>[ \t]?", "", text, flags=re.MULTILINE)
    return re.sub(r"\s+", " ", without_marks).strip()


def found(passage: str, source_text: str) -> bool:
    return plain(passage) in source_text


def main() -> int:
    sources = {}
    for key, (_, path) in quotes.SOURCES.items():
        with open(path, encoding="utf-8") as handle:
            sources[key] = plain(handle.read())
    seen = set()
    missing = 0
    for identity, key, section, passage in quotes.QUOTES:
        if identity in seen:
            print("TWICE", identity)
            missing += 1
        seen.add(identity)
        if not found(passage, sources[key]):
            missing += 1
            print("NOT FOUND", identity, key, section)
            print("   ", plain(passage)[:160])
    print(len(quotes.QUOTES), "passages,", missing, "not found")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
