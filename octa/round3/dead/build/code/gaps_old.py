"""Delete the gap records that were made before the state "order" was added (they are made again by the queue)."""
import glob, json, os, sys
B = sys.argv[1]
for f in sorted(glob.glob(B + "/gaps/e*.json")):
    r = json.load(open(f))
    first = next(iter(r["views"]["superficial"]["fields"].values()))
    if "order" not in first:
        eye = os.path.basename(f)[1:5]
        for g in glob.glob(B + f"/gaps/e{eye}*"):
            if not g.endswith(".out"):
                os.remove(g)
        print("removed the old record of eye", eye)
