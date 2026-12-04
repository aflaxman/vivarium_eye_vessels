"""Assemble the written account of the reading from its body and the list of sources.

Usage: python -I assemble.py READING_DIR OUT_NAME
Reads notes/body.md, sources.json and claims.json; refuses a source key in the body that sources.json does not have
and counts in the body that the two tables do not bear; writes READING_DIR/OUT_NAME.
"""
import json
import re
import sys
from pathlib import Path


def links(doi: str | None) -> str:
    if not doi:
        return "no DOI"
    return "; ".join(f"[doi:{d.strip()}](https://doi.org/{d.strip()})" for d in doi.split(";"))


def main() -> None:
    reading = Path(sys.argv[1])
    body = (reading / "notes" / "body.md").read_text()
    sources = json.loads((reading / "sources.json").read_text())
    claims = json.loads((reading / "claims.json").read_text())
    keys = {row["key"] for row in sources}

    used = set(re.findall(r"\b[A-Z][A-Za-z]+\d{4}(?:DR|RVO)?\b", body))
    unknown = sorted(used - keys)
    if unknown:
        raise SystemExit(f"keys in the body without a source: {unknown}")
    counts = {
        f"`claims.json` ({len(claims)} rows, {sum(c['derived_here'] for c in claims)} of them derived)": True,
        f"`sources.json` ({len(sources)}, of which {sum(s['opened_in_this_task'] for s in sources)} were opened in this task)": True,
    }
    for phrase in counts:
        if phrase not in body:
            raise SystemExit(f"the body does not say: {phrase}")

    lines = [
        "",
        "## 9. Sources",
        "",
        "According to PubMed and Europe PMC for the bibliographic data. Sources opened in this task come first; the",
        "second list holds sources of the verified notes that are cited above without having been opened again.",
        "",
        "### Opened in this task",
        "",
    ]
    for opened in (True, False):
        if not opened:
            lines += ["", "### Cited from the verified notes, not opened again", ""]
        for row in sorted((s for s in sources if s["opened_in_this_task"] == opened), key=lambda s: s["key"].lower()):
            pmid = f" PMID {row['pmid']}." if row.get("pmid") else ""
            mark = "" if row["key"] in used else " (not cited above)"
            lines.append(f"- **{row['key']}**{mark}. {row['citation'].rstrip('.')}. {links(row.get('doi'))}.{pmid} Read: {row['read']}.")
    (reading / sys.argv[2]).write_text(body.rstrip("\n") + "\n" + "\n".join(lines) + "\n")
    print(f"wrote {reading / sys.argv[2]}: {len(body.splitlines()) + len(lines)} lines; keys cited {len(used)}; sources listed {len(sources)}")
    print("sources not cited in the body:", sorted(keys - used))


if __name__ == "__main__":
    main()
