"""Fetch the full text of open articles for the re-reading, one new directory per article.

Usage: python -I get.py OUTROOT PMCID [PMCID ...]
Order tried: Europe PMC REST (fullTextXML), NCBI efetch, the PMC open-data bucket.
Only the article identifier is sent. A text rendering keeps table cells apart with " | ".
Resumable: an article whose text is already there is skipped.
"""
import html
import re
import subprocess
import sys
import time
from pathlib import Path

AGENT = "literature-check/1.0"


def render(xml: str) -> str:
    xml = re.sub(r"<ref-list.*?</ref-list>", "\n[references removed]\n", xml, flags=re.S)
    xml = re.sub(r"<(title|label)[^>]*>", "\n\n## ", xml)
    xml = re.sub(r"</(title|p|caption|tr|sec|abstract|label|disp-formula|table-wrap-foot|fn|thead)>", "\n", xml)
    xml = re.sub(r"<(td|th)[^>]*>", " | ", xml)
    xml = re.sub(r"<graphic[^>]*href=\"([^\"]+)\"[^>]*/?>", r" [graphic: \1] ", xml)
    xml = re.sub(r"<sup>([^<]*)</sup>", r"^\1", xml)
    xml = re.sub(r"<sub>([^<]*)</sub>", r"_\1", xml)
    xml = re.sub(r"<[^>]+>", "", xml)
    xml = html.unescape(xml)
    for a, b in (("±", "+-"), ("–", "-"), ("−", "-"), ("×", "x"), ("μ", "u"), ("µ", "u"),
                 (" ", " "), (" ", " "), (" ", " "), ("°", "deg"), ("∼", "~"), ("≤", "<="),
                 ("≥", ">="), ("’", "'"), ("“", '"'), ("”", '"'), ("²", "^2")):
        xml = xml.replace(a, b)
    out: list[str] = []
    for line in xml.split("\n"):
        line = " ".join(line.split())
        if line or (out and out[-1]):
            out.append(line)
    return "\n".join(out)


def curl(url: str, dest: Path) -> str:
    done = subprocess.run(
        ["curl", "-sS", "-L", "-m", "90", "-A", AGENT, "-o", str(dest), "-w", "%{http_code} %{size_download}", url],
        capture_output=True, text=True,
    )
    return done.stdout + (" ERR " + done.stderr.strip()[:200] if done.stderr.strip() else "")


def curl_text(url: str) -> str:
    return subprocess.run(["curl", "-sS", "-m", "90", "-A", AGENT, url], capture_output=True, text=True).stdout


def europe_pmc(pmcid: str, outdir: Path) -> tuple[str | None, str]:
    raw = outdir / f"{pmcid}.epmc.xml"
    res = curl(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML", raw)
    xml = raw.read_text(errors="replace") if raw.exists() else ""
    if res.startswith("200") and "<body" in xml:
        return xml, res
    raw.unlink(missing_ok=True)
    return None, res


def ncbi(pmcid: str, outdir: Path) -> tuple[str | None, str]:
    raw = outdir / f"{pmcid}.efetch.xml"
    res = curl(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmcid.replace('PMC', '')}&rettype=xml", raw)
    xml = raw.read_text(errors="replace") if raw.exists() else ""
    if res.startswith("200") and "<body" in xml:
        return xml, res
    return None, res


def bucket(pmcid: str, outdir: Path) -> tuple[str | None, str]:
    base = "https://pmc-oa-opendata.s3.amazonaws.com"
    keys = re.findall(r"<Key>([^<]+)</Key>", curl_text(f"{base}/?list-type=2&max-keys=200&prefix={pmcid}."))
    if not keys:
        return None, "no keys"
    versions = sorted({int(k.split("/")[0].split(".")[1]) for k in keys})
    last = f"{pmcid}.{versions[-1]}"
    key = f"{last}/{last}.xml"
    (outdir / f"{pmcid}.s3.keys.txt").write_text("\n".join(keys))
    if key not in keys:
        return None, "no xml key"
    raw = outdir / f"{pmcid}.s3.xml"
    res = curl(f"{base}/{key}", raw)
    xml = raw.read_text(errors="replace") if raw.exists() else ""
    if res.startswith("200") and "<body" in xml:
        return xml, res
    return None, res


def main() -> None:
    outroot = Path(sys.argv[1])
    for pmcid in sys.argv[2:]:
        outdir = outroot / pmcid
        outdir.mkdir(parents=True, exist_ok=True)
        text_file = outdir / f"{pmcid}.txt"
        if text_file.exists() and text_file.stat().st_size > 2000:
            print(f"{pmcid}: already there, chars={text_file.stat().st_size}")
            continue
        notes = []
        for name, source in (("ncbi", ncbi), ("europepmc", europe_pmc), ("bucket", bucket)):
            xml, res = source(pmcid, outdir)
            notes.append(f"{name}:{res}")
            if xml:
                text = render(xml)
                text_file.write_text(text)
                title = re.search(r"<article-title[^>]*>(.*?)</article-title>", xml, flags=re.S)
                shown = re.sub("<[^>]+>", "", title.group(1))[:100] if title else ""
                print(f"{pmcid}: {name} chars={len(text)} | {shown}")
                break
            time.sleep(0.4)
        else:
            print(f"{pmcid}: NOT FETCHED ({'; '.join(notes)})")


if __name__ == "__main__":
    main()
