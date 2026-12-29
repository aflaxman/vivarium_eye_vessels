"""The wishes of the readers of a ranking, with the letters of the versions turned into names.
python tools/wishes.py KEY JOURNAL"""
import json, re, sys
key = json.load(open(sys.argv[1]))
name = {(k["reader"], k["eye_number"], k["letter"]): k["version"] for k in key}
for line in open(sys.argv[2]):
    d = json.loads(line)
    if d.get("type") != "result":
        continue
    r = d["result"]
    if isinstance(r, str):
        r = json.loads(r)
    n = r["reader_number"]
    text = r["what_to_change_first"]
    def turn(m):
        eye, letter = int(m[1]), m[2]
        return f"eye {eye} {name.get((n, eye, letter), letter)}"
    text = re.sub(r"[Ee]ye (\d)[ ,(]+([A-F])\b", turn, text)
    print("=== reader", n, "|", text, "\n")
