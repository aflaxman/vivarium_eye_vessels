"""List the articles of a saved PubMed metadata result, or print chosen abstracts, and keep them in a local store.

Usage: python -I meta.py STORE RESULT_FILE [list | abs PMID ... | absall]
Every article of RESULT_FILE is added to STORE (a JSON file keyed by PMID) so that citations and abstracts can be
quoted later without another request.
"""
import json
import sys
from pathlib import Path


def short(article: dict) -> str:
    ids = article.get("identifiers", {})
    authors = article.get("authors", [])
    first = authors[0].get("last_name", "?") if authors else "?"
    year = (article.get("publication_date") or {}).get("year") or article.get("year") or ""
    if not year:
        for key in ("pub_date", "date", "published"):
            if article.get(key):
                year = str(article[key])[:4]
                break
    journal = (article.get("journal") or {}).get("iso_abbreviation", "")
    return f"{ids.get('pmid')} | {first} {year} | {journal} | {article.get('title', '')[:150]} | pmc={ids.get('pmc')} | doi={ids.get('doi')}"


def main() -> None:
    store_path = Path(sys.argv[1])
    data = json.loads(Path(sys.argv[2]).read_text())
    store = json.loads(store_path.read_text()) if store_path.exists() else {}
    for article in data["articles"]:
        store[article["identifiers"]["pmid"]] = article
    store_path.write_text(json.dumps(store))
    mode = sys.argv[3] if len(sys.argv) > 3 else "list"
    if mode == "list":
        for article in data["articles"]:
            print(short(article))
    else:
        wanted = set(sys.argv[4:]) if mode == "abs" else {a["identifiers"]["pmid"] for a in data["articles"]}
        for article in data["articles"]:
            if article["identifiers"]["pmid"] in wanted:
                print("=====", short(article))
                print(article.get("abstract", "(no abstract)"))


if __name__ == "__main__":
    main()
