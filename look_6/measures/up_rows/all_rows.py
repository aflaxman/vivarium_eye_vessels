"""all_rows.py OUT.json FOLDER EYE,EYE,...   or   all_rows.py OUT.json NAME=PICTURE ... : every row of the superficial table of 7.9 whose definition was found, picture by picture (about 15 seconds a picture, one process). A folder holds pk_EYE.png. Rows 1 to 6, 12 and 14 to 18 are those of table79.py, row 10 is number 8 of rooted.py, row 11 the outline of rim_now.py (all waves from 3 to 29 a round; "11 (3 to 7)" the first of the two bands that the script prints)."""
import hashlib, json, sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
warnings.filterwarnings("ignore")
import numpy as np
import table79
from outline import G
from rooted import numbers as rooted
from haze_get import get
from rim_now import row as rim
ROWS = json.loads((Path(__file__).resolve().parent / "rows_of_the_table.json").read_text())


def of(path):
    raw = G(path); t = table79.rows(raw); v = {str(r["row"]): float(t[r["key"]]) for r in ROWS if r["key"] in t}
    v["10"] = float(rooted(raw)[8]); a, b = rim(get(path))[-2:]; v["11"] = float(np.hypot(a, b)); v["11 (3 to 7)"] = float(a); return v


if __name__ == "__main__":
    out, rest = sys.argv[1], sys.argv[2:]
    pictures = dict(a.split("=", 1) for a in rest) if "=" in rest[0] else {e: f"{rest[0]}/pk_{e}.png" for e in rest[1].split(",")}
    R = {}
    for n, p in pictures.items():
        R[n] = {"picture": p, "md5": hashlib.md5(Path(p).read_bytes()).hexdigest(), "rows": of(p)}; print(n, " ".join(f"{k}: {v:.4g}" for k, v in R[n]["rows"].items()), flush=True)
    json.dump(R, open(out, "w"), indent=1)
