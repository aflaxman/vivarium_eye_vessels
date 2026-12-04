"""Extract the full text of a saved PubMed full-text result into wrapped text files.

usage: ft.py FILE OUTDIR  -> writes OUTDIR/<pmcid>.txt, prints sizes
"""
import json
import sys
import textwrap
from pathlib import Path

data = json.load(open(sys.argv[1]))
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for art in data["articles"]:
    ids = art.get("identifiers", {})
    name = ids.get("pmcid") or ids.get("pmid") or "article"
    text = art.get("full_text") or ""
    lines = []
    for para in text.split("\n"):
        if "\t" in para:
            lines.append(para)
        else:
            lines.extend(textwrap.wrap(para, 170) or [""])
    target = out / f"{name}.txt"
    target.write_text(f"TITLE: {art.get('title')}\nDOI: {ids.get('doi')} PMID: {ids.get('pmid')}\n\n" + "\n".join(lines) + "\n")
    print(target, len(text), "chars", len(lines), "lines")
