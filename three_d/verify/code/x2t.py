"""x2t.py IN.xml OUT.txt: the text of a JATS article, one paragraph, heading or table cell row per line."""

import html
import re
import sys

raw = open(sys.argv[1], "rb").read().decode("utf-8", "replace")
# keep the reference list apart: quoted passages are looked for in the body
body = raw
for tag in ("p", "title", "label", "tr", "caption", "abstract", "sec", "article-title", "ref", "kwd"):
    body = re.sub(rf"<{tag}(\s[^>]*)?>", "\n", body)
    body = re.sub(rf"</{tag}>", "\n", body)
body = re.sub(r"</t[dh]>", " | ", body)
body = re.sub(r"<[^>]+>", "", body)
body = html.unescape(body)
lines = [re.sub(r"[ \t\r\f\v    ]+", " ", ln).strip() for ln in body.split("\n")]
out = "\n".join(ln for ln in lines if ln)
open(sys.argv[2], "w").write(out + "\n")
print(sys.argv[2].split("/")[-1], len(out), "characters")
