"""Print the context of phrases in a JATS full-text XML file (tags stripped).

usage: xml_grep.py FILE.xml WIDTH PHRASE [PHRASE ...]
"""
import html
import re
import sys


def main() -> None:
    text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))
    width = int(sys.argv[2])
    for phrase in sys.argv[3:]:
        match = re.search(re.escape(phrase), text, flags=re.I)
        if not match:
            print(f"[{phrase}] NOT FOUND")
            continue
        print(f"[{phrase}] ...{text[max(0, match.start() - width // 2): match.end() + width]}...")


if __name__ == "__main__":
    main()
