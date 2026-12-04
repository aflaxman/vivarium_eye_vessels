"""Print the metadata of Zenodo records (public API) and save the JSON.

usage: zenodo_record.py OUTDIR ID [ID ...]
"""
import html
import json
import os
import re
import subprocess
import sys


def main() -> None:
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    for rec_id in sys.argv[2:]:
        url = f"https://zenodo.org/api/records/{rec_id}"
        out = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", "90", url], capture_output=True)
        if out.returncode != 0:
            print("FAILED", rec_id, out.stderr.decode()[:200])
            continue
        with open(os.path.join(outdir, f"zenodo_{rec_id}.json"), "wb") as handle:
            handle.write(out.stdout)
        rec = json.loads(out.stdout)
        meta = rec["metadata"]
        print("=" * 100)
        print("ID", rec["id"], "| DOI", rec.get("doi"), "| concept", rec.get("conceptdoi"))
        print("TITLE:", meta.get("title"))
        print("CREATORS:", "; ".join(f"{c.get('name')} ({c.get('affiliation')})" for c in meta.get("creators", [])))
        print("DATE:", meta.get("publication_date"), "| ACCESS:", meta.get("access_right"), "| LICENCE:", meta.get("license"))
        print("VERSION:", meta.get("version"), "| TYPE:", meta.get("resource_type"))
        desc = html.unescape(re.sub(r"<[^>]+>", " ", meta.get("description") or ""))
        print("DESCRIPTION:", re.sub(r"\s+", " ", desc)[:6000])
        for key in ("notes", "access_conditions", "method"):
            if meta.get(key):
                print(key.upper() + ":", re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(meta[key]))))[:3000])
        print("RELATED:", [(r.get("relation"), r.get("identifier")) for r in meta.get("related_identifiers", [])])
        print("FILES:")
        for f in rec.get("files", []):
            print("   ", f.get("key"), f.get("size"), f.get("checksum"), (f.get("links") or {}).get("self"))


if __name__ == "__main__":
    main()
