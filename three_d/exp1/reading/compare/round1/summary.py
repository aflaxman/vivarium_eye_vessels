"""Print, from outputs.json.gz, what the made-up cases cover."""

import gzip, json, sys
import tools

out = json.load(gzip.open(tools.HERE / "outputs.json.gz", "rt"))
a = out["a"]
answers_differ = {}
for case, rows in a.items():
    answer = json.loads((tools.RECORDS / "answers" / f"{case}.json").read_text())
    da = tools.against_the_answer(rows, answer)
    db = tools.against_the_answer(out["b"][case], answer)
    if da or db:
        answers_differ[case] = (da, db)
    notes = []
    for row in tools.ROWS:
        r = rows[row]
        bits = []
        if r["seeds_3_and_4"]["called"]:
            bits.append("called" + ("+trained" if r["seeds_3_and_4"]["trained"] else ""))
        if r["word_on_five_seeds"] is not None:
            bits.append("five=" + r["word_on_five_seeds"])
        if r["two_readings"]:
            bits.append("two=" + ",".join(t["place"] for t in r["two_readings"]))
        if r["read_at_steps"] != 2000:
            bits.append("at4000")
        if bits:
            notes.append(row + ":" + "/".join(bits))
    print(
        f"{case:32s}",
        " | ".join(rows[row]["word"] for row in tools.ROWS),
        "||",
        "; ".join(notes),
    )
print("differ from the answers:", answers_differ)
