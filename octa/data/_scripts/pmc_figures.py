"""Fetch the full-text XML and the figure files of open-access articles from Europe PMC and list the figures.

usage: pmc_figures.py OUT_DIR PMCID [PMCID ...]
For each article: OUT_DIR/<PMCID>/raw/fulltext.xml and files.zip; OUT_DIR/<PMCID>/unpacked/ (image files);
OUT_DIR/<PMCID>/figures.json (licence text, figure labels, captions, file names).
"""
import html
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"


def curl(url: str, out: str, timeout: int) -> bool:
    done = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", str(timeout), "--retry", "2", "-o", out, url], capture_output=True)
    if done.returncode != 0:
        print("   curl failed:", done.stderr.decode()[:200])
    return done.returncode == 0


def text_of(node: ET.Element | None) -> str:
    if node is None:
        return ""
    return re.sub(r"\s+", " ", html.unescape("".join(node.itertext()))).strip()


def main() -> None:
    out_dir = sys.argv[1]
    for pmcid in sys.argv[2:]:
        base = os.path.join(out_dir, pmcid)
        raw = os.path.join(base, "raw")
        unpacked = os.path.join(base, "unpacked")
        os.makedirs(raw, exist_ok=True)
        os.makedirs(unpacked, exist_ok=True)
        xml_path = os.path.join(raw, "fulltext.xml")
        zip_path = os.path.join(raw, "files.zip")
        if not os.path.exists(xml_path):
            curl(f"{BASE}/{pmcid}/fullTextXML", xml_path, 120)
        if not os.path.exists(zip_path) or os.path.getsize(zip_path) < 1000:
            curl(f"{BASE}/{pmcid}/supplementaryFiles?includeInlineImage=true", zip_path, 900)
        root = ET.parse(xml_path).getroot()
        meta = root.find(".//article-meta")
        title = text_of(meta.find(".//article-title"))
        licences = [text_of(node) for node in meta.iter("license")]
        licence_refs = [node.get("{http://www.w3.org/1999/xlink}href") for node in meta.iter("license")]
        licence_refs += [text_of(n) for n in meta.iter("{http://www.niso.org/schemas/ali/1.0/}license_ref")]
        copyright_text = [text_of(node) for node in meta.iter("copyright-statement")]
        figures = []
        for fig in root.iter("fig"):
            graphic = fig.find(".//graphic")
            href = graphic.get("{http://www.w3.org/1999/xlink}href") if graphic is not None else None
            figures.append({"id": fig.get("id"), "label": text_of(fig.find("label")), "caption": text_of(fig.find("caption")), "href": href})
        members = []
        try:
            with zipfile.ZipFile(zip_path) as archive:
                for info in archive.infolist():
                    name = info.filename
                    if info.is_dir() or name.startswith("/") or ".." in name.split("/"):
                        continue
                    members.append((name, info.file_size))
                    if os.path.splitext(name)[1].lower() in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".gif"):
                        target = os.path.join(unpacked, os.path.basename(name))
                        with archive.open(info) as source, open(target, "wb") as sink:
                            sink.write(source.read())
        except (zipfile.BadZipFile, FileNotFoundError) as error:
            print("   zip problem:", error)
        files = sorted(os.listdir(unpacked))
        for fig in figures:
            stem = os.path.basename(fig["href"] or "")
            fig["files"] = [f for f in files if stem and os.path.splitext(f)[0] == os.path.splitext(stem)[0]]
        record = {"pmcid": pmcid, "title": title, "licence_text": licences, "licence_refs": [r for r in licence_refs if r], "copyright": copyright_text, "figures": figures, "zip_members": members}
        with open(os.path.join(base, "figures.json"), "w", encoding="utf-8") as handle:
            json.dump(record, handle, indent=1, ensure_ascii=False)
        print("=" * 90)
        print(pmcid, "|", title[:110])
        print("  licence:", (licences[0][:260] if licences else "NONE FOUND"), "| refs:", record["licence_refs"][:2], "| copyright:", copyright_text[:1])
        print(f"  zip members: {len(members)}; image files unpacked: {len(files)}")
        for fig in figures:
            flag = " [PERMISSION NOTE?]" if re.search(r"permission|reprinted|reproduced|adapted from|courtesy|©", fig["caption"], re.I) else ""
            print(f"  {fig['label']:10s} files={fig['files']} {fig['caption'][:230]}{flag}")


if __name__ == "__main__":
    main()
