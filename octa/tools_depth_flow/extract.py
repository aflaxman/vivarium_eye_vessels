"""Turn a persisted PubMed full-text tool result into a wrapped text file."""
import json
import sys
import textwrap
from pathlib import Path

OUT = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/tools_depth_flow/txt"
)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    src = Path(sys.argv[1])
    data = json.loads(src.read_text())
    if isinstance(data, list):
        data = json.loads(data[0]["text"]) if "text" in data[0] else data[0]
    for art in data["articles"]:
        ids = art.get("identifiers", {})
        name = ids.get("pmcid") or ids.get("pmid") or "article"
        lines = [art.get("title", ""), json.dumps(ids), ""]
        for para in art.get("full_text", "").split("\n"):
            if "\t" in para:
                lines.append(para)
            else:
                lines.extend(textwrap.wrap(para, 160) or [""])
        path = OUT / f"{name}.txt"
        path.write_text("\n".join(lines) + "\n")
        print(path, len(lines), "lines", len(art.get("full_text", "")), "chars")


if __name__ == "__main__":
    main()
