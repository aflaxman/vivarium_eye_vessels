"""Download table (or figure) images of a PMC article from the PMC image CDN.

usage: pmctab.py PMCID [fig]   -> dl/<PMCID>/<label>.jpg ; prints label, caption and path
"""
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b"
    "/scratchpad/octa/research/dl"
)
pmcid = sys.argv[1]
kind = "fig" if len(sys.argv) > 2 and sys.argv[2] == "fig" else "table-wrap"
only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
out = BASE / pmcid
out.mkdir(parents=True, exist_ok=True)
url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
xml = subprocess.run(["curl", "-sS", "-L", "-m", "90", "-A", "research-client/1.0", url], capture_output=True).stdout.decode(
    "utf-8", "replace"
)
for block in re.findall(rf"<{kind}[ >].*?</{kind}>", xml, flags=re.S):
    label = re.search(r"<label>(.*?)</label>", block, flags=re.S)
    label_text = re.sub(r"<[^>]+>", "", label.group(1)).strip() if label else "?"
    if only and not any(label_text.rstrip(".").endswith(" " + o) for o in only):
        continue
    caption = re.search(r"<caption>(.*?)</caption>", block, flags=re.S)
    caption_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", caption.group(1))).strip()[:160] if caption else ""
    paths = re.findall(r"<\?cloudpmc-path (\S+?)\?>", block) or re.findall(r"<\?image-cloudpmc-urn urn:cdn:(\S+?)\?>", block)
    if not paths:
        print(label_text, "| no image (table is text) |", caption_text)
        continue
    for index, path in enumerate(paths):
        name = re.sub(r"[^A-Za-z0-9]+", "_", label_text).strip("_") + (f"_{index}" if index else "") + ".jpg"
        target = out / name
        code = subprocess.run(
            ["curl", "-sS", "-L", "-m", "90", "-A", "research-client/1.0", "-o", str(target), "-w", "%{http_code}",
             f"https://cdn.ncbi.nlm.nih.gov/pmc/{path}"],
            capture_output=True,
        ).stdout.decode()
        print(label_text, "|", code, "|", target, "|", caption_text)
