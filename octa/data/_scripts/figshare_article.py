"""Print metadata of figshare articles through the public API and save the JSON.

usage: figshare_article.py OUTDIR ID [ID ...]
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
    for art_id in sys.argv[2:]:
        url = f"https://api.figshare.com/v2/articles/{art_id}"
        out = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", "90", url], capture_output=True)
        if out.returncode != 0:
            print("FAILED", art_id, out.stderr.decode()[:200])
            continue
        with open(os.path.join(outdir, f"figshare_{art_id}.json"), "wb") as handle:
            handle.write(out.stdout)
        rec = json.loads(out.stdout)
        print("=" * 100)
        print("ID", rec.get("id"), "| DOI", rec.get("doi"), "| version", rec.get("version"))
        print("TITLE:", rec.get("title"))
        print("AUTHORS:", "; ".join(a.get("full_name", "") for a in rec.get("authors", [])))
        print("DATE:", rec.get("published_date"), "| LICENCE:", rec.get("license"), "| is_public:", rec.get("is_public"), "| embargo:", rec.get("is_embargoed"), "| confidential:", rec.get("is_confidential"))
        print("URL:", rec.get("url_public_html"), "| group/portal:", rec.get("group_id"), "| type:", rec.get("defined_type_name"))
        desc = html.unescape(re.sub(r"<[^>]+>", " ", rec.get("description") or ""))
        print("DESCRIPTION:", re.sub(r"\s+", " ", desc)[:5000])
        print("REFERENCES:", rec.get("references"), "| related:", [(r.get("relation"), r.get("identifier")) for r in rec.get("related_materials", [])])
        print("FILES:")
        for f in rec.get("files", []):
            print("   ", f.get("name"), f.get("size"), f.get("computed_md5"), f.get("download_url"), "link_only" if f.get("is_link_only") else "")


if __name__ == "__main__":
    main()
