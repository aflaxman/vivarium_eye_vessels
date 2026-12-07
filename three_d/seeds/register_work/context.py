"""Print the lines about a source: context.py T051.0 C077.1 path:line ...  (-b N lines before, -a N after)."""
import json
import sys

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
R = "/home/user/vivarium_eye_vessels/"
SEEDS = S + "three_d/seeds/"
lists = {"T": json.load(open(SEEDS + "by_texts.json"))["entries"], "C": json.load(open(SEEDS + "by_code.json"))["entries"]}
before, after, width = 1, 1, 330
args = sys.argv[1:]
while args and args[0].startswith("-"):
    flag, number = args[0], int(args[1])
    args = args[2:]
    if flag == "-b":
        before = number
    elif flag == "-a":
        after = number
    elif flag == "-w":
        width = number
for arg in args:
    if arg[0] in "TC" and arg[1:4].isdigit():
        entry = lists[arg[0]][int(arg[1:4])]
        picks = [int(arg.split(".")[1])] if "." in arg else range(len(entry["sources"]))
        targets = [(entry["sources"][i]["path"], entry["sources"][i].get("line", 0), f"{arg[:4]}.{i}") for i in picks]
        print(f"=== {arg[:4]} | {entry['kind']} | {entry['numbers'][:90]}")
    else:
        path, line = arg.rsplit(":", 1)
        path = path.replace("$S/", S).replace("$R/", R)
        targets = [(path, int(line), "")]
    for path, line, label in targets:
        short = path.replace(S, "$S/").replace(R, "$R/")
        if not line:
            print(f"  [{label}] {short} (a name)")
            continue
        rows = open(path, encoding="utf-8", errors="replace").read().split("\n")
        print(f"  [{label}] {short}:{line}")
        for k in range(max(1, line - before), min(len(rows), line + after) + 1):
            mark = ">>" if k == line else "  "
            print(f"     {mark} {k}: {rows[k - 1].strip()[:width]}")
