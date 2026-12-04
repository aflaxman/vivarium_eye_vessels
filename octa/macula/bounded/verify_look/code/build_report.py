"""verify_look.md from verify_look_main.md: the generated tables are put in where the main text names them
(@@INCLUDE path@@), with their headings set one or two levels down; @@END@@ and @@SIZE@@ are filled in.

    python code/build_report.py HH:MM SIZE
"""
import re
import sys

from common import HERE

end, size = sys.argv[1], sys.argv[2]
text = (HERE / "verify_look_main.md").read_text()


def include(match: re.Match) -> str:
    path = match.group(1)
    body = (HERE / path).read_text().rstrip("\n").splitlines()
    notes = path.endswith("look_notes.md")
    out = []
    for line in body:
        if line.startswith("# "):
            if notes:
                out.append("*" + line[2:] + "*")
            continue
        if line.startswith("## "):
            line = ("#### " if notes else "### ") + line[3:]
        elif line.startswith("### "):
            line = "#### " + line[4:]
        out.append(line)
    return "\n".join(out).strip("\n")


text = re.sub(r"@@INCLUDE ([^@]+)@@", include, text)
text = text.replace("@@END@@", end).replace("@@SIZE@@", size)
assert "@@" not in text, text[text.index("@@") - 80 : text.index("@@") + 80]
(HERE / "verify_look.md").write_text(text)
print(len(text.splitlines()), "lines")
