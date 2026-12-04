"""Summarize a saved PubMed metadata result. usage: meta.py FILE [abs] [pmid,pmid]"""
import json
import sys

path = sys.argv[1]
show_abs = len(sys.argv) > 2 and sys.argv[2] == "abs"
only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
data = json.load(open(path))
for art in data["articles"]:
    ids = art.get("identifiers", {})
    if only and ids.get("pmid") not in only:
        continue
    authors = art.get("authors") or []
    names = ", ".join(f"{a.get('last_name','')} {a.get('initials','')}" for a in authors[:6])
    if len(authors) > 6:
        names += ", et al"
    cit = art.get("citation") or {}
    print(
        f"PMID {ids.get('pmid')} | PMC {ids.get('pmc')} | DOI {ids.get('doi')}\n"
        f"  {names}. {art.get('title')} {art.get('journal',{}).get('iso_abbreviation')} "
        f"{art.get('publication_date')} {json.dumps(cit)}"
    )
    if show_abs:
        print("  ABSTRACT:", art.get("abstract"))
    print()
