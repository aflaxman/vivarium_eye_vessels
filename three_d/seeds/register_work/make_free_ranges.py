"""Write register_work/free_ranges.json: the proposed ranges, the checks that were made on them and the last
searches with their results, read from search_results.txt (which the searches wrote with the clock)."""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import free_search as f  # noqa: E402

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
RANGES = [
    ("test eyes", 444001, 444100,
     "Scores, once. If the protocol works its test seeds out from its digest, it takes them from this range, or from the whole "
     "thousand 444001 to 444999, every number of which passes the same checks (the files hold 444444 as a colour and two other "
     "numbers of that thousand as counts, none as a seed)."),
    ("development eyes", 385001, 385100, "Thresholds, the numbers of rules, trials, guards: everything that is read before the test."),
    ("training eyes", 558001, 558200, "Trainings of every arm."),
    ("tube fields", 366001, 366050, "Fields of random tubes (training and thresholds of a tube arm). A tube field is no eye, but it "
     "shares the rule of the scan seeds with the eyes, so its numbers are kept apart from theirs."),
]

register = json.load(open(S + "three_d/seeds/register.json"))
entry_runs = sorted((a, b, e["id"], e["kind"]) for e in register["entries"] for a, b in e["runs"])


def nearest(a: int, b: int) -> dict:
    below = max((r for r in entry_runs if r[1] < a), key=lambda r: r[1])
    above = min((r for r in entry_runs if r[0] > b), key=lambda r: r[0])
    return {"below": {"number": below[1], "entry": below[2], "kind": below[3]}, "above": {"number": above[0], "entry": above[2], "kind": above[3]}}


blocks = {}
text = open(os.path.join(HERE, "search_results.txt")).read()
for block in text.split("### ")[1:]:
    rows = block.strip().split("\n")
    label = rows[0]
    command = rows[1].replace("command: ", "")
    run_at = rows[2].replace("run at ", "")
    blocks[label] = {"command": command, "run_utc": run_at, "result": "\n".join(rows[3:]).strip()}

out_ranges = []
all_ranges = {name: (a, b) for name, a, b, _ in RANGES}
for name, a, b, purpose in RANGES:
    ok, hits = f.clean(a, b)
    if not ok:
        raise SystemExit(f"{name}: not clean: {hits}")
    slips = set().union(*(f.slips(n) for n in range(a, b + 1)))
    for other, (c, d) in all_ranges.items():
        if other != name and any(c <= m <= d for m in slips):
            raise SystemExit(f"{name}: a slip lands in {other}")
    label = f"{name} {a} to {b}"
    search = blocks[label]
    if not re.fullmatch(r"lines found: 0", search["result"]):
        raise SystemExit(f"{label}: the search was not empty")
    out_ranges.append({
        "for": name, "from": a, "to": b, "how_many": b - a + 1, "purpose": purpose,
        "touched_by_an_entry_of_any_kind": False,
        "nearest_numbers_in_the_register": nearest(a, b),
        "numbers_one_slip_away": len(slips),
        "one_typing_slip": "none of them is in a run of any entry, among the numbers that look like seeds, among the numbers "
                           "that the hunts met after a seed word or in a name, or in another proposed range",
        "last_search": search,
    })
scan = blocks["scan seeds 100 e + q of the four ranges, q from 0 to 99 (eight digits)"]
if scan["result"] != "lines found: 0":
    raise SystemExit("the search for the scan seeds was not empty")
for name, (a, b) in all_ranges.items():
    if f.any_used(100 * a, 100 * b + 99) or f.any_used(1000 * a, 1000 * b + 999):
        raise SystemExit(f"{name}: a scan seed is used")
stamp = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
largest_used = max(b for a, b, _, kind in entry_runs if kind == "scan" and b < 800000)
free = {
    "written_utc": stamp,
    "in_one_sentence": "Four ranges of six digits in the band 271830 to 600099, which no entry of any kind touches: test eyes 444001 to "
                       "444100, development eyes 385001 to 385100, training eyes 558001 to 558200, tube fields 366001 to 366050; scan "
                       "seeds by the unchanged rule 100 e + q, which with these field numbers have eight digits.",
    "why_six_digits": "Of the five-digit ranges of a hundred numbers that begin at a full hundred plus one, a single one passes the "
                      "same checks with 300 free numbers on both sides (87601 to 87700, with 674 and 436 free numbers beside "
                      "it): the anatomy of every seed from 0 to 4000 has been drawn, nearly "
                      "every block from 5000 to 9023 is used, reserved or proposed, and 60 calibration seeds lie scattered up to "
                      "95847, so that a five-digit number with a digit dropped or changed often lands on one of them. Between 271830 "
                      "and 600099 the register holds nothing (the one number there that a text writes after the word seed is "
                      "400,000, a count of places).",
    "six_digits_in_the_code": "The package takes any whole number from 0 up as the seed of an eye and of a scan, and octa_dataset "
                              "pads an eye to five digits at the least and takes six. The harness of 3D-1 names its files by the "
                              "number as it is (field<e>_q<q>, eye<e>_3mm_fovea) and tells a tube field from an eye by its lists "
                              "of fields (three_d/exp1/harness/places.py, lines 187 to 208): six digits change the form of no "
                              "name. That was read in the code and not run.",
    "ranges": out_ranges,
    "one_typing_slip": "A typing slip is one digit changed, dropped or added, or two neighbours swapped. For every number of every "
                       "range all numbers that lie one slip away were made and looked up: none is in a run of any entry, among "
                       "the numbers that look like seeds and are none, among the numbers that the hunts met after a seed word or "
                       "in a name, or in another proposed range.",
    "the_ranges_differ_in_two_digits": "The first three digits of the four ranges (444, 385, 558, 366) differ from each other in at least "
                                       "two places, so that one wrong digit never turns a test eye into a training or development eye or "
                                       "a tube field; the check above covers dropped, added and swapped digits as well.",
    "scan_seed_rule": {
        "rule": "The instrument's seed of scan q of field e (an eye or a tube field) is 100 e + q, with q from 0 to 99: the rule of 3D-1, "
                "unchanged, so that its volume maker runs as it is (families.json: seed_per_field 100).",
        "why_it_cannot_collide": [
            "100 e + q with q below 100 is one-to-one in (e, q): two fields never share a scan seed, so a field number that 3D-1 did "
            "not use cannot give a scan seed that 3D-1 used. The one way to collide is to take a field number again.",
            f"With the field numbers proposed here the scan seeds have eight digits (36600100 to 55820099). Every scan seed that the "
            f"register holds as used is below 10^6 (the largest is {largest_used}); the proposed ones of the three designs end at 845202.",
            "No entry of any kind touches 36600100 to 36605099, 38500100 to 38510099, 44400100 to 44410099 or 55800100 to 55820099, "
            "and the last search met none of these numbers.",
        ],
        "conditions": "q stays below 100 (3D-1 used 0 to 5), and a field number comes from the proposed ranges and from nowhere else.",
        "if_another_rule_is_wanted": "1000 e + q (nine digits, 366001000 to 558200999) is untouched as well; it needs another "
                                     "seed_per_field in the maker's families.json, which the memo's judgement wants unchanged.",
        "last_search": scan,
    },
    "the_search": {
        "what_it_is": "three_d/seeds/register_work/search_range.sh PATTERN: a find over the repository and the whole scratch space "
                      "piped into grep -P, which prints every place where a number of the pattern stands as a number of its own or "
                      "glued to eye, seed, e or _, and then the count of the lines. It does not enter the closed folders, folders of "
                      "their names, the backups and three_d/seeds.",
        "path": os.path.join(HERE, "search_range.sh"),
        "run_from": S,
        "tried": "On 6936, a judging eye of round 3, the same command finds 66 lines (the run notes, a copy of them, counts in records).",
        "text": open(os.path.join(HERE, "search_range.sh")).read(),
    },
    "what_the_checks_do_not_cover": [
        "The closed folders and their copies, and the backups: whoever may open octa/round3 and octa/eval runs the same search there "
        "for the four patterns before the protocol is fixed (it takes seconds).",
        "Files that are no text of the nine kinds or are larger than 5 MB, and anything outside this machine.",
        "Two slips at once. A number of a range with two digits wrong can be anything.",
    ],
    "to_keep_them_free": "The ranges are free on the day of the register. They stay free only if the protocol that takes them is "
                         "entered here on the day it is fixed, with the commit of the generator, and if nobody grows an eye of a "
                         "test seed before the reading is fixed: whoever knows a seed can grow its eye in half a minute.",
}
with open(os.path.join(HERE, "free_ranges.json"), "w", encoding="utf-8") as handle:
    json.dump(free, handle, indent=1, ensure_ascii=False)
print("written", stamp, [(r["for"], r["from"], r["to"], r["nearest_numbers_in_the_register"]) for r in out_ranges], "largest used scan seed", largest_used)
