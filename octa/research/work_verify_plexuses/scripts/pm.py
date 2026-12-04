"""PubMed helpers through NCBI E-utilities.

python -I pm.py search "QUERY" [N]     -> PMIDs with year, journal, title (and logs the search)
python -I pm.py sum PMID [PMID ...]    -> one line per PMID
python -I pm.py abs OUTDIR PMID [...]  -> saves abstracts as text files in OUTDIR/pubmed_<pmid>/ and prints them
"""
import json
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
LOG = Path(__file__).resolve().parent.parent / "search_log.jsonl"


def get(url: str) -> str:
    time.sleep(0.4)
    return subprocess.run(["curl", "-sS", "-L", "-m", "60", "-A", "research-client/1.0", url], capture_output=True, text=True).stdout


def summaries(pmids: list[str]) -> list[str]:
    if not pmids:
        return []
    raw = get(BASE + "esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(pmids))
    try:
        res = json.loads(raw)["result"]
    except Exception:
        return [f"(esummary failed: {raw[:200]})"]
    lines = []
    for p in pmids:
        r = res.get(p, {})
        first = (r.get("authors") or [{}])[0].get("name", "")
        doi = next((a["value"] for a in r.get("articleids", []) if a.get("idtype") == "doi"), "")
        pmc = next((a["value"] for a in r.get("articleids", []) if a.get("idtype") == "pmc"), "")
        lines.append(f"{p} | {r.get('pubdate', '')[:4]} | {r.get('source', '')} | {first} | {r.get('title', '')[:170]} | doi {doi} | {pmc}")
    return lines


def main() -> None:
    cmd = sys.argv[1]
    if cmd == "search":
        query = sys.argv[2]
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
        raw = get(BASE + "esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax=%d&term=%s" % (n, urllib.parse.quote(query)))
        res = json.loads(raw)["esearchresult"]
        ids = res.get("idlist", [])
        print(f"QUERY: {query}\nTOTAL: {res.get('count')}  shown: {len(ids)}")
        for line in summaries(ids):
            print(line)
        with LOG.open("a") as fh:
            fh.write(json.dumps({"tool": "PubMed E-utilities esearch (curl)", "query": query, "results": int(res.get("count", 0)), "shown": ids}) + "\n")
    elif cmd == "sum":
        for line in summaries(sys.argv[2:]):
            print(line)
    elif cmd == "abs":
        out = Path(sys.argv[2])
        for p in sys.argv[3:]:
            d = out / f"pubmed_{p}"
            d.mkdir(parents=True, exist_ok=True)
            txt = get(BASE + f"efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id={p}")
            (d / f"{p}.txt").write_text(txt)
            print(f"===== PMID {p}\n{txt.strip()}\n")


if __name__ == "__main__":
    main()
