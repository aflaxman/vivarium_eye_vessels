"""Fetch full texts of open articles into one new directory per article and write a plain-text rendering.

Usage: python -I fetch.py OUTROOT PMCID [PMCID ...]
Order tried: Europe PMC REST (fullTextXML), the PMC open-data bucket on AWS, NCBI efetch.
Prints one line per article: where it came from and how many characters of text were written.
Nothing but the article id is sent.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

REPLACEMENTS = (
    ("&lt;", "<"), ("&gt;", ">"), ("&amp;", "&"), ("&#x000b1;", "+-"), ("&#xb1;", "+-"), ("&#x02013;", "-"),
    ("&#x2013;", "-"), ("&#x000d7;", "x"), ("&#xd7;", "x"), ("&#x003bc;", "u"), ("&#x3bc;", "u"), ("&#x000b5;", "u"),
    ("&#xb5;", "u"), ("&#x02009;", " "), ("&#x2009;", " "), ("&#x000a0;", " "), ("&#xa0;", " "), ("&#x000b0;", "deg"),
    ("&#xb0;", "deg"), ("&#x02212;", "-"), ("&#x2212;", "-"), ("&#x0223c;", "~"), ("&#x223c;", "~"), ("&#x02264;", "<="),
    ("&#x2264;", "<="), ("&#x02265;", ">="), ("&#x2265;", ">="), ("&#x02019;", "'"), ("&#x2019;", "'"),
    ("&#x000b2;", "^2"), ("&#xb2;", "^2"), ("&#x003c4;", "tau"), ("&#x3c4;", "tau"), ("&#x003b1;", "alpha"),
    ("&#x3b1;", "alpha"), ("&#x003b2;", "beta"), ("&#x3b2;", "beta"),
    ("±", "+-"), ("–", "-"), ("−", "-"), ("×", "x"), ("μ", "u"), ("µ", "u"),
    (" ", " "), (" ", " "), ("°", "deg"), ("∼", "~"), ("≤", "<="), ("≥", ">="),
    ("’", "'"), ("“", '"'), ("”", '"'), ("²", "^2"), ("τ", "tau"), ("α", "alpha"),
    ("β", "beta"),
)


def xml_to_text(xml: str) -> str:
    xml = re.sub(r"<ref-list.*?</ref-list>", "\n[references removed]\n", xml, flags=re.S)
    xml = re.sub(r"<(title|label)[^>]*>", "\n\n## ", xml)
    xml = re.sub(r"</(title|p|caption|tr|sec|abstract|label|disp-formula|table-wrap-foot|fn)>", "\n", xml)
    xml = re.sub(r"<(td|th)[^>]*>", " | ", xml)
    xml = re.sub(r"<graphic[^>]*href=\"([^\"]+)\"[^>]*/?>", r" [graphic: \1] ", xml)
    xml = re.sub(r"<[^>]+>", "", xml)
    for a, b in REPLACEMENTS:
        xml = xml.replace(a, b)
    xml = re.sub(r"&#x[0-9a-fA-F]+;", "?", xml)
    lines = [" ".join(ln.split()) for ln in xml.split("\n")]
    out: list[str] = []
    for ln in lines:
        if ln or (out and out[-1]):
            out.append(ln)
    return "\n".join(out)


def curl(url: str, dest: Path) -> str:
    return subprocess.run(
        ["curl", "-sS", "-L", "-m", "75", "-A", "research-client/1.0", "-o", str(dest), "-w", "%{http_code} %{size_download}", url],
        capture_output=True, text=True,
    ).stdout


def curl_text(url: str) -> str:
    return subprocess.run(["curl", "-sS", "-m", "75", "-A", "research-client/1.0", url], capture_output=True, text=True).stdout


def title_of(xml: str) -> str:
    found = re.search(r"<article-title[^>]*>(.*?)</article-title>", xml, flags=re.S)
    return re.sub("<[^>]+>", "", found.group(1))[:110] if found else ""


def from_europe_pmc(pmcid: str, outdir: Path) -> str | None:
    raw = outdir / f"{pmcid}.epmc.xml"
    res = curl(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML", raw)
    xml = raw.read_text(errors="replace") if raw.exists() else ""
    if res.startswith("200") and "<body" in xml:
        return xml
    raw.unlink(missing_ok=True)
    return None


def from_bucket(pmcid: str, outdir: Path) -> str | None:
    bucket = "https://pmc-oa-opendata.s3.amazonaws.com"
    listing = curl_text(f"{bucket}/?list-type=2&max-keys=200&prefix={pmcid}.")
    keys = re.findall(r"<Key>([^<]+)</Key>", listing)
    if not keys:
        return None
    versions = sorted({int(k.split("/")[0].split(".")[1]) for k in keys})
    last = f"{pmcid}.{versions[-1]}"
    key = f"{last}/{last}.xml"
    if key not in keys:
        return None
    raw = outdir / f"{pmcid}.s3.xml"
    res = curl(f"{bucket}/{key}", raw)
    xml = raw.read_text(errors="replace") if raw.exists() else ""
    (outdir / f"{pmcid}.s3.keys.txt").write_text("\n".join(keys))
    if res.startswith("200") and "<body" in xml:
        return xml
    return None


def from_ncbi(pmcid: str, outdir: Path) -> str | None:
    raw = outdir / f"{pmcid}.efetch.xml"
    res = curl(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmcid.replace('PMC', '')}&rettype=xml", raw)
    xml = raw.read_text(errors="replace") if raw.exists() else ""
    if res.startswith("200") and "<body" in xml:
        return xml
    return None


def main() -> None:
    outroot = Path(sys.argv[1])
    for pmcid in sys.argv[2:]:
        outdir = outroot / pmcid
        outdir.mkdir(parents=True, exist_ok=True)
        done = outdir / f"{pmcid}.txt"
        if done.exists() and done.stat().st_size > 2000:
            print(f"{pmcid}: already there, chars={done.stat().st_size}")
            continue
        got = None
        for name, source in (("europepmc", from_europe_pmc), ("aws", from_bucket), ("ncbi", from_ncbi)):
            xml = source(pmcid, outdir)
            if xml:
                got = name
                text = xml_to_text(xml)
                done.write_text(text)
                print(f"{pmcid}: {name} chars={len(text)} | {title_of(xml)}")
                break
            time.sleep(0.5)
        if not got:
            print(f"{pmcid}: no full text from Europe PMC, the open-data bucket or NCBI efetch")
        time.sleep(0.5)


if __name__ == "__main__":
    main()
