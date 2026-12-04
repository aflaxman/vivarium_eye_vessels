"""Fetch PMC full texts (Europe PMC REST, JATS XML) into one new directory each and write a plain-text rendering.

Usage: fetch_epmc.py DL_ROOT PMCID [...]
"""
import html
import re
import subprocess
import sys
import time
from pathlib import Path


def xml_to_text(xml: str) -> str:
    xml = re.sub(r"<ref-list.*?</ref-list>", "\n[references removed]\n", xml, flags=re.S)
    xml = re.sub(r"<(title|label)[^>]*>", "\n\n## ", xml)
    xml = re.sub(r"</(title|p|caption|tr|sec|abstract|label|table-wrap-foot|fn)>", "\n", xml)
    xml = re.sub(r"<(td|th)[^>]*>", " | ", xml)
    xml = re.sub(r"<sup>", "^", xml)
    xml = re.sub(r"<sub>", "_", xml)
    xml = re.sub(r"<[^>]+>", "", xml)
    xml = html.unescape(xml)
    xml = xml.replace("±", "+-").replace("–", "-").replace("−", "-").replace("×", "x")
    xml = xml.replace("μ", "u").replace("µ", "u").replace(" ", " ").replace(" ", " ")
    xml = xml.replace("°", "deg").replace("—", "-")
    lines = [" ".join(ln.split()) for ln in xml.split("\n")]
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
        raw = outdir / f"{pmcid}.xml"
        res = subprocess.run(
            ["curl", "-sS", "-L", "-m", "120", "-o", str(raw), "-w", "%{http_code} %{size_download}",
             f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"],
            capture_output=True, text=True,
        )
        status = res.stdout
        xml = raw.read_text(errors="replace") if raw.exists() else ""
        if not status.startswith("200") or "<body" not in xml:
            print(f"{pmcid}: FAILED ({status}) {res.stderr.strip()[:200]}; body present: {'<body' in xml}")
            time.sleep(0.5)
            continue
        text = xml_to_text(xml)
        (outdir / f"{pmcid}.txt").write_text(text)
        title = re.search(r"<article-title[^>]*>(.*?)</article-title>", xml, flags=re.S)
        ntab = len(re.findall(r"<table-wrap", xml))
        ngraphic_tab = len(re.findall(r"<table-wrap[^>]*>(?:(?!</table-wrap>).)*?<graphic", xml, flags=re.S))
        print(f"{pmcid}: chars={len(text)} tables={ntab} tables_as_image={ngraphic_tab} | "
              f"{re.sub('<[^>]+>', '', title.group(1))[:90] if title else ''}")
        time.sleep(0.5)


if __name__ == "__main__":
    main()
