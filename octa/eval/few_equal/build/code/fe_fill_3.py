"""Second builder, 14:29 UTC (run once; kept for the record): headings above the three tables 'start by rate' of ROSE-1 and Giarratano in answer_src.md,
and the mark of a set of the project in two tables of fe_answer.py. No number is typed here."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
p = ROOT / "answer_src.md"
t = p.read_text()
for test in ("rose1_svc", "giarratano"):
    for k in (1, 5, 20):
        old = f"<<BLOCK {test} | Start by rate, k = {k}>>"
        assert t.count(old) == 1, old
        t = t.replace(old, f"**Start by rate, k = {k}**\n\n{old}")
p.write_text(t)

q = ROOT / "code" / "fe_answer.py"
c = q.read_text()
old = '''        L.append(f"| `{sname}` | " + " | ".join(cells) + f" | {t['over_k']['sets'][sname]['carried']} |")'''
assert c.count(old) == 1
c = c.replace(old, '''        over = t["over_k"]["sets"][sname]["carried"]
        L.append(f"| `{sname}`{mark_of(plan, test, sname)} | " + " | ".join(cells) + f" | {'one k was run whole' if over == 'incomplete' and len(ks) == 1 else over} |")''')
old = '''        L.append(f"| `{sname}` minus scratch | "'''
assert c.count(old) == 1
c = c.replace(old, '''        L.append(f"| `{sname}`{mark_of(plan, test, sname)} minus scratch | "''')
old = '''def overview(doc: dict, plan: dict, test: str) -> str:'''
assert c.count(old) == 1
c = c.replace(old, '''def mark_of(plan: dict, test: str, sname: str) -> str:
    """Second builder, 14:30 UTC: the double dagger of a set of the project on a test whose validation part is not clean for its pictures."""
    return " ‡" if test in plan["not_clean_for_the_projects_pictures"] and sname in plan["project_sets"][test] else ""


def overview(doc: dict, plan: dict, test: str) -> str:''')
q.write_text(c)
print("filled")
