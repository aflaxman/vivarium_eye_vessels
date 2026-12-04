"""Fetch PMC articles from the PMC open-data bucket on AWS (pmc-oa-opendata), one directory per article.

Usage: gets3.py OUTROOT PMCID [...]
Lists the keys of every version of the article, downloads the XML and the text of the last version and
writes a table-preserving text conversion of the XML next to them. Prints what else the bucket holds.
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from getpmc import xml_to_text  # noqa: E402

BUCKET = "https://pmc-oa-opendata.s3.amazonaws.com"


def curl(url: str, dest: Path | None = None) -> tuple[str, str]:
    args = ["curl", "-sS", "-m", "180", "-w", "\n%{http_code}"]
    if dest is not None:
        args += ["-o", str(dest)]
    out = subprocess.run(args + [url], capture_output=True, text=True).stdout
    body, _, code = out.rpartition("\n")
    return code, body


def main() -> None:
    outroot = Path(sys.argv[1])
    for pmcid in sys.argv[2:]:
        code, listing = curl(f"{BUCKET}/?list-type=2&max-keys=200&prefix={pmcid}.")
        keys = re.findall(r"<Key>([^<]+)</Key>", listing)
        if not keys:
            print(f"{pmcid}: not in the bucket (list {code})")
            continue
        versions = sorted({int(k.split("/")[0].split(".")[1]) for k in keys})
        last = f"{pmcid}.{versions[-1]}"
        outdir = outroot / pmcid
        outdir.mkdir(parents=True, exist_ok=True)
        got = []
        for ext in ("xml", "txt", "json"):
            key = f"{last}/{last}.{ext}"
            if key in keys:
                c, _ = curl(f"{BUCKET}/{key}", outdir / f"{pmcid}.s3.{ext}")
                got.append(f"{ext}:{c}")
        xml_path = outdir / f"{pmcid}.s3.xml"
        note = ""
        if xml_path.exists():
            xml = xml_path.read_text(errors="replace")
            (outdir / f"{pmcid}.s3.xml.txt").write_text(xml_to_text(xml))
            note = f"xmlchars={len(xml)} body={'<body' in xml}"
        others = [k for k in keys if not re.search(r"\.(xml|txt|json)$", k)]
        print(f"{pmcid}: versions={versions} got={got} {note} other_keys={len(others)} {others[:6]}")


if __name__ == "__main__":
    main()
