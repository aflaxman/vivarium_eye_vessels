"""tryout.py START.json VERSIONS.json NETS EYES OUT [SCANS] : draws versions of a camera ({name: {place: value or "x1.5"}} over START) with the stand of cameras into OUT/NAME/pk_EYE_SCAN{,_deep}.png and OUT/NAME.json; a version that is there is left. env TREE, JOBS."""
import json, os, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from respond import at


def over(base, places):
    n = json.loads(json.dumps(base))
    for p, v in places.items():
        try:
            h, k = at(n, p)
            h[k] = h[k] * float(v[1:]) if isinstance(v, str) and v[:1] == "x" and v[1:2].isdigit() else v
        except (KeyError, IndexError, TypeError):
            if "." in p and p.split(".")[0] in n and isinstance(n[p.split(".")[0]], dict):  # a new number of a record that is there
                h = n[p.split(".")[0]]
                for r in p.split(".")[1:-1]: h = h[r]
                h[p.split(".")[-1]] = v
            else: n[p] = v
    return n


if __name__ == "__main__":
    start, versions, nets, eyes, out = sys.argv[1:6]; base = json.load(open(start)); versions = {n: over(base, p) for n, p in json.load(open(versions)).items()}
    from PIL import Image
    from stand import Stand
    eyes = [int(e) for e in eyes.split(",")]; stand = Stand(eyes, nets); scans = range(int(sys.argv[6]) if len(sys.argv) > 6 else 1); names = [n for n in versions if not os.path.exists(f"{out}/{n}/done")]
    for i in range(0, len(names), 4):
        for q in scans:
            for n, pics in stand.draw({k: versions[k] for k in names[i:i + 4]}, ("superficial", "deep"), q).items():
                os.makedirs(f"{out}/{n}", exist_ok=True); json.dump(versions[n], open(f"{out}/{n}.json", "w"), indent=0)
                for (e, b), a in pics.items(): Image.fromarray(a).save(f"{out}/{n}/pk_{e}_{q}{'_deep' if b == 'deep' else ''}.png")
        for n in names[i:i + 4]: open(f"{out}/{n}/done", "w").close(); print(n, end=" ", flush=True)
    stand.close(); print("drawn")
