"""Which keys the row files of the forms experiment have, and which fields say what a row is."""
import json, sys, glob, os, collections
O = sys.argv[1]
files = sorted(glob.glob(O + "/forms/**/*.jsonl", recursive=True) + glob.glob(O + "/restricted/**/*.jsonl", recursive=True))
for f in files:
    keys = collections.Counter()
    vals = collections.defaultdict(collections.Counter)
    n = 0
    with open(f) as h:
        for line in h:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception as e:
                print("BAD LINE", f, e); continue
            n += 1
            for k, v in r.items():
                keys[k] += 1
                if k in ("source", "variant", "label", "kind", "set", "dataset", "part", "layout", "form", "what", "tag", "stage"):
                    vals[k][str(v)[:60]] += 1
    print(os.path.relpath(f, O), n)
    idk = [k for k in keys if k in ("id", "image", "picture", "name", "eye", "scan", "stem", "region", "ident", "identifier", "file", "pic")]
    print("   id-like keys:", idk, "| n keys", len(keys))
    for k in vals:
        print("   ", k, dict(vals[k].most_common(12)))
