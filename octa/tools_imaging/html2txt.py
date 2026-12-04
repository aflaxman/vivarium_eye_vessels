"""Flatten an HTML article page (PubMed Central and similar) to plain text, one paragraph per line.

Usage: python3 -I html2txt.py IN.html OUT.txt
Headings become '## title', table rows 'ROW: a | b', captions 'CAPTION: ...'. Regex only; input is untrusted.
"""
import html
import re
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
start = max(raw.find("<main"), 0)
article = raw.find("<article", start)
body = raw[article if article >= 0 else start :]
body = re.sub(r"<(script|style|nav|footer|header|svg|button|form)[ >].*?</\1>", " ", body, flags=re.S | re.I)
body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
body = re.sub(r"<sup[^>]*>(.*?)</sup>", r"^\1", body, flags=re.S | re.I)
body = re.sub(r"<sub[^>]*>(.*?)</sub>", r"_\1", body, flags=re.S | re.I)
body = re.sub(r"</t[dh]>\s*<t[dh][^>]*>", " | ", body, flags=re.I)
body = re.sub(r"<tr[^>]*>", "\nROW: ", body, flags=re.I)
body = re.sub(r"<h[1-6][^>]*>", "\n## ", body, flags=re.I)
body = re.sub(r"<figcaption[^>]*>", "\nCAPTION: ", body, flags=re.I)
body = re.sub(r"</(p|h[1-6]|section|figcaption|table|figure|tr|li|div)>", "\n", body, flags=re.I)
body = re.sub(r"<br\s*/?>", "\n", body, flags=re.I)
body = re.sub(r"<[^>]+>", " ", body)
body = html.unescape(body)
lines = [re.sub(r"[ \t\r\f\v ]+", " ", line).strip() for line in body.split("\n")]
lines = [line for line in lines if line]
Path(sys.argv[2]).write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"{len(lines)} lines, {sum(len(x) for x in lines)} chars -> {sys.argv[2]}")
