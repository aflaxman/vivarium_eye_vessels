"""zen.py FILE...: the fields of a Zenodo record that say what it holds and under which terms."""

import html
import json
import re
import sys


def plain(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


for path in sys.argv[1:]:
    record = json.load(open(path))
    meta = record.get("metadata", {})
    print("=" * 100)
    print(path.split("/")[-1])
    print("title        :", meta.get("title"))
    print("doi          :", record.get("doi"), "| concept:", record.get("conceptdoi"))
    print("published    :", meta.get("publication_date"), "| version:", meta.get("version"))
    print("creators     :", "; ".join(c.get("name", "") for c in meta.get("creators", []))[:400])
    print("access_right :", meta.get("access_right"))
    print("licence      :", meta.get("license"))
    print("type         :", meta.get("resource_type"))
    files = record.get("files", [])
    print("files listed :", len(files))
    for f in files[:40]:
        print("    ", f.get("key"), f.get("size"))
    total = sum(f.get("size", 0) for f in files)
    print("total bytes  :", total)
    print("related      :", [(r.get("relation"), r.get("identifier")) for r in meta.get("related_identifiers", [])])
    print("references   :", [r[:160] for r in meta.get("references", [])][:6])
    print("keywords     :", meta.get("keywords"))
    print("notes        :", plain(meta.get("notes", ""))[:1500])
    print("description  :", plain(meta.get("description", ""))[:6000])
    for key in ("access_conditions", "embargo_date"):
        if meta.get(key):
            print(key, ":", plain(str(meta.get(key)))[:1500])
