"""Assemble verify_answer.md from its parts and fill the marks left for results that came in later.

    python assemble.py   (reads out/answer_head.md, out/part4_draft.md, out/part5_draft.md, out/marks.json)
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
text = (OUT / "answer_head.md").read_text() + (OUT / "part4_draft.md").read_text() + (OUT / "part5_draft.md").read_text()
marks = json.loads((OUT / "marks.json").read_text())
for key, value in marks.items():
    text = text.replace(f"@{key}@", value)
left = sorted(set(re.findall(r"@[A-Z_0-9]+@", text)))
(HERE.parent / "verify_answer.md").write_text(text)
print("marks left:", left, "| lines:", text.count("\n"))
