"""Print full citations from the local PubMed store for the given PMIDs (authors exactly as PubMed has them).

Usage: python -I cite.py STORE PMID [PMID ...]
"""
import json
import sys
from pathlib import Path


def citation(article: dict) -> str:
    authors = ", ".join(f"{a.get('last_name', '')} {a.get('initials', '')}".strip() for a in article.get("authors", []))
    date = article.get("publication_date") or {}
    cit = article.get("citation") or {}
    journal = (article.get("journal") or {}).get("iso_abbreviation", "")
    place = f"{cit.get('volume', '')}({cit.get('issue', '')}):{cit.get('pages', '')}"
    ids = article.get("identifiers", {})
    return f"{authors}. {date.get('year', '')}. {article.get('title', '')} {journal} {place} | doi {ids.get('doi')} | pmid {ids.get('pmid')} | pmc {ids.get('pmc')}"


def main() -> None:
    store = json.loads(Path(sys.argv[1]).read_text())
    for pmid in sys.argv[2:]:
        print(citation(store[pmid]) if pmid in store else f"{pmid}: not in the store")


if __name__ == "__main__":
    main()
