#!/bin/bash
# Usage: meta.sh PMID[,PMID...]  -> one line per article from NCBI esummary: pmid | pmcid | authors | year | title | journal vol:pages | doi
ids="$1"
curl -sS -m 60 "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id=${ids}&retmode=json" | python3 -I -c '
import json,sys
d=json.load(sys.stdin)["result"]
for uid in d.get("uids",[]):
    r=d[uid]
    au=[a["name"] for a in r.get("authors",[])]
    aus=", ".join(au[:3])+(" et al." if len(au)>3 else "")
    ids={i["idtype"]:i["value"] for i in r.get("articleids",[])}
    print(" | ".join([uid, ids.get("pmc","-"), aus, r.get("pubdate","")[:4], r.get("title","")[:150], "%s %s:%s"%(r.get("source",""),r.get("volume",""),r.get("pages","")), ids.get("doi","")]))
'
