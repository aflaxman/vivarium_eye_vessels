"""Put the answer together: the parts under answer_parts/ in their order -> answer_template.md, then every
{{dev:KEY}}, {{judge:KEY}} and {{file:PATH}} replaced by tables/dev_KEY.md, tables/judge_KEY.md and the file at
PATH (relative to this folder) -> bounded_answer.md.

    python3 code/build_answer.py [END_TIME]
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ORDER = ["0_short", "1_rule", "1b_facts_choices", "2_variants_checks", "4_development", "5_judging", "5b_report", "5c_octa",
         "6_looking", "7_gain_cost", "8_verdict", "9_after_notdone_files", "A_development_tables"]
template = "\n".join((HERE / "answer_parts" / f"{name}.md").read_text().rstrip("\n") + "\n" for name in ORDER)
(HERE / "answer_template.md").write_text(template)


def fill(match: re.Match) -> str:
    kind, key = match.group(1), match.group(2)
    path = HERE / key if kind == "file" else HERE / "tables" / f"{kind}_{key}.md"
    if not path.exists():
        return f"(MISSING: {path.name})"
    text = path.read_text().rstrip("\n")
    if kind == "file":  # a file that is a document of its own: its title line is dropped
        text = re.sub(r"^# .*\n+", "", text)
    return text


text = re.sub(r"\{\{(dev|judge|file):([^}]+)\}\}", fill, template)
if len(sys.argv) > 1:
    text = text.replace("@@END@@", sys.argv[1])
(HERE / "bounded_answer.md").write_text(text)
print(len(text.splitlines()), "lines;", text.count("(MISSING"), "missing;", text.count("@@"), "open marks")
