"""Second builder, 14:29 UTC (run once; kept for the record of what was written when): sections 4.7 and 4.8 of answer_src.md
for what the queue ran in group d, and a row form for a single arm in fe_answer.py. No number is typed here."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

p = ROOT / "answer_src.md"
t = p.read_text()
a = t.index("### 4.7 ROSE-1 superficial")
b = t.index("## 5. THE READING")
new = """### 4.7 ROSE-1 superficial (‡: the validation part is NOT clean for the project's pictures; ONE training per set)

This experiment ran k = 5 whole there (training from scratch and the first test's four starts, at both rates: 30 trainings) and, at k = 1, training from scratch at 0.0003 alone (3 trainings); the first test's four starts at 0.0003 at k = 1 were not made again (cut by the budget rule, section 3). What the rule says of every set at k = 5:

<<OVERVIEW rose1_svc>>

<<BLOCK rose1_svc | Before any real label>>

k = 5:

<<BLOCK rose1_svc | k = 5>>

The means at k = 5 in points of Dice (a description; one draw of each set):

<<DESCRIBE rose1_svc>>

k = 1: one arm of this experiment, training from scratch at 0.0003 (the whole block is in `results.md`; nothing is read from one arm):

<<ARM rose1_svc 1 scratch slow>>

Start by rate at k = 1, 5 and 20: this experiment (E3) beside the first test (E1) and the second experiment (E2). At k = 5 every number is this experiment's. At k = 1 one mean is (training from scratch at 0.0003); at k = 20 none is: there the table sets the two earlier experiments' records side by side in the same form (it is the table F6.3 of the second experiment's check). Every difference between records of two experiments is marked † and is a description, with the reading that the same criteria would give; nothing of this experiment is pooled with the others.

<<BLOCK rose1_svc | Start by rate, k = 1>>

<<BLOCK rose1_svc | Start by rate, k = 5>>

<<BLOCK rose1_svc | Start by rate, k = 20>>

### 4.8 Giarratano (‡: the validation part is NOT clean for the project's pictures; ONE training per set)

This experiment ran k = 5 whole there (training from scratch and the first test's four starts, at both rates: 30 trainings) and nothing at k = 1 (cut by the budget rule, section 3). What the rule says of every set at k = 5:

<<OVERVIEW giarratano>>

<<BLOCK giarratano | Before any real label>>

k = 5:

<<BLOCK giarratano | k = 5>>

The means at k = 5 in points of Dice (a description; one draw of each set):

<<DESCRIBE giarratano>>

Start by rate at k = 1, 5 and 20: this experiment (E3) beside the first test (E1) and the second experiment (E2). At k = 5 every number is this experiment's. At k = 1 and at k = 20 NO number is this experiment's: the two tables set the earlier experiments' records side by side in the same form (at k = 20 it is the table F6.3 of the second experiment's check; at k = 1 the arm from scratch at 0.0003 is missing, it was cut there and here). Every difference between records of two experiments is marked † and is a description; nothing of this experiment is pooled with the others.

<<BLOCK giarratano | Start by rate, k = 1>>

<<BLOCK giarratano | Start by rate, k = 5>>

<<BLOCK giarratano | Start by rate, k = 20>>


"""
t = t[:a] + new + t[b:]
old = "Start by rate (means over the three draws; t1 and t2 are the two trainings of a set):"
assert t.count(old) == 1
t = t.replace(old, "Start by rate (means over the three draws; t1 and t2 are the two trainings of a set; the form is that of the table F6.3 of the second experiment's check, with the reading beside "
                   "every difference that the rule reads; the row 'more than it gives scratch', with its per-draw values, is a description):")
p.write_text(t)

q = ROOT / "code" / "fe_answer.py"
c = q.read_text()
old = "def second_words() -> str:"
new = '''def arm_words(doc: dict, plan: dict, test: str, k: str, init: str, rate: str) -> str:
    """Second builder, 14:29 UTC: one arm of one cell as a table row, from results.json (for a k at which one arm was run)."""
    a = doc["tests"][test]["k"][k]["arms"][init][rate]
    head = "| arm | Dice on the validation part (mean ± SD; draw 0 / 1 / 2) | thresholds | score on the k trained images | end loss | marked share |"
    row = (f"| {'from scratch' if init == 'scratch' else init} at {RATE[rate]} | {a['mean']:.4f} ± {a['sd']:.4f} ({' / '.join(f'{x:.4f}' for x in a['per_draw'])}) | "
           f"{' / '.join(str(x) for x in a['thresholds'])} | {a['fit']:.4f} | {a['end_loss']:.4f} | {a['marked']:.3f} |")
    return "\\n".join([head, "|---|---|---|---|---|---|", row])


def second_words() -> str:'''
assert c.count(old) == 1
c = c.replace(old, new)
old = '    text = re.sub(r"<<DESCRIBE (\\w+)>>", lambda m: describe(doc, plan, m.group(1)), text)'
assert c.count(old) == 1, c.count(old)
c = c.replace(old, old + '\n    text = re.sub(r"<<ARM (\\w+) (\\d+) (\\w+) (\\w+)>>", lambda m: arm_words(doc, plan, m.group(1), m.group(2), m.group(3), m.group(4)), text)')
q.write_text(c)
print("filled")
