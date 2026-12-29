"""words_of.py KEY JOURNAL [why] : the wishes of every reader with the letters turned into the names of the versions"""
import json, re, sys
key = json.load(open(sys.argv[1])); rows = [json.loads(l) for l in open(sys.argv[2])]
def names(key, reader, eye):
    k = key
    for r in key.get("readers", []):
        if r.get("reader") == reader or r.get("reader_number") == reader: return r
    return None
if len(sys.argv) > 3 and sys.argv[3] == "shape": print(json.dumps(key)[:1500]); sys.exit()
for r in rows:
    if r.get("type") != "result": continue
    v = r["result"]; print("--- reader", v.get("reader_number")); print(v["what_to_change_first"])
