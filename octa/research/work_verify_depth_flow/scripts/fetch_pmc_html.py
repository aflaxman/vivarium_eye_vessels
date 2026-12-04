"""Fetch PMC article pages as HTML (one new directory each) and write a plain-text rendering with table rows on one line.

Usage: fetch_pmc_html.py DL_ROOT PMCID [...]
"""
import subprocess
import sys
import time
from html.parser import HTMLParser
from pathlib import Path

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


class Extractor(HTMLParser):
    BLOCK = {"p", "div", "section", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "br", "figcaption", "caption",
             "table", "article", "blockquote", "pre", "dt", "dd"}
    SKIP = {"script", "style", "noscript", "svg", "head", "nav", "footer", "annotation", "annotation-xml"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in self.SKIP:
            self.skip += 1
            return
        if self.skip:
            return
        if tag in ("td", "th"):
            self.out.append(" | ")
        elif tag == "sup":
            self.out.append("^")
        elif tag == "sub":
            self.out.append("_")
        elif tag == "img":
            alt = dict(attrs).get("alt") or ""
            self.out.append(f" [img:{alt[:60]}] ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip:
            self.out.append(data.replace("\n", " "))


def to_text(page: str) -> str:
    parser = Extractor()
    parser.feed(page)
    text = "".join(parser.out)
    for a, b in (("±", "+-"), ("–", "-"), ("−", "-"), ("×", "x"), ("μ", "u"), ("µ", "u"),
                 (" ", " "), (" ", " "), ("°", "deg"), ("—", "-"), (" ", " ")):
        text = text.replace(a, b)
    lines = [" ".join(ln.split()) for ln in text.split("\n")]
    out: list[str] = []
    for ln in lines:
        if ln or (out and out[-1]):
            out.append(ln)
    return "\n".join(out)


def main() -> None:
    root = Path(sys.argv[1])
    for pmcid in sys.argv[2:]:
        outdir = root / pmcid
        outdir.mkdir(parents=True, exist_ok=True)
        raw = outdir / "page.html"
        res = subprocess.run(
            ["curl", "-sS", "-L", "-m", "120", "-A", UA, "-o", str(raw), "-w", "%{http_code} %{size_download}",
             f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"],
            capture_output=True, text=True,
        )
        page = raw.read_text(errors="replace") if raw.exists() else ""
        if not res.stdout.startswith("200"):
            print(f"{pmcid}: FAILED ({res.stdout}) {res.stderr.strip()[:200]}")
            time.sleep(1.0)
            continue
        text = to_text(page)
        (outdir / f"{pmcid}.page.txt").write_text(text)
        i = text.find("Abstract")
        print(f"{pmcid}: chars={len(text)} tables={page.count('<table')} | {text[:0]}"
              f"{' '.join(text[max(0, i - 300):i].split())[-160:]}")
        time.sleep(1.0)


if __name__ == "__main__":
    main()
