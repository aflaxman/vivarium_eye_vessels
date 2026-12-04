"""Assemble judge_answer.md from the parts of work/answer/ and the two generated tables (plain Python)."""
from pathlib import Path

J = Path(__file__).resolve().parents[1]
parts = [J / "work" / "answer" / f"part_{i}.md" for i in range(7)]
text = "\n".join(p.read_text().rstrip("\n") + "\n" for p in parts)
fills = {"{{SUMMARY}}": (J / "out" / "summary.md").read_text().strip("\n"), "{{EXTRA}}": (J / "out" / "tables_extra.md").read_text().strip("\n")}
for mark, value in fills.items():
    assert text.count(mark) == 1, mark
    text = text.replace(mark, value)
assert "{{" not in text, [line for line in text.splitlines() if "{{" in line][:5]
(J / "judge_answer.md").write_text(text)
print(len(text.splitlines()), "lines,", len(text), "characters")
