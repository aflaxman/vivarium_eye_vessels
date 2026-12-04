"""Query the public Zenodo search API and list the hits.

usage: zenodo_search.py OUT.jsonl QUERY [QUERY ...]
Uses curl (already configured for the proxy) through subprocess; reads JSON only.
"""
import json
import subprocess
import sys
import urllib.parse


def fetch(url: str) -> dict:
    out = subprocess.run(
        ["curl", "-sS", "-L", "--fail", "-m", "90", url], capture_output=True, check=False
    )
    if out.returncode != 0:
        print("  curl failed:", out.stderr.decode()[:200])
        return {}
    return json.loads(out.stdout)


def main() -> None:
    out_path = sys.argv[1]
    seen: dict[int, dict] = {}
    for query in sys.argv[2:]:
        page = 1
        total = None
        got = 0
        while True:
            url = (
                "https://zenodo.org/api/records?q="
                + urllib.parse.quote(query)
                + f"&size=25&page={page}"
            )
            data = fetch(url)
            hits = data.get("hits", {}).get("hits", [])
            total = data.get("hits", {}).get("total", 0)
            for hit in hits:
                meta = hit["metadata"]
                rec = {
                    "id": hit["id"],
                    "doi": hit.get("doi"),
                    "conceptdoi": hit.get("conceptdoi"),
                    "title": meta.get("title"),
                    "type": (meta.get("resource_type") or {}).get("type"),
                    "access": meta.get("access_right"),
                    "licence": (meta.get("license") or {}).get("id"),
                    "date": meta.get("publication_date"),
                    "creators": [c.get("name") for c in meta.get("creators", [])][:4],
                    "size_mb": round(sum(f.get("size", 0) for f in hit.get("files", [])) / 1e6, 1),
                    "files": [f.get("key") for f in hit.get("files", [])][:12],
                    "query": query,
                }
                seen.setdefault(hit["id"], rec)
            got += len(hits)
            if not hits or got >= total or page >= 8:
                break
            page += 1
        print(f"QUERY {query!r}: total={total} fetched={got}")
    with open(out_path, "w", encoding="utf-8") as handle:
        for rec in sorted(seen.values(), key=lambda r: r["id"]):
            handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("unique records:", len(seen))


if __name__ == "__main__":
    main()
