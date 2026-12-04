"""List pmid | pmc | first author year journal | title of a saved PubMed metadata result.

usage: titles.py FILE [abs PMID,PMID]
"""
import json
import sys

data = json.load(open(sys.argv[1]))
want = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else set()
for art in data["articles"]:
    ids = art.get("identifiers", {})
    authors = art.get("authors") or []
    first = authors[0]["last_name"] if authors else "?"
    year = (art.get("publication_date") or {}).get("year")
    cit = art.get("citation") or {}
    print(
        f"{ids.get('pmid')} | {ids.get('pmc')} | {first} {year} {art.get('journal',{}).get('iso_abbreviation')} "
        f"{cit.get('volume')}:{cit.get('pages')} | doi {ids.get('doi')} | {art.get('title')[:140]}"
    )
    if ids.get("pmid") in want:
        print("   ABS:", art.get("abstract"))
