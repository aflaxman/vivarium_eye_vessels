"""Fetch arXiv papers as text. Usage: getarxiv.py OUTDIR ID [ID ...]. Tries HTML first, then PDF."""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def curl(url: str, dst: Path) -> tuple[int, int]:
    out = subprocess.run(
        ["curl", "-sS", "-L", "-m", "120", "-o", str(dst), "-w", "%{http_code} %{size_download}", url],
        capture_output=True, text=True,
    ).stdout.split()
    return (int(out[0]), int(float(out[1]))) if len(out) == 2 else (0, 0)


def strip_references(text: str) -> str:
    lines = text.split("\n")
    cut = None
    for i, line in enumerate(lines):
        if re.fullmatch(r"\s*(\d+\.?\s+)?(References|REFERENCES|Bibliography)\s*", line):
            cut = i
    if cut is None or cut < len(lines) * 0.4:
        return text
    tail = lines[cut:]
    # keep appendix material that follows the reference list, if any
    for j, line in enumerate(tail):
        if j > 5 and re.match(r"\s*(Appendix|APPENDIX|Supplementary|SUPPLEMENTARY|Supplemental)", line):
            return "\n".join(lines[:cut] + ["[references removed]"] + tail[j:])
    return "\n".join(lines[:cut] + ["[references removed]"])


def main() -> None:
    outdir = Path(sys.argv[1])
    outdir.mkdir(parents=True, exist_ok=True)
    for aid in sys.argv[2:]:
        safe = aid.replace("/", "_")
        html = outdir / f"{safe}.html"
        txt = outdir / f"{safe}.txt"
        code, size = curl(f"https://arxiv.org/html/{aid}", html)
        how = "html"
        if code == 200 and size > 30000:
            subprocess.run([sys.executable, "-I", str(HERE / "html2text.py"), str(html), str(txt)], check=True)
        else:
            pdf = outdir / f"{safe}.pdf"
            code, size = curl(f"https://arxiv.org/pdf/{aid}", pdf)
            how = "pdf"
            if code != 200:
                print(f"{aid}: FAILED ({code})")
                continue
            subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], stderr=subprocess.DEVNULL)
        text = txt.read_text(errors="replace") if txt.exists() else ""
        body = strip_references(text)
        (outdir / f"{safe}.body.txt").write_text(body)
        title = next((ln.strip() for ln in text.split("\n") if len(ln.strip()) > 25), "")[:110]
        print(f"{aid}: {how} chars={len(text)} body={len(body)} | {title}")


if __name__ == "__main__":
    main()
