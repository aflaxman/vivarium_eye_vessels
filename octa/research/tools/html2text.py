"""Convert an HTML file to plain text, keeping table rows on one line."""
import sys
from html.parser import HTMLParser


class Extractor(HTMLParser):
    BLOCK = {"p", "div", "section", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "br",
             "figcaption", "caption", "table", "article", "blockquote", "pre", "dt", "dd"}
    SKIP = {"script", "style", "noscript", "svg", "head", "nav", "footer", "annotation",
            "annotation-xml"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip_depth = 0
        self.in_math = 0
        self.math_alt = ""

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in self.SKIP:
            self.skip_depth += 1
            return
        if tag == "math":
            self.in_math += 1
            alt = dict(attrs).get("alttext") or ""
            self.out.append(" " + alt + " ")
            return
        if self.skip_depth or self.in_math:
            return
        if tag in ("td", "th"):
            self.out.append(" | ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if tag == "math":
            self.in_math = max(0, self.in_math - 1)
            return
        if self.skip_depth or self.in_math:
            return
        if tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data: str) -> None:
        if self.skip_depth or self.in_math:
            return
        self.out.append(data.replace("\n", " "))


def main() -> None:
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8", errors="replace") as fh:
        html = fh.read()
    parser = Extractor()
    parser.feed(html)
    text = "".join(parser.out)
    lines = [" ".join(line.split()) for line in text.split("\n")]
    cleaned: list[str] = []
    for line in lines:
        if line or (cleaned and cleaned[-1]):
            cleaned.append(line)
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write("\n".join(cleaned))


if __name__ == "__main__":
    main()
