"""findings.md from work/findings_template.md: a line {{include PATH [drop-title] [from "TEXT"] [to "TEXT"]}} is replaced by
the file (its headings pushed down by LEVEL = the number after 'level', default 2).   python jd_assemble.py"""
import re
import shlex
from pathlib import Path

J = Path(__file__).resolve().parents[1]
out = []
for line in (J / "work" / "findings_template.md").read_text().splitlines():
    m = re.match(r"\{\{include (.+)\}\}", line.strip())
    if not m:
        out.append(line)
        continue
    args = shlex.split(m.group(1))
    text = (J / args[0]).read_text().splitlines()
    level = int(args[args.index("level") + 1]) if "level" in args else 2
    if "from" in args:
        start = args[args.index("from") + 1]
        i = next((k for k, t in enumerate(text) if start in t), 0)
        text = text[i:]
    if "to" in args:
        end = args[args.index("to") + 1]
        i = next((k for k, t in enumerate(text) if end in t and k > 0), len(text))
        text = text[:i]
    if "drop-title" in args and text and text[0].startswith("# "):
        text = text[1:]
    for t in text:
        if t.startswith("#"):
            t = "#" * level + t
        out.append(t)
(J / "findings.md").write_text("\n".join(out) + "\n")
print("findings.md:", len(out), "lines")
