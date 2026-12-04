"""Search figshare through its public API (POST /articles/search).

usage: figshare_search.py OUT.jsonl QUERY [QUERY ...]
"""
import json
import subprocess
import sys


def search(query: str, page: int) -> list:
    body = json.dumps({"search_for": query, "page": page, "page_size": 100, "item_type": 3})
    out = subprocess.run(
        [
            "curl", "-sS", "-L", "--fail", "-m", "120", "-X", "POST",
            "-H", "Content-Type: application/json", "--data", body,
            "https://api.figshare.com/v2/articles/search",
        ],
        capture_output=True,
    )
    if out.returncode != 0:
        print("  curl failed:", out.stderr.decode()[:200])
        return []
    return json.loads(out.stdout)


def main() -> None:
    seen: dict[int, dict] = {}
    for query in sys.argv[2:]:
        got = 0
        for page in range(1, 6):
            hits = search(query, page)
            for hit in hits:
                seen.setdefault(
                    hit["id"],
                    {
                        "id": hit["id"],
                        "doi": hit.get("doi"),
                        "title": hit.get("title"),
                        "type": hit.get("defined_type_name"),
                        "date": hit.get("published_date"),
                        "url": hit.get("url_public_html"),
                        "query": query,
                    },
                )
            got += len(hits)
            if len(hits) < 100:
                break
        print(f"QUERY {query!r}: fetched={got}")
    with open(sys.argv[1], "w", encoding="utf-8") as handle:
        for rec in sorted(seen.values(), key=lambda r: r["id"]):
            handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("unique:", len(seen))


if __name__ == "__main__":
    main()
