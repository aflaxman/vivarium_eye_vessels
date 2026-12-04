"""verify_counts.md from report_src.md: a line `{{fresh|Title of a table}}` (or judge10|, all16|) is replaced by
the table of tables/<that>_all.md whose title begins so; `{{file|tables/x.md}}` by the file."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def tables(name: str) -> dict[str, str]:
    text = (HERE / "tables" / f"{name}_all.md").read_text()
    out = {}
    for block in re.split(r"\n(?=\*\*)", text):
        if block.startswith("**"):
            title = block.split("**")[1]
            out[title] = block.strip() + "\n"
    return out


cache: dict[str, dict[str, str]] = {}
lines = []
missing = 0
for line in (HERE / "report_src.md").read_text().splitlines():
    m = re.fullmatch(r"\{\{(\w+)\|(.+)\}\}", line.strip())
    if not m:
        lines.append(line)
        continue
    kind, what = m.groups()
    if kind == "file":
        lines.append((HERE / what).read_text().rstrip())
        continue
    cache.setdefault(kind, tables(kind))
    hits = [t for title, t in cache[kind].items() if title.startswith(what)]
    if len(hits) != 1:
        missing += 1
        lines.append(f"(TABLE NOT FOUND OR NOT UNIQUE: {kind}|{what}: {len(hits)})")
        print("missing", kind, what, len(hits), file=sys.stderr)
    else:
        lines.append(hits[0].rstrip())
(HERE / "verify_counts.md").write_text("\n".join(lines) + "\n")
print("verify_counts.md written;", missing, "placeholders not resolved;", len(lines), "lines")
