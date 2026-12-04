"""Print one citation line per PubMed id from the two local stores (PubMed metadata, Europe PMC records).

Usage: python -I cite2.py PUBMED_STORE EPMC_STORE PMID [PMID ...]
"""
import json
import sys
from pathlib import Path


def from_pubmed(rec: dict) -> str:
    authors = ", ".join(f"{a.get('last_name', '')} {a.get('initials', '')}".strip() for a in rec.get("authors", []))
    cit = rec.get("citation", {})
    year = rec.get("publication_date", {}).get("year", "")
    ids = rec.get("identifiers", {})
    place = f"{cit.get('volume', '')}({cit.get('issue', '')}):{cit.get('pages', '')}"
    return (f"{authors}. {year}. {rec.get('title', '')} {rec.get('journal', {}).get('iso_abbreviation', '')} {place}"
            f" | doi {ids.get('doi')} | pmid {ids.get('pmid')} | pmc {ids.get('pmc')}")


def from_epmc(rec: dict) -> str:
    info = rec.get("journalInfo", {})
    place = f"{info.get('volume', '')}({info.get('issue', '')}):{rec.get('pageInfo', '')}"
    return (f"{rec.get('authorString', '')} {rec.get('pubYear', '')}. {rec.get('title', '')} "
            f"{info.get('journal', {}).get('isoabbreviation', '')} {place}"
            f" | doi {rec.get('doi')} | pmid {rec.get('pmid')} | pmc {rec.get('pmcid')}")


def main() -> None:
    pubmed = json.loads(Path(sys.argv[1]).read_text())
    epmc = json.loads(Path(sys.argv[2]).read_text())
    for pmid in sys.argv[3:]:
        if pmid in epmc:
            print("E", from_epmc(epmc[pmid]))
        elif pmid in pubmed:
            print("P", from_pubmed(pubmed[pmid]))
        else:
            print("-", pmid, "in neither store")


if __name__ == "__main__":
    main()
