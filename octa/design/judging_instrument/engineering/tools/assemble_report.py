"""Assemble engineering.md from report_parts/ (in the order of the file names).

    python -I -B assemble_report.py PARTS_DIR TABLES_DIR OUT.md

A line `@@TABLE name@@` is replaced by TABLES_DIR/name.md. Fails if a placeholder in capitals
(SPREAD_PHYSICS and the like) or an unknown table is left.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def main() -> None:
    parts, tables, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    text = []
    for path in sorted(parts.glob("*.md")):
        body = path.read_text().rstrip("\n")
        for name in re.findall(r"^@@TABLE (\w+)@@$", body, flags=re.M):
            table = tables / f"{name}.md"
            if not table.exists():
                raise SystemExit(f"{path.name}: table {name} is missing")
            body = body.replace(f"@@TABLE {name}@@", table.read_text().rstrip("\n"))
        left = re.findall(r"\b(?:DISC_SENTENCE|CACHE_SENTENCE|COST_PHYSICS|COST_EXPORT|SPREAD_PHYSICS|SPREAD_EXPORT|ASIS_PHYSICS_TEXT|ASIS_EXPORT_TEXT|TODO|XXX)\b|@@", body)
        if left:
            raise SystemExit(f"{path.name}: placeholders left: {sorted(set(left))}")
        text.append(body)
    out.write_text("\n\n".join(text) + "\n")
    whole = out.read_text()
    print(out, len(whole.splitlines()), "lines", len(whole), "characters", len(sorted(parts.glob('*.md'))), "parts")


if __name__ == "__main__":
    main()
