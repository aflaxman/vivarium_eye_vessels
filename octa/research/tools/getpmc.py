"""Fetch PMC full texts as plain text through the Europe PMC REST service. Usage: getpmc.py OUTDIR PMCID [...]."""
import re
import subprocess
import sys
from pathlib import Path


def xml_to_text(xml: str) -> str:
    xml = re.sub(r"<ref-list.*?</ref-list>", "\n[references removed]\n", xml, flags=re.S)
    xml = re.sub(r"<(title|label)[^>]*>", "\n\n## ", xml)
    xml = re.sub(r"</(title|p|caption|tr|sec|abstract|label)>", "\n", xml)
    xml = re.sub(r"<(td|th)[^>]*>", " | ", xml)
    xml = re.sub(r"<[^>]+>", "", xml)
    for a, b in (("&lt;", "<"), ("&gt;", ">"), ("&amp;", "&"), ("&#x000b1;", "+-"), ("&#x02013;", "-"),
                 ("&#x000d7;", "x"), ("&#x003bc;", "u"), ("&#x02009;", " "), ("&#x000a0;", " "), ("&#x000b0;", "deg")):
        xml = xml.replace(a, b)
    xml = re.sub(r"&#x[0-9a-fA-F]+;", "?", xml)
    lines = [" ".join(ln.split()) for ln in xml.split("\n")]
    out: list[str] = []
    for ln in lines:
        if ln or (out and out[-1]):
            out.append(ln)
    return "\n".join(out)


def main() -> None:
    outdir = Path(sys.argv[1])
    outdir.mkdir(parents=True, exist_ok=True)
    for pmcid in sys.argv[2:]:
        raw = outdir / f"{pmcid}.xml"
        res = subprocess.run(
            ["curl", "-sS", "-L", "-m", "120", "-o", str(raw), "-w", "%{http_code} %{size_download}",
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
        print(f"{pmcid}: chars={len(text)} | {re.sub('<[^>]+>', '', title.group(1))[:100] if title else ''}")


if __name__ == "__main__":
    main()
