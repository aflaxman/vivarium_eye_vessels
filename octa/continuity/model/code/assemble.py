"""Put the closing account together from its parts (work/answer_parts) and the tables under out/.
    python assemble.py     -> model_answer.md

Parts: part1.md (sections 1 to 3, experiments 1 to 19), late.md (experiments 20 on), part2.md (sections 4 on),
sheets.md, port.md and plex.md (two late experiments), renderer.md (the last section), fills.json (short
texts that depend on what the queue reached). A placeholder that nothing fills stops the script."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
parts = HERE / "work" / "answer_parts"


def read(path: Path, missing: str) -> str:
    return path.read_text().strip() if path.exists() else missing


text = (parts / "part1.md").read_text().rstrip() + "\n" + (parts / "part2.md").read_text()
fill = {
    "{{LATE_EXPERIMENTS}}": read(parts / "late.md", "(experiments 20 on: not written yet)"),
    "{{PORT_EXPERIMENT}}": read(parts / "port.md", "### (26) The port into the common renderer\n\nNot run."),
    "{{PLEX_EXPERIMENT}}": read(parts / "plex.md", "### (27) PLEX Elite\n\nNot run."),
    "{{RENDERER}}": read(parts / "renderer.md", "(not written yet)"),
    "{{TWO_BY_TWO}}": read(HERE / "out" / "shares2_VLB_D20.md", "(not made yet)"),
    "{{FINAL_TABLES}}": read(HERE / "out" / "final_tables.md", "(not made yet)"),
    "{{SHEETS}}": read(parts / "sheets.md", "(not made yet)"),
}
if (parts / "fills.json").exists():
    fill.update({"{{" + key + "}}": value for key, value in json.loads((parts / "fills.json").read_text()).items()})
for _ in range(3):  # a part may hold placeholders of its own
    for key, value in fill.items():
        text = text.replace(key, value)
left = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", text)))
if left:
    raise SystemExit(f"placeholders that nothing fills: {left}")
(HERE / "model_answer.md").write_text(text.rstrip() + "\n")
print("model_answer.md:", len(text.splitlines()), "lines")
