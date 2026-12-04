"""The row that needs no training: the pictures of the three sets by the measures of the macula harness.

    octa/macula/harness/py.sh code/tt_pictures.py measure [ROOT SEED]    one picture, or every picture that has no result yet
    octa/macula/harness/py.sh code/tt_pictures.py table                  -> work/pictures.json (the rows of the tables)

A picture is the superficial slab of the FIRST acquisition of an eye as it lies in the sets (sets/ROOT/g1_units_svc/
images/e<seed>_a0.png; an even seed is turned back from its mirrored form), 24 eyes per root. It is measured by
`mh_pictures.measure_picture(picture, "angiovue_3mm")` of octa/macula/harness, imported from where it lies and
unchanged: the continuity experiment's measures (closed share at the cut that leaves 15 mm/mm2 of line, and the rest),
the thin-twigs counter of vessels that stand out on circles about the fovea, and its verification's counter of bright
lines and spokes. The real values are those of the harness's own reference (real_reference.json: ROSE-1, the 30 scans
of the training folder, numbers only), read from that file: no real picture is opened here.

NOT the harness's instrument: the harness renders a network through the chain of the continuity experiment; these
pictures are the sets' own, from the renderer of round 2 in the form "all" (every capillary at full signal). So these
numbers stand beside the real ones and beside each other, not beside the harness's tables of other networks.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402

OUT = tp.WORK / "pictures"
DEVICE = "angiovue_3mm"
CLOSED = "closed share at the cut that leaves 15 mm/mm2 of line"
RATER = "rater's closed share (picture enlarged twice, cut 0.4 W)"
LENGTH = "length of line at 0.5 W (mm/mm2)"
LINKS = "share of the line in links at 14 mm/mm2"


def measure(root: str, seed: int) -> None:
    path = OUT / f"{root}_{seed}.json"
    if path.exists():
        return
    import numpy as np
    from PIL import Image

    sys.path.insert(0, str(tp.MACULA_HARNESS))
    import mh_pictures as MP  # the macula harness's, unchanged

    assert Path(MP.__file__).resolve().parent == tp.MACULA_HARNESS.resolve()
    t0 = time.time()
    img = np.asarray(Image.open(tp.SETS / root / "g1_units_svc" / "images" / f"{tp.sample_id(seed, 0)}.png").convert("L"))
    if seed % 2 == 0:
        img = np.ascontiguousarray(img[:, ::-1])  # as rendered
    result = MP.measure_picture(img, DEVICE)
    result.update(root=root, seed=seed, sample=tp.sample_id(seed, 0), seconds=round(time.time() - t0, 1))
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, indent=1))
    tmp.rename(path)
    print(f"{time.strftime('%H:%M:%S', time.gmtime())} measured {root} {seed} in {result['seconds']} s: bright lines on 1.2 mm {result['mycount']['T 0.50']['1.20']}, "
          f"spokes {result['mycount']['spokes']['1.20']}, closed share {result['rows'][CLOSED]}", flush=True)


def value(result: dict, key: tuple) -> float | None:
    v = result
    for k in key:
        v = v.get(k) if isinstance(v, dict) else None
        if v is None:
            return None
    return float(v)


def table() -> None:
    import numpy as np

    real = json.loads((tp.MACULA_HARNESS / "real_reference.json").read_text())
    got = {root: {seed: json.loads((OUT / f"{root}_{seed}.json").read_text()) for seed in tp.SEEDS if (OUT / f"{root}_{seed}.json").exists()} for root in tp.ROOTS}
    n = {root: len(got[root]) for root in tp.ROOTS}

    def real_counter(block: str, *key: str) -> str:
        v = real[block][DEVICE]
        for k in key:
            v = v[k]
        return f"{v['mean']:.1f} +- {v['sd']:.1f} (mean and SD of {v['n']} scans)"

    def real_row(name: str, digits: int) -> str:
        v = real["pictures"][DEVICE]["rows"][name]
        return f"{v['median']:.{digits}f} (median; SD {v['sd']:.{digits}f}; {v['n']} scans)"

    quantities = [
        ("bright lines at or above 0.50 of the plateau across the circle of 1.2 mm", ("mycount", "T 0.50", "1.20"), 1, real_counter("mycount", "T 0.50", "1.20")),
        ("the same across the circle of 0.8 mm", ("mycount", "T 0.50", "0.80"), 1, real_counter("mycount", "T 0.50", "0.80")),
        ("bright lines at or above 0.60 of the plateau across the circle of 1.2 mm", ("mycount", "T 0.60", "1.20"), 1, real_counter("mycount", "T 0.60", "1.20")),
        ("spokes among all crossings of the circle of 1.2 mm (the thin-twigs counter: straight over 200 um, within 20 degrees of the radius)", ("spokes", "spokes", "1.20"), 1, real_counter("spokes", "spokes", "1.20")),
        ("the same on the circle of 0.8 mm", ("spokes", "spokes", "0.80"), 1, real_counter("spokes", "spokes", "0.80")),
        ("straight radial lines among all crossings of the circle of 1.2 mm (the verification's counter: 3 um rms from a line over 150 um); a row the addendum does not name", ("mycount", "spokes", "1.20"), 1,
         real_counter("mycount", "spokes", "1.20")),
        ("vessels that stand out from the local bed on the circle of 1.2 mm (the thin-twigs counter)", ("spokes", "stand_out", "1.20"), 1, real_counter("spokes", "stand_out", "1.20")),
        (CLOSED, ("rows", CLOSED), 3, real_row(CLOSED, 3)),
        (RATER, ("rows", RATER), 3, real_row(RATER, 3)),
        (LINKS, ("rows", LINKS), 3, real_row(LINKS, 3)),
        (LENGTH, ("rows", LENGTH), 1, real_row(LENGTH, 1)),
    ]
    rows = []
    for name, key, digits, real_text in quantities:
        row = {"quantity": name, "real": real_text}
        per = {root: {seed: value(r, key) for seed, r in got[root].items()} for root in tp.ROOTS}
        for root in tp.ROOTS:
            v = np.array([x for x in per[root].values() if x is not None], float)
            row[root] = f"{v.mean():.{digits}f} +- {v.std(ddof=1):.{digits}f} ({v.size} eyes)" if v.size > 1 else "-"
            row[f"{root}_mean"], row[f"{root}_sd"], row[f"{root}_n"] = (float(v.mean()), float(v.std(ddof=1)), int(v.size)) if v.size > 1 else (None, None, int(v.size))
        for root in ("S", "Bs"):
            d = np.array([per[root][s] - per["U"][s] for s in tp.SEEDS if per[root].get(s) is not None and per["U"].get(s) is not None], float)
            if d.size > 1:
                lower = int((d < 0).sum())
                row[f"{root}_minus_U"] = f"{d.mean():+.{digits}f} +- {d.std(ddof=1):.{digits}f}; lower in {lower} of {d.size} eyes, higher in {int((d > 0).sum())}"
                row[f"{root}_minus_U_mean"], row[f"{root}_minus_U_sd"], row[f"{root}_lower_in"], row[f"{root}_higher_in"] = float(d.mean()), float(d.std(ddof=1)), lower, int((d > 0).sum())
        rows.append(row)
    doc = {
        "note": ("One superficial picture per eye and kind of trees (the first acquisition as it lies in the sets), 24 eyes, measured by `measure_picture` of the macula harness "
                 "(`octa/macula/harness/mh_pictures.py`, unchanged). In a cell: mean +- SD between eyes. In a difference: mean +- SD of the 24 differences eye by eye. Real: the harness's own "
                 "reference of ROSE-1 (the 30 scans of the training folder, which hold this project's training and validation parts and no test image; numbers only). These pictures are the "
                 "sets' own (renderer of round 2, form 'all'), not the harness's instrument: the counts of bright lines hang on how bright a renderer shows a thin vessel, and neither renderer "
                 "is fitted for that."),
        "pictures_measured": n, "device": DEVICE, "rows": rows, "written_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
    }
    (tp.WORK / "pictures.json").write_text(json.dumps(doc, indent=1))
    print(f"pictures: {n}; table written to {tp.WORK / 'pictures.json'}")
    for row in rows:
        print(f"  {row['quantity'][:70]}: real {row['real']} | U {row['U']} | S {row['S']} | B* {row['Bs']} | S-U {row.get('S_minus_U', '-')} | B*-U {row.get('Bs_minus_U', '-')}")


if __name__ == "__main__":
    if sys.argv[1] == "measure":
        if len(sys.argv) > 2:
            measure(sys.argv[2], int(sys.argv[3]))
        else:
            for seed in tp.SEEDS:
                for root in tp.ROOTS:
                    if (tp.SETS / root / "g1_units_svc" / "images" / f"{tp.sample_id(seed, 0)}.png").exists():
                        measure(root, seed)
    else:
        table()
