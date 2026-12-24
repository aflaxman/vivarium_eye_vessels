"""Pictures of make.py against the prints, a row a variant (means over eyes and seeds): python tell.py FOLDER VARIANT ... """
import json, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
TP = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"
sys.path[:0] = [TP, TP + "/..", TP + "/../probe"]
import numpy as np
from PIL import Image
from calibre import calibre
from crossers import strip as crossers
from make_tiles import grey
from mid import mid
from numbers12 import R, numbers12, targets_12
from strip import strip
from towards import towards
from trunks import trunks
reference = grey(str(R / "controls_19" / "terheyden.png")); m, d, groups = targets_12()
show = ["sc two", "alike", "beside wide", "in wide", "cells", "strand", "stream", "holes", "rim holes", "power", "spectrum"]


def as_print(image, via=333):
    big = Image.fromarray(image).convert("L").resize((1024, 1024), Image.BICUBIC).resize((via, via), Image.BICUBIC)
    return np.asarray(big.resize((300, 300), Image.LANCZOS))


def numbers(path, is_print=False):
    pic = grey(str(path)) if is_print else as_print(np.asarray(Image.open(path).convert("L")))
    q = "/dev/shm/look2/tell.png"; Image.fromarray(pic).save(q)
    z = numbers12(grey(q), reference); z = {k: float(np.sqrt(np.mean(np.clip((np.array(z[k]) - m[k]) / d[k], -8, 8) ** 2))) for k in groups}
    s, c, w, mm, t = strip(q), crossers(q)[0], trunks(q)[1], mid(q)[0], towards(q)
    sl = np.array(calibre(q)[1])
    return {"mean": np.nanmean(list(z.values())), "b15": s[0][2], "b20": s[0][3], "b25": s[0][4], "sp15": s[2][0], "sp25": s[2][1], "cr20": c[1][0], "cr25": c[2][0], "w1": w[0], "w2": w[1], "w3": w[2],
            "along": np.median(np.abs(sl[:, 0])) if sl.ndim == 2 and len(sl) else np.nan, "mid": mm[0], "ends": mm[1], "wide .3-.5": t[2][0], "wide .5-.8": t[3][0], "wide .8-1.2": t[4][0], ">35 .8-1.2": t[4][1], **{g: z.get(g, np.nan) for g in show}}


if __name__ == "__main__":
    folder = Path(sys.argv[1]); keep = folder / "numbers.json"; K = json.loads(keep.read_text()) if keep.exists() else {}
    P = Path(str(R)); prints = {"sacconi": P / "look10_reader_kit/real/real_1.png", "singer": P / "look10_reader_kit/real/real_2.png", "zheng": P / "controls_19/zheng.png", "terheyden": P / "controls_19/terheyden.png"}
    def row(name, rows):
        a = {k: np.nanmean([r[k] for r in rows]) for k in rows[0]}
        print(f"{name:20s}" + " ".join(f"{a[k]:7.2f}" for k in a), flush=True); return a
    first = [numbers(p, True) for p in prints.values()] if "prints" not in K else K["prints"]
    K["prints"] = first
    print(f"{'':20s}" + " ".join(f"{k[:7]:>7s}" for k in first[0]))
    row("prints", first); lo = {k: min(r[k] for r in first) for k in first[0]}; hi = {k: max(r[k] for r in first) for k in first[0]}
    print(f"{'  from':20s}" + " ".join(f"{lo[k]:7.2f}" for k in lo)); print(f"{'  to':20s}" + " ".join(f"{hi[k]:7.2f}" for k in hi))
    for v in sys.argv[2:]:
        rows = []
        for p in sorted(folder.glob(f"{v}_*_*.png")):
            if p.name.rsplit("_", 2)[0] != v:
                continue
            if p.name not in K:
                K[p.name] = numbers(p)
            rows.append(K[p.name])
        if rows:
            row(f"{v} ({len(rows)})", rows)
        keep.write_text(json.dumps(K))
