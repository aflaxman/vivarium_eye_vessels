"""Fetch PMC full text XML from the Europe PMC REST service into one new directory per article and write a plain-text rendering.

Usage: python -I fetch_epmc.py OUTROOT PMCID [PMCID ...]
"""
import re
import subprocess
import sys
from pathlib import Path

ENTITIES = (
    ("&lt;", "<"), ("&gt;", ">"), ("&amp;", "&"), ("&#x000b1;", "+-"), ("&#xb1;", "+-"), ("&#x02013;", "-"),
    ("&#x2013;", "-"), ("&#x000d7;", "x"), ("&#x003bc;", "u"), ("&#x3bc;", "u"), ("&#x000b5;", "u"), ("&#xb5;", "u"),
    ("&#x02009;", " "), ("&#x2009;", " "), ("&#x000a0;", " "), ("&#xa0;", " "), ("&#x000b0;", "deg"), ("&#xb0;", "deg"),
    ("&#x02212;", "-"), ("&#x2212;", "-"), ("&#x0223c;", "~"), ("&#x223c;", "~"), ("&#x02264;", "<="), ("&#x02265;", ">="),
    ("±", "+-"), ("–", "-"), ("−", "-"), ("×", "x"), ("μ", "u"), ("µ", "u"),
    (" ", " "), (" ", " "), ("°", "deg"), ("∼", "~"), ("≤", "<="), ("≥", ">="),
)


def xml_to_text(xml: str) -> str:
    xml = re.sub(r"<ref-list.*?</ref-list>", "\n[references removed]\n", xml, flags=re.S)
    xml = re.sub(r"<(title|label)[^>]*>", "\n\n## ", xml)
    xml = re.sub(r"</(title|p|caption|tr|sec|abstract|label)>", "\n", xml)
    xml = re.sub(r"<(td|th)[^>]*>", " | ", xml)
    xml = re.sub(r"<graphic[^>]*href=\"([^\"]+)\"[^>]*/?>", r" [graphic: \1] ", xml)
    xml = re.sub(r"<[^>]+>", "", xml)
    for a, b in ENTITIES:
        xml = xml.replace(a, b)
    xml = re.sub(r"&#x[0-9a-fA-F]+;", "?", xml)
    lines = [" ".join(ln.split()) for ln in xml.split("\n")]
    out: list[str] = []
    for ln in lines:
        if ln or (out and out[-1]):
            out.append(ln)
    return "\n".join(out)


def main() -> None:
    outroot = Path(sys.argv[1])
    for pmcid in sys.argv[2:]:
        outdir = outroot / pmcid
        outdir.mkdir(parents=True, exist_ok=True)
        raw = outdir / f"{pmcid}.xml"
        res = subprocess.run(
            ["curl", "-sS", "-L", "-m", "120", "-A", "research-client/1.0", "-o", str(raw), "-w", "%{http_code} %{size_download}",
             f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"],
            capture_output=True, text=True,
        ).stdout
        xml = raw.read_text(errors="replace") if raw.exists() else ""
        if not res.startswith("200") or "<body" not in xml:
            print(f"{pmcid}: FAILED ({res}); body present: {'<body' in xml}")
            continue
        text = xml_to_text(xml)
        (outdir / f"{pmcid}.txt").write_text(text)
        title = re.search(r"<article-title[^>]*>(.*?)</article-title>", xml, flags=re.S)
        print(f"{pmcid}: chars={len(text)} | {re.sub('<[^>]+>', '', title.group(1))[:110] if title else ''}")


if __name__ == "__main__":
    main()
