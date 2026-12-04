"""Convert an HTML file to plain text: one table row per line, formulas as their text, image names kept.

Usage: html2text.py SRC.html DST.txt
"""
import sys
from html.parser import HTMLParser


class Extractor(HTMLParser):
    BLOCK = {"p", "div", "section", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "br", "figcaption",
             "caption", "table", "article", "blockquote", "pre", "dt", "dd", "figure"}
    SKIP = {"script", "style", "noscript", "svg", "head", "nav", "footer", "annotation-xml"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in self.SKIP:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        attr = dict(attrs)
        if tag == "math":
            alt = attr.get("alttext") or ""
            self.out.append(" [math" + (": " + alt if alt else "") + "] ")
        elif tag == "img":
            self.out.append(f" [img alt={attr.get('alt', '')!r} src=...{(attr.get('src') or '')[-40:]}] ")
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag in ("sub",):
            self.out.append("_")
        elif tag in ("sup",):
            self.out.append("^")
        elif tag in self.BLOCK:
            self.out.append("\n")
        if tag in ("h1", "h2", "h3", "h4"):
            self.out.append("## ")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth:
            return
        if tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data: str) -> None:
        if self.skip_depth:
            return
        self.out.append(data.replace("\n", " "))


def convert(html: str) -> str:
    parser = Extractor()
    parser.feed(html)
    text = "".join(parser.out)
    lines = [" ".join(line.split()) for line in text.split("\n")]
    out: list[str] = []
    for line in lines:
        if line or (out and out[-1]):
            out.append(line)
    return "\n".join(out)


def main() -> None:
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8", errors="replace") as handle:
        html = handle.read()
    with open(dst, "w", encoding="utf-8") as handle:
        handle.write(convert(html))


if __name__ == "__main__":
    main()
