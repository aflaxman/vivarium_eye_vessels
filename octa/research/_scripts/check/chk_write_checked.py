"""Assemble code_integration_checked.md from checked_template.md and the table of section 3."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
text = (HERE / "checked_template.md").read_text()
table = (HERE / "out" / "headline_table.md").read_text().strip()
assert "{{HEADLINE_TABLE}}" in text
text = text.replace("{{HEADLINE_TABLE}}", table)
assert "{{" not in text, "a placeholder is left"
target = HERE.parent.parent / "code_integration_checked.md"
target.write_text(text)
print(f"wrote {target}: {len(text.splitlines())} lines, {len(text)} characters")
