"""content_answer.md from its written parts (out/answer_part_*.md) and the generated tables.

    run.sh assemble.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"


def block(text: str, title_start: str) -> str:
    """The table whose heading starts with `title_start`, from its heading to the blank line after it."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(title_start):
            j = i + 1
            while j < len(lines) and not (lines[j].strip() == "" and j > i + 2):
                j += 1
            return "\n".join(lines[i:j])
    raise SystemExit(f"no table {title_start!r}")


def main() -> None:
    tables = (OUT / "answer_tables.md").read_text()
    extras = (OUT / "analysis_extras.md").read_text() if (OUT / "analysis_extras.md").exists() else ""
    fills = {
        "@@TABLE1@@": block(tables, "#### Table 1."),
        "@@TABLE3@@": block(tables, "#### Table 3."),
        "@@TABLE2@@": "\n\n".join([block(tables, "#### Table 2a (D17 fitted)"), block(tables, "#### Table 2a (I1 fitted)"), block(tables, "#### Table 2b (D17 fitted)")]),
    }
    if "@@TABLE2C@@" in "".join(p.read_text() for p in sorted(OUT.glob("answer_part_*.md"))):
        fills["@@TABLE2C@@"] = block(tables, "#### Table 2c (D17 fitted)")
    if "@@TABLE2D@@" in "".join(p.read_text() for p in sorted(OUT.glob("answer_part_*.md"))):
        fills["@@TABLE2D@@"] = block(tables, "#### Table 2d (D17 fitted)") + "\n\n" + block(tables, "#### Table 2d (I1 fitted)")
    if extras:
        parts = extras.split("\n### ")
        fills["@@EXTRAS@@"] = "#### Table 4. " + parts[0].lstrip("# ").strip()
        if len(parts) > 1:
            fills["@@BLUR@@"] = "#### Table 5. " + parts[1].strip()
    text = "\n".join(p.read_text().rstrip() + "\n" for p in sorted(OUT.glob("answer_part_*.md")))
    for key, value in fills.items():
        text = text.replace(key, value)
    left = re.findall(r"@@[A-Z0-9_]+@@", text)
    if left:
        raise SystemExit(f"placeholders left: {sorted(set(left))}")
    (HERE.parent / "content_answer.md").write_text(text)
    print("written", HERE.parent / "content_answer.md", len(text.splitlines()), "lines")


if __name__ == "__main__":
    main()
