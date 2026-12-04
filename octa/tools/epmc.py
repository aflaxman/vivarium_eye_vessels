"""Download the open full text of a PMC article from Europe PMC and write it as plain text.

usage: epmc.py PMCID [PMCID ...]   -> OUT/<PMCID>.txt, prints an outline with line numbers
"""
import re
import subprocess
import sys
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path

OUT = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b"
    "/scratchpad/octa/research/fulltext"
)
OUT.mkdir(parents=True, exist_ok=True)


def text_of(node: ET.Element) -> str:
    return re.sub(r"\s+", " ", "".join(node.itertext())).strip()


def table_rows(table: ET.Element) -> list[str]:
    rows = []
    for tr in table.iter("tr"):
        cells = [text_of(c) for c in tr if c.tag in ("td", "th")]
        rows.append(" | ".join(cells))
    return rows


def walk(node: ET.Element, lines: list[str], depth: int = 0) -> None:
    for child in node:
        tag = child.tag
        if tag == "title":
            lines.append("")
            lines.append("#" * (depth + 1) + " " + text_of(child))
        elif tag == "p":
            lines.extend(textwrap.wrap(text_of(child), 170) or [""])
            lines.append("")
        elif tag == "sec":
            walk(child, lines, depth + 1)
        elif tag in ("fig", "table-wrap"):
            label = child.find("label")
            cap = child.find("caption")
            head = (text_of(label) if label is not None else tag) + ": " + (text_of(cap) if cap is not None else "")
            lines.append("")
            lines.extend(textwrap.wrap("[" + head + "]", 170))
            if tag == "table-wrap":
                for table in child.iter("table"):
                    lines.extend(table_rows(table))
                foot = child.find("table-wrap-foot")
                if foot is not None:
                    lines.extend(textwrap.wrap("(foot) " + text_of(foot), 170))
            lines.append("")
        elif tag in ("list", "boxed-text", "disp-quote", "supplementary-material", "fig-group", "table-wrap-group"):
            walk(child, lines, depth)
        elif tag == "list-item":
            lines.extend(textwrap.wrap("- " + text_of(child), 170))
        else:
            walk(child, lines, depth)


for pmcid in sys.argv[1:]:
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
    raw = subprocess.run(
        ["curl", "-sS", "-L", "-m", "90", "-A", "research-client/1.0", url], capture_output=True
    ).stdout
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as error:
        print(pmcid, "no XML:", error, raw[:200])
        continue
    lines: list[str] = []
    title = root.find(".//article-title")
    lines.append("TITLE: " + (text_of(title) if title is not None else "?"))
    for aid in root.iter("article-id"):
        lines.append(f"{aid.get('pub-id-type')}: {aid.text}")
    abstract = root.find(".//abstract")
    if abstract is not None:
        lines.append("")
        lines.append("# ABSTRACT")
        walk(abstract, lines, 1)
    body = root.find(".//body")
    if body is not None:
        walk(body, lines, 0)
    else:
        lines.append("(no body in the XML)")
    floats = root.find(".//floats-group")
    if floats is not None:
        lines.append("")
        lines.append("# FLOATS")
        walk(floats, lines, 1)
    target = OUT / f"{pmcid}.txt"
    target.write_text("\n".join(lines) + "\n")
    print(f"{target} {len(lines)} lines")
    for number, line in enumerate(lines, 1):
        if line.startswith("#") or line.startswith("[Table") or line.startswith("[table"):
            print(f"  {number}: {line[:150]}")
