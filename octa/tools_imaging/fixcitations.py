"""Rebuild the citation of every source that has a PMID from NCBI esummary (authors, year, title, journal, volume, pages).

Usage: python3 fixcitations.py SOURCES.json SUMMARY.json   (SUMMARY.json = esummary retmode=json for all PMIDs)
"""
import json
import sys

sources = json.load(open(sys.argv[1]))
summary = json.load(open(sys.argv[2]))["result"]
changed = 0
for source in sources:
    pmid = source.get("pmid", "")
    if not pmid or pmid not in summary:
        continue
    record = summary[pmid]
    authors = ", ".join(a["name"] for a in record.get("authors", []) if a.get("authtype", "Author") == "Author")
    year = record.get("pubdate", "")[:4]
    title = record.get("title", "").rstrip(".")
    volume = record.get("volume", "")
    issue = record.get("issue", "")
    pages = record.get("pages", "")
    where = record.get("source", "")
    if volume:
        where += " " + volume + (f"({issue})" if issue else "") + (f":{pages}" if pages else "")
    citation = f"{authors}. {year}. {title}. {where}"
    if record.get("booktitle"):
        citation += f" (in: {record['booktitle']})"
    if citation != source["citation"]:
        changed += 1
    source["citation"] = citation
    doi = [i["value"] for i in record.get("articleids", []) if i["idtype"] == "doi"]
    if doi and not source.get("doi"):
        source["doi"] = doi[0]
json.dump(sources, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
print(len(sources), "sources;", changed, "citations rebuilt from PubMed")
