"""Query the public DataCite REST API for datasets and list the hits.

usage: datacite_search.py OUT.jsonl QUERY [QUERY ...]
"""
import json
import subprocess
import sys
import urllib.parse


def fetch(url: str) -> dict:
    out = subprocess.run(["curl", "-g", "-sS", "-L", "--fail", "-m", "120", url], capture_output=True)
    if out.returncode != 0:
        print("  curl failed:", out.stderr.decode()[:200])
        return {}
    return json.loads(out.stdout)


def main() -> None:
    out_path = sys.argv[1]
    seen: dict[str, dict] = {}
    for query in sys.argv[2:]:
        url = (
            "https://api.datacite.org/dois?query="
            + urllib.parse.quote(query)
            + "&resource-type-id=dataset&page[size]=200"
        )
        got = 0
        total = 0
        pages = 0
        while url and pages < 6:
            data = fetch(url)
            total = data.get("meta", {}).get("total", 0)
            for item in data.get("data", []):
                att = item["attributes"]
                titles = att.get("titles") or [{}]
                rec = {
                    "doi": att.get("doi"),
                    "title": (titles[0].get("title") or "")[:200],
                    "publisher": att.get("publisher"),
                    "year": att.get("publicationYear"),
                    "creators": [c.get("name") for c in (att.get("creators") or [])][:3],
                    "rights": [r.get("rightsIdentifier") or r.get("rights") for r in (att.get("rightsList") or [])],
                    "url": att.get("url"),
                    "sizes": att.get("sizes"),
                    "query": query,
                }
                seen.setdefault(rec["doi"], rec)
                got += 1
            url = data.get("links", {}).get("next")
            pages += 1
        print(f"QUERY {query!r}: total={total} fetched={got}")
    with open(out_path, "w", encoding="utf-8") as handle:
        for rec in sorted(seen.values(), key=lambda r: (str(r["publisher"]), str(r["doi"]))):
            handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("unique:", len(seen))


if __name__ == "__main__":
    main()
