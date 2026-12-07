"""h2t.py IN OUT: the visible text of an HTML page, one block per line. Standard library only."""

import html
import re
import sys
from html.parser import HTMLParser

BLOCK = {
    "p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article",
    "table", "ul", "ol", "dd", "dt", "figcaption", "caption", "blockquote", "pre", "title",
}
SKIP = {"script", "style", "noscript", "svg", "math", "annotation"}


class Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in SKIP:
            self.skip += 1
        if tag in BLOCK:
            self.parts.append("\n")
        if tag in ("td", "th"):
            self.parts.append(" | ")
        if tag == "meta":
            d = dict(attrs)
            key = d.get("name") or d.get("property") or ""
            if key and d.get("content") and re.match(
                r"(citation_|dc\.|DC\.|description|og:description|og:title)", key
            ):
                self.parts.append(f"\n[meta {key}] {d['content']}\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in SKIP and self.skip:
            self.skip -= 1
        if tag in BLOCK:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip:
            self.parts.append(data)


def main() -> None:
    raw = open(sys.argv[1], "rb").read().decode("utf-8", "replace")
    parser = Text()
    parser.feed(raw)
    text = html.unescape("".join(parser.parts))
    lines = [re.sub(r"[ \t\r\f\v ]+", " ", ln).strip() for ln in text.split("\n")]
    out = "\n".join(ln for ln in lines if ln)
    open(sys.argv[2], "w").write(out + "\n")
    print(len(out), "characters")


if __name__ == "__main__":
    main()
