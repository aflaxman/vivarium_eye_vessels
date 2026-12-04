"""Metadata and abstracts from the Europe PMC REST service, kept in a local store so that nothing is quoted from memory.

Usage:
  python -I epmc.py STORE get PMID [PMID ...]        fetch records by PubMed id, print one line each
  python -I epmc.py STORE abs PMID [PMID ...]        print the stored abstracts (fetching what is missing)
  python -I epmc.py STORE cite PMID [PMID ...]       print full citations
  python -I epmc.py STORE search "QUERY" [N]         search Europe PMC (titles, abstracts, open full text), print N hits
Only ids or the literature query itself are sent.
"""
import json
import subprocess
import sys
import urllib.parse
from pathlib import Path

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"


def call(query: str, size: int = 25) -> list[dict]:
    url = f"{BASE}?query={urllib.parse.quote(query)}&resultType=core&format=json&pageSize={size}"
    out = subprocess.run(["curl", "-sS", "-m", "60", "-A", "research-client/1.0", url], capture_output=True, text=True).stdout
    try:
        return json.loads(out).get("resultList", {}).get("result", [])
    except json.JSONDecodeError:
        return []


def line(rec: dict) -> str:
    authors = rec.get("authorString", "")
    first = authors.split(",")[0] if authors else "?"
    return (f"{rec.get('pmid') or rec.get('id')} | {first} {rec.get('pubYear', '')} | {rec.get('journalInfo', {}).get('journal', {}).get('isoabbreviation', '')}"
            f" | {rec.get('title', '')[:140]} | pmc={rec.get('pmcid')} | oa={rec.get('isOpenAccess')} | doi={rec.get('doi')}")


def cite(rec: dict) -> str:
    info = rec.get("journalInfo", {})
    journal = info.get("journal", {}).get("isoabbreviation", "")
    place = f"{info.get('volume', '')}({info.get('issue', '')}):{rec.get('pageInfo', '')}"
    return (f"{rec.get('authorString', '')} {rec.get('pubYear', '')}. {rec.get('title', '')} {journal} {place}"
            f" | doi {rec.get('doi')} | pmid {rec.get('pmid')} | pmc {rec.get('pmcid')}")


def main() -> None:
    store_path = Path(sys.argv[1])
    store = json.loads(store_path.read_text()) if store_path.exists() else {}
    mode = sys.argv[2]
    if mode == "search":
        size = int(sys.argv[4]) if len(sys.argv) > 4 else 25
        hits = call(sys.argv[3], size)
        for rec in hits:
            if rec.get("pmid"):
                store[rec["pmid"]] = rec
            print(line(rec))
        print(f"({len(hits)} shown)")
    else:
        for pmid in sys.argv[3:]:
            if pmid not in store:
                hits = call(f"EXT_ID:{pmid} AND SRC:MED", 1)
                if hits:
                    store[pmid] = hits[0]
            rec = store.get(pmid)
            if not rec:
                print(f"{pmid}: not found")
            elif mode == "get":
                print(line(rec))
            elif mode == "cite":
                print(cite(rec))
            else:
                print("=====", line(rec))
                print(rec.get("abstractText", "(no abstract)"))
    store_path.write_text(json.dumps(store))


if __name__ == "__main__":
    main()
