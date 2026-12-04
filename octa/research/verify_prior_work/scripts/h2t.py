"""Convert an HTML file to plain text, keeping table rows on one line (cells joined by ' | ').

Usage: python3 -I h2t.py IN.html OUT.txt
"""
import sys
from html.parser import HTMLParser

BLOCK = {
    "p", "div", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6", "li", "br", "figure",
    "figcaption", "caption", "blockquote", "pre", "dt", "dd", "table",
}
SKIP = {"script", "style", "noscript", "annotation", "annotation-xml"}


class Converter(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip_depth = 0
        self.in_row = 0
        self.math_depth = 0
        self.math_alt: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in SKIP:
            self.skip_depth += 1
            return
        if tag == "math":
            self.math_depth += 1
            alt = dict(attrs).get("alttext")
            if alt:
                self.out.append(" " + alt + " ")
            return
        if self.math_depth:
            return
        if tag == "tr":
            self.in_row += 1
            self.out.append("\n")
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag in BLOCK and not self.in_row:
            self.out.append("\n")
        elif tag == "br" and self.in_row:
            self.out.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in SKIP:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if tag == "math":
            self.math_depth = max(0, self.math_depth - 1)
            return
        if self.math_depth:
            return
        if tag == "tr":
            self.in_row = max(0, self.in_row - 1)
            self.out.append("\n")
        elif tag in BLOCK and not self.in_row:
            self.out.append("\n")

    def handle_data(self, data: str) -> None:
        if self.skip_depth or self.math_depth:
            return
        if self.in_row:
            data = data.replace("\n", " ")
        self.out.append(data)


def main() -> None:
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8", errors="replace") as handle:
        html = handle.read()
    conv = Converter()
    conv.feed(html)
    text = "".join(conv.out)
    lines = [" ".join(line.split()) for line in text.split("\n")]
    cleaned: list[str] = []
    blank = False
    for line in lines:
        if not line:
            if not blank:
                cleaned.append("")
            blank = True
        else:
            cleaned.append(line)
            blank = False
    with open(dst, "w", encoding="utf-8") as handle:
        handle.write("\n".join(cleaned))
    print(dst, len(cleaned), "lines")


if __name__ == "__main__":
    main()
