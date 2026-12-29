"""all_wishes.py JOURNAL [N] : every reader's words on what to change first, in full"""
import json, sys
for line in open(sys.argv[1]):
    r = json.loads(line).get("result")
    if isinstance(r, dict): print("=====", r["reader_number"]); print(r["what_to_change_first"][:int(sys.argv[2]) if len(sys.argv) > 2 else 3000])
