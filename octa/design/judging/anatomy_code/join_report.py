"""Join the hand-written parts of the report with the table and write anatomy.md and anatomy.json."""

from __future__ import annotations

import json
from pathlib import Path

from paths import JUDGING, WORK

TEXT = Path(__file__).parent / "report_text"


def part(name: str) -> str:
    path = TEXT / name
    return path.read_text().rstrip() + "\n" if path.exists() else ""


def main() -> None:
    table = (WORK / "anatomy_table.md").read_text()
    body = part("00_head.md") + "\n" + part("10_summary.md") + "\n## The table\n" + table + "\n" + part("20_findings.md") + "\n" + part("30_claims.md") + "\n" + part("40_notes.md")
    (JUDGING / "anatomy.md").write_text(body)
    rows = json.loads((WORK / "anatomy_rows.json").read_text())
    extra_path = TEXT / "50_structured.json"
    extra = json.loads(extra_path.read_text()) if extra_path.exists() else {}
    out = {
        "written": "2026-12-03",
        "by": "anatomy judge: own code, the same for the three designs",
        "report": str(JUDGING / "anatomy.md"),
        "log": str(JUDGING / "anatomy_log.md"),
        "code": str(JUDGING / "anatomy_code"),
        "result_files": {p.stem: str(p) for p in sorted(WORK.glob("*.json")) if p.stem not in ("anatomy_rows",) and not p.stem.startswith("designers") and "kept" not in p.stem and "cut_off" not in p.stem},
        "table": rows,
    } | extra
    (JUDGING / "anatomy.json").write_text(json.dumps(out, indent=1) + "\n")
    print("anatomy.md", len(body.splitlines()), "lines;", len(rows), "rows")


if __name__ == "__main__":
    main()
