"""Fetch one PMC article page as HTML into its own directory and write a plain-text rendering (tables row by row).

Usage: python -I pmchtml.py OUTROOT PMCID [PMCID ...]
Used for articles whose publisher does not let PMC serve XML. One request per article, 6 s apart.
"""
import subprocess
import sys
import time
from html.parser import HTMLParser
from pathlib import Path


class Extractor(HTMLParser):
    BLOCK = {"p", "div", "section", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "br", "figcaption", "caption", "table",
             "article", "blockquote", "pre", "dt", "dd"}
    SKIP = {"script", "style", "noscript", "svg", "head", "nav", "footer"}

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
        if tag in ("td", "th"):
            self.out.append(" | ")
        elif tag == "img":
            self.out.append(f" [img: {dict(attrs).get('src') or ''}] ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if not self.skip_depth and tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip_depth:
            self.out.append(data.replace("\n", " "))


def html_to_text(html: str) -> str:
    parser = Extractor()
    parser.feed(html)
    text = "".join(parser.out)
    for a, b in (("±", "+-"), ("–", "-"), ("−", "-"), ("×", "x"), ("μ", "u"), ("µ", "u"),
                 (" ", " "), (" ", " "), ("°", "deg"), ("∼", "~"), ("≤", "<="), ("≥", ">=")):
        text = text.replace(a, b)
    lines = [" ".join(line.split()) for line in text.split("\n")]
    cleaned: list[str] = []
    for line in lines:
        if line or (cleaned and cleaned[-1]):
            cleaned.append(line)
    return "\n".join(cleaned)


def main() -> None:
    outroot = Path(sys.argv[1])
    for pmcid in sys.argv[2:]:
        outdir = outroot / f"html_{pmcid}"
        outdir.mkdir(parents=True, exist_ok=True)
        page = outdir / f"{pmcid}.html"
        res = subprocess.run(
            ["curl", "-sS", "-L", "-m", "90", "-A", "Mozilla/5.0 (X11; Linux x86_64) research-client/1.0", "-o", str(page),
             "-w", "%{http_code} %{size_download}", f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"],
            capture_output=True, text=True,
        ).stdout
        html = page.read_text(errors="replace") if page.exists() else ""
        text = html_to_text(html)
        (outdir / f"{pmcid}.txt").write_text(text)
        body = "Abstract" in text and len(text) > 15000
        print(f"{pmcid}: {res}; text chars={len(text)}; looks like an article: {body}")
        time.sleep(6)


if __name__ == "__main__":
    main()
