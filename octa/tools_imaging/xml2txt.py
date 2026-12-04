"""Flatten a JATS full-text XML (PubMed Central / Europe PMC) to plain text, one paragraph per line.

Usage: python3 -I xml2txt.py IN.xml OUT.txt
Section titles become '## title', table rows 'ROW: a | b', captions 'CAPTION: ...'. Regex only: the
input is untrusted and is never parsed as XML.
"""
import html
import re
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
raw = re.sub(r"<\?xml[^>]*\?>|<!DOCTYPE[^>]*>", "", raw)
ref_lists = re.findall(r"<ref-list.*?</ref-list>", raw, flags=re.S)
references = " ".join(ref_lists)
body = re.sub(r"<ref-list.*?</ref-list>", " ", raw, flags=re.S)

body = re.sub(r"<xref[^>]*ref-type=\"bibr\"[^>]*>(.*?)</xref>", r"[\1]", body, flags=re.S)
body = re.sub(r"<sup>(.*?)</sup>", r"^\1", body, flags=re.S)
body = re.sub(r"<sub>(.*?)</sub>", r"_\1", body, flags=re.S)
body = re.sub(r"<(inline-formula|disp-formula)[^>]*>.*?</\1>", " [FORMULA] ", body, flags=re.S)
body = re.sub(r"</t[dh]>\s*<t[dh][^>]*>", " | ", body)
body = re.sub(r"<tr[^>]*>", "\nROW: ", body)
body = re.sub(r"<title[^>]*>", "\n## ", body)
body = re.sub(r"<(caption|label)[^>]*>", "\nCAPTION: ", body)
body = re.sub(r"<(abstract)[^>]*>", "\n## ABSTRACT\n", body)
body = re.sub(r"</(p|title|sec|caption|table-wrap|fig|tr|abstract|article-title|label)>", "\n", body)
body = re.sub(r"<[^>]+>", " ", body)
body = html.unescape(body)
lines = [re.sub(r"[ \t\r\f\v]+", " ", line).strip() for line in body.split("\n")]
lines = [line for line in lines if line]

refs = []
for i, ref in enumerate(re.findall(r"<ref[ >].*?</ref>", references, flags=re.S), start=1):
    text = html.unescape(re.sub(r"<[^>]+>", " ", ref))
    refs.append(f"REF {i}: " + re.sub(r"\s+", " ", text).strip())

Path(sys.argv[2]).write_text("\n".join(lines + ["", "## REFERENCES"] + refs) + "\n", encoding="utf-8")
print(f"{len(lines)} lines, {sum(len(x) for x in lines)} chars, {len(refs)} refs -> {sys.argv[2]}")
