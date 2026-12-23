import json
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
for reader, r in d["results"].items():
    print(f"\n=== reader {reader}")
    for k in ("what_tells_the_simulated_from_the_real", "what_real_ones_have", "the_simulated_ones_that_came_closest"):
        print(f"[{k}]\n{r[k]}\n")
if len(sys.argv) > 2:
    for row in d["rows"]:
        if row["variant"] in sys.argv[2:] :
            print(f"r{row['reader']} t{row['tile']:>2} {row['variant']:20} {row['eye']:5} {row['corner']} -> {row['call']:9} {row['sure']:>3}  {row['why']}")
