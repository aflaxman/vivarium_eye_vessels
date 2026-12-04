"""Assemble the report: structured top parts + the reading notes as an appendix."""
from pathlib import Path

BASE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
REPORT = BASE / "research" / "depth_flow.md"
TOOLS = BASE / "tools_depth_flow"
NOTES = TOOLS / "notes_backup.md"


def main() -> None:
    text = REPORT.read_text()
    start = text.index("### N1. Campbell")
    notes = text[start:].rstrip() + "\n"
    NOTES.write_text(notes)
    parts = [(TOOLS / "top_part1.md").read_text().rstrip()]
    part2 = TOOLS / "top_part2.md"
    if part2.exists():
        parts.append(part2.read_text().rstrip())
    parts.append(
        "## 5. Appendix: reading notes, in the order of reading\n\n"
        "Each note says how the source was read (raw full text, full page through the fetch tool, or abstract only),\n"
        "who was measured and how, and where in the source each number stands.\n"
    )
    import json
    sources = json.loads((BASE / "research" / "depth_flow.sources.json").read_text())
    lines = ["", "## 6. Sources, with links (records, abstracts and PubMed Central texts retrieved through PubMed; others from the web)", ""]
    for s in sorted(sources, key=lambda e: e["citation"]):
        link = ("https://doi.org/" + s["doi"]) if s["doi"] else s["url"]
        lines.append(f"- {s['citation']} [{s['read_as']}] {link}")
    REPORT.write_text("\n\n".join(parts) + "\n" + notes + "\n".join(lines) + "\n")
    print(len(REPORT.read_text().splitlines()), "lines;", len(notes.splitlines()), "lines of notes")


if __name__ == "__main__":
    main()
