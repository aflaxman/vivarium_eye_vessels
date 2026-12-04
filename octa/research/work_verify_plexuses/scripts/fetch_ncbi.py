"""Fetch PMC articles from NCBI (efetch XML, else the PMC web page) into one new directory per article; write plain text.

Usage: python -I fetch_ncbi.py OUTROOT PMCID [PMCID ...]
"""
import re
import subprocess
import sys
import time
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_epmc import xml_to_text  # noqa: E402


class Extractor(HTMLParser):
    BLOCK = {"p", "div", "section", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "br", "figcaption", "caption", "table",
             "article", "blockquote", "pre", "dt", "dd"}
    SKIP = {"script", "style", "noscript", "svg", "head", "nav", "footer", "annotation", "annotation-xml"}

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
            src = dict(attrs).get("src") or ""
            self.out.append(f" [img: {src}] ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth:
            return
        if tag in self.BLOCK:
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


def curl(url: str, dest: Path) -> str:
    return subprocess.run(
        ["curl", "-sS", "-L", "-m", "120", "-A", "Mozilla/5.0 (X11; Linux x86_64) research-client/1.0", "-o", str(dest),
         "-w", "%{http_code} %{size_download}", url],
        capture_output=True, text=True,
    ).stdout


def main() -> None:
    outroot = Path(sys.argv[1])
    for pmcid in sys.argv[2:]:
        num = pmcid.replace("PMC", "")
        outdir = outroot / f"ncbi_{pmcid}"
        outdir.mkdir(parents=True, exist_ok=True)
        raw = outdir / f"{pmcid}.efetch.xml"
        res = curl(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={num}&rettype=xml", raw)
        xml = raw.read_text(errors="replace") if raw.exists() else ""
        if res.startswith("200") and "<body" in xml:
            text = xml_to_text(xml)
            (outdir / f"{pmcid}.txt").write_text(text)
            print(f"{pmcid}: efetch XML chars={len(text)}")
        else:
            time.sleep(1)
            page = outdir / f"{pmcid}.html"
            res2 = curl(f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/", page)
            html = page.read_text(errors="replace") if page.exists() else ""
            text = html_to_text(html)
            (outdir / f"{pmcid}.txt").write_text(text)
            print(f"{pmcid}: efetch {res} no body; PMC page {res2}; text chars={len(text)}")
        time.sleep(1)


if __name__ == "__main__":
    main()
