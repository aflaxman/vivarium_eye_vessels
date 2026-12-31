"""quick_draw.py NETS OUT EYES NAME=NUMBERS.json ... : nominal scans by quick.py, several versions of one eye at once -> OUT/NAME/pk_EYE{,_deep}.png. NUMBERS as mid_fit.py writes them (level, share, wide, um, k go to the trial rule)."""
import json, os, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from PIL import Image
from quick import Quick
from mid_fit import split
nets, out, eyes = sys.argv[1:4]; V = [a.split("=", 1) for a in sys.argv[4:]]
for e in eyes.split(","):
    q = Quick(nets.replace("*", e), "plex_3mm_export", int(e), scan=int(os.environ.get("SCAN", 0)))
    for n, f in V:
        numbers = json.load(open(f)) if f != "-" else {}; im = q.draw(split(numbers) if "level" in numbers or "wide" in numbers else numbers); os.makedirs(f"{out}/{n}", exist_ok=True); Image.fromarray(im["deep"]).save(f"{out}/{n}/pk_{e}_deep.png"); Image.fromarray(im["superficial"]).save(f"{out}/{n}/pk_{e}.png")
