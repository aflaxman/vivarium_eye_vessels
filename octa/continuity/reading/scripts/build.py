"""Build sources.json and claims.json of the reading from the working records.

Usage: python -I build.py READING_DIR RESEARCH_DIR
Reads notes/sources.jsonl, notes/sources_add.jsonl (replaces by key), notes/sources_held.jsonl (sources of the
verified notes that were not opened again; citation and PubMed id are taken from RESEARCH_DIR/*.sources.json by DOI)
and notes/claims.jsonl. Writes sources.json, claims.json and notes/structured_claims.json and prints what it found.
"""
import glob
import json
import re
import sys
from pathlib import Path

READ_CLASSES = ("full text", "abstract", "figure", "secondary")


def rows_of(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []


def read_class(text: str) -> str:
    low = text.lower()
    if "page extract" in low or low.startswith("not opened"):
        return "secondary"
    if low.startswith("full text"):
        return "full text"
    if low.startswith("abstract"):
        return "abstract"
    raise SystemExit(f"cannot class the reading: {text}")


def short_name(citation: str, doi: str | None, pmid: str | None) -> str:
    surname = re.split(r"[ ,]", citation.strip())[0]
    year = re.search(r"\b(19[5-9]\d|20[0-4]\d)\b", citation)
    many = "," in citation.split(".")[0] or "," in citation[: citation.find(year.group(0))] if year else True
    label = f"{surname} et al. {year.group(0)}" if many and year else f"{surname} {year.group(0) if year else ''}"
    ident = f"doi:{doi}" if doi else (f"pmid:{pmid}" if pmid else "no identifier")
    return f"{label} ({ident})"


def main() -> None:
    reading, research = Path(sys.argv[1]), Path(sys.argv[2])
    notes = reading / "notes"
    opened: dict[str, dict] = {}
    for row in rows_of(notes / "sources.jsonl") + rows_of(notes / "sources_add.jsonl"):
        opened[row["key"]] = row

    held_by_doi: dict[str, dict] = {}
    for name in sorted(glob.glob(str(research / "*.sources.json"))):
        for item in json.loads(Path(name).read_text()):
            doi = (item.get("doi") or "").lower()
            fuller = "full" in (item.get("read_as") or "").lower() and "full" not in (held_by_doi.get(doi, {}).get("read_as") or "").lower()
            if doi and (doi not in held_by_doi or fuller):
                held_by_doi[doi] = {**item, "list": Path(name).name}

    sources: list[dict] = []
    for row in opened.values():
        sources.append(
            {
                "key": row["key"],
                "citation": row["citation"],
                "doi": row.get("doi"),
                "pmid": row.get("pmid"),
                "pmcid": row.get("pmcid"),
                "opened_in_this_task": True,
                "held_in_verified_notes": bool(row.get("held_before")),
                "read": row["read"],
                "read_class": read_class(row["read"]),
                "questions": row.get("questions", []),
                "summary": row["summary"],
            }
        )
    unresolved = []
    for row in rows_of(notes / "sources_held.jsonl"):
        if row["key"] in opened:
            raise SystemExit(f"held key also opened: {row['key']}")
        item = held_by_doi.get(row["doi"].lower())
        if item is None:
            unresolved.append(row["key"])
            continue
        sources.append(
            {
                "key": row["key"],
                "citation": item["citation"],
                "doi": item.get("doi"),
                "pmid": item.get("pmid") or None,
                "pmcid": None,
                "opened_in_this_task": False,
                "held_in_verified_notes": True,
                "read": f"not opened in this task; taken from the verified notes ({item['list']}: {item.get('read_as') or 'reading not stated'})",
                "read_class": "secondary",
                "questions": row.get("questions", []),
                "summary": row["taken"],
            }
        )
    by_key = {row["key"]: row for row in sources}
    (reading / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=1) + "\n")

    claims, structured, problems = [], [], []
    for row in rows_of(notes / "claims.jsonl"):
        missing = [key for key in row["sources"] if key not in by_key]
        if missing:
            problems.append(f"{row['id']}: unknown sources {missing}")
            continue
        if row["read"] not in READ_CLASSES:
            problems.append(f"{row['id']}: read {row['read']}")
        best = [by_key[key]["read_class"] for key in row["sources"]]
        if row["read"] == "full text" and "full text" not in best:
            problems.append(f"{row['id']}: says full text, sources are {best}")
        source = "; ".join(short_name(by_key[k]["citation"], by_key[k]["doi"], by_key[k]["pmid"]) for k in row["sources"])
        claim = ("[derived here] " if row.get("derived") else "") + row["claim"]
        claims.append(
            {
                "id": row["id"],
                "claim": row["claim"],
                "number": row["number"],
                "source": source,
                "source_keys": row["sources"],
                "read": row["read"],
                "derived_here": bool(row.get("derived")),
                "bears_on": row["bears_on"],
            }
        )
        structured.append({"claim": claim, "number": row["number"], "source": source, "read": row["read"], "bears_on": row["bears_on"]})
    (reading / "claims.json").write_text(json.dumps(claims, ensure_ascii=False, indent=1) + "\n")
    (notes / "structured_claims.json").write_text(json.dumps(structured, ensure_ascii=False) + "\n")

    used = {key for row in claims for key in row["source_keys"]}
    print(f"sources: {len(sources)} ({sum(s['opened_in_this_task'] for s in sources)} opened in this task)")
    for name in READ_CLASSES:
        print(f"  sources read as {name}: {sum(s['read_class'] == name for s in sources)}")
    print(f"claims: {len(claims)}; derived here: {sum(c['derived_here'] for c in claims)}")
    for name in READ_CLASSES:
        print(f"  claims read as {name}: {sum(c['read'] == name for c in claims)}")
    print("unresolved held sources:", unresolved)
    print("problems:", problems)
    print("opened sources without a claim:", sorted(k for k, s in by_key.items() if s["opened_in_this_task"] and k not in used))
    print("held sources without a claim:", sorted(k for k, s in by_key.items() if not s["opened_in_this_task"] and k not in used))


if __name__ == "__main__":
    main()
