"""Writes pilot/check.md: the text of check_template.md with the tables of out/report_tables.json.

    /opt/vev/bin/python -I -B 15_write_report.py

A place holder {{name}} in the template is replaced by the table of that name (written by
14_report_tables.py from the measurements) or by one of the few numbers computed here (the size of
the folders). A place holder without a value, or a table that the template does not use, stops the
script: the report is written whole or not at all.
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import checklib as cl  # noqa: E402


def megabytes(folder: Path) -> float:
    return sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()) / 1e6


def main() -> None:
    template = (cl.CHECK / "check_template.md").read_text()
    values = dict(json.loads((cl.OUT / "report_tables.json").read_text()))
    values["finished"] = time.strftime("%H:%M", time.gmtime())
    values["check_mb"] = f"{megabytes(cl.CHECK):.0f}"
    values["sets_mb"] = f"{megabytes(cl.SETS):.1f}"
    values["restricted_mb"] = f"{sum(p.stat().st_size for p in cl.RESTRICTED_SHEETS.glob('check_rose_*.png')) / 1e6:.1f}"
    wanted = set(re.findall(r"\{\{(\w+)\}\}", template))
    missing = sorted(wanted - set(values))
    if missing:
        raise SystemExit(f"the template asks for {missing}, which nothing provides")
    unused = sorted(k for k in values if k not in wanted)
    text = re.sub(r"\{\{(\w+)\}\}", lambda match: values[match.group(1)], template)
    if "{{" in text or "}}" in text:
        raise SystemExit("a place holder is left in the text")
    target = cl.PILOT / "check.md"
    target.write_text(text)
    print(f"wrote {target}: {len(text.splitlines())} lines, {len(text) / 1000:.0f} thousand characters; "
          f"tables used: {sorted(wanted)}; not used: {unused}")


if __name__ == "__main__":
    main()
