"""How far beside the centre line of its vessel a hand-drawn line lies, and a variant of the line labels that wanders
as the graders' lines do.

    /opt/vev/bin/python -I -B wander.py measure     ROSE-1 training parts -> out/line_offsets.json (numbers only)
    /opt/vev/bin/python -I -B wander.py test        planted: a straight line wanders by the asked amount and stays one line
    /opt/vev/bin/python -I -B wander.py sets        sets/g1w_<pattern>_svc from sets/g1_<pattern>_svc: the thin label redrawn with the wander

measure: for every pixel of the graders' lines, the distance to the nearest centre line that the picture shows (the
candidates of grader.front); its distribution, and how long an offset lasts along a line (the autocorrelation of the
distance along the traced paths). The rule's own lines lie ON the centre lines of the picture (distance 0), so a network
trained on them is taught a precision that the graders' lines do not have.

The wander: the whole line label is moved by a smooth random displacement (two components of white noise smoothed over
the picture so that their autocorrelation falls to 1/e at LENGTH pixels, each scaled to an SD of SIGMA pixels), so that
lines, branchings and crossings move together, and thinned to one pixel again. SIGMA and LENGTH are read from out/line_offsets.json (the graders' numbers). The random numbers are fixed by
the name of the picture.
"""

from __future__ import annotations

import json
import shutil
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402
import grader as gr  # noqa: E402

EIGHT = np.ones((3, 3), bool)


def measure() -> None:
    import measure_graders as mg

    out = {}
    for name in ("rose1_svc", "rose1_dvc"):
        distances, lags = [], {k: [] for k in (1, 2, 4, 8, 16)}
        for s in mg.load_train(name):
            f = mg.front_of(name, s)
            lines = s.centre & s.valid
            if name == "rose1_svc":
                lines = lines & ~mg.thick_of(s)  # the lines off the thick vessels: on a wide vessel "beside the centre line" means something else
            d = ndi.distance_transform_edt(~f.skeleton)
            distances.append(d[lines])
            for path in gr.ms.trace_paths(lines, least=24):
                x = d[path[:, 0], path[:, 1]]
                x = x - x.mean()
                if x.std() == 0:
                    continue
                for k in lags:
                    lags[k].append(float(np.mean(x[:-k] * x[k:]) / np.mean(x * x)))
        d = np.concatenate(distances)
        share = {"0 px": float(np.mean(d == 0)), "1 px": float(np.mean(d == 1)), "1.4 px": float(np.mean(np.isclose(d, np.sqrt(2)))), "2 px": float(np.mean(d == 2)), "more": float(np.mean(d > 2))}
        auto = {str(k): float(np.mean(v)) for k, v in lags.items()}
        # the SD of a sideways Gaussian offset that leaves the measured share of pixels on the centre line itself: a pixel
        # stays "on" while the offset is under half a pixel
        from scipy.special import erfinv

        sigma = float(0.5 / (np.sqrt(2.0) * erfinv(share["0 px"])))
        # the length over which an offset lasts: where the autocorrelation of the distance falls to 1/e (between the measured lags)
        ks, values = np.array(sorted(lags)), np.array([auto[str(k)] for k in sorted(lags)])
        below = np.nonzero(values < np.exp(-1.0))[0]
        length = float(np.interp(np.exp(-1.0), values[: below[0] + 1][::-1], ks[: below[0] + 1][::-1])) if len(below) and below[0] > 0 else float(ks[0] if len(below) else ks[-1])
        out[name] = dict(pixels=int(len(d)), mean_distance_px=float(d.mean()), share_by_distance=share, autocorrelation_of_the_distance_by_lag_px=auto, SIGMA_px=sigma, LENGTH_px=length)
        print(name, json.dumps(out[name]))
    (g.OUT / "line_offsets.json").write_text(json.dumps(out, indent=1))


def wander_lines(lines: np.ndarray, sigma: float, length: float, seed: int) -> np.ndarray:
    """A one-pixel line label moved by a smooth random displacement: every point of the picture is shifted by a vector
    whose two components are white noise smoothed over the picture so that their autocorrelation falls to 1/e at
    `length` px, each scaled to an SD of `sigma` px (so the offset across any line has that SD). Lines, branchings and
    crossings move together and stay joined: the lines are grown to three pixels, moved, and thinned again.
    (A first version moved each path between two branchings by itself and held the branchings still: in a net, where
    paths are a few pixels long, that left two thirds of the pixels where they were; the graders' lines leave one third.)"""
    lines = np.asarray(lines, dtype=bool)
    if not lines.any():
        return lines.copy()
    rng = np.random.default_rng(seed)
    smooth = max(length / 2.0, 0.5)  # a Gaussian of SD s gives an autocorrelation that falls to 1/e at 2 s
    scale = sigma * 2.0 * smooth * np.sqrt(np.pi)  # white noise smoothed in two dimensions has an SD of 1 / (2 s sqrt(pi))
    pad = int(np.ceil(4 * smooth))
    shape = (lines.shape[0] + 2 * pad, lines.shape[1] + 2 * pad)
    dr = scale * ndi.gaussian_filter(rng.normal(size=shape), smooth)[pad:-pad, pad:-pad]
    dc = scale * ndi.gaussian_filter(rng.normal(size=shape), smooth)[pad:-pad, pad:-pad]
    rr, cc = np.indices(lines.shape, dtype=float)
    grown = ndi.binary_dilation(lines, structure=EIGHT).astype(float)
    moved = ndi.map_coordinates(grown, [rr - dr, cc - dc], order=1, mode="constant", cval=0.0) >= 0.5
    return skeletonize(moved) if moved.any() else moved


LENGTH_ASSUMED_PX = 8.0  # NOT a number of the graders: see numbers()


def numbers() -> tuple[float, float]:
    """(SIGMA, LENGTH) of the wander. SIGMA is the graders' number: the sideways SD that leaves the measured share of their
    line pixels (32 %, lines off thick, ROSE-1 superficial training part) on the centre line of the picture. LENGTH is an
    ASSUMPTION: the measurement gives no length (the distance to the nearest centre line of a dense net loses its
    correlation within 2 px along a line, because the nearest centre line changes, not because a hand jumps); a drawn line
    is smooth, so the offset is made to last 8 px, the length of a piece of the front end."""
    doc = json.loads((g.OUT / "line_offsets.json").read_text())["rose1_svc"]
    return float(doc["SIGMA_px"]), LENGTH_ASSUMED_PX


def test() -> int:
    ok = True
    for sigma, length in ((0.6, 4.0), (1.0, 8.0), (1.2, 8.0)):
        lines = np.zeros((120, 304), bool)
        lines[60, 10:294] = True
        rows = []
        for seed in range(20):
            moved = wander_lines(lines, sigma, length, seed)
            r, c = np.nonzero(moved)
            inner = (c > 30) & (c < 274)
            rows.append((float(np.sqrt(np.mean((r[inner] - 60.0) ** 2))), int(ndi.label(moved, structure=EIGHT)[1]), float(np.mean(r[inner] == 60)), int(moved.sum())))
        sd, parts, on, px = (np.array([row[i] for row in rows]) for i in range(4))
        from scipy.special import erf

        expect_on = float(erf(0.5 / (sigma * np.sqrt(2.0))))
        good = abs(sd.mean() / sigma - 1.0) <= 0.3 and (parts == 1).all() and abs(on.mean() - expect_on) <= 0.12
        ok &= bool(good)
        print(("PASS " if good else "FAIL ") + f"wander of SD {sigma} px lasting {length} px: sideways SD of the moved line {sd.mean():.2f} px (20 draws), share of its pixels still on the line {on.mean():.2f} "
              f"(a Gaussian offset of that SD leaves {expect_on:.2f}), connected lines {parts.min()} to {parts.max()}, pixels {px.mean():.0f} (284 before)")
    lines = np.zeros((80, 80), bool)
    lines[40, 5:75] = True
    lines[5:75, 40] = True
    parts = [int(ndi.label(wander_lines(lines, 1.2, 8.0, seed), structure=EIGHT)[1]) for seed in range(20)]
    good = max(parts) == 1
    ok &= good
    print(("PASS " if good else "FAIL ") + f"a crossing stays a crossing: one connected line in {parts.count(1)} of 20 draws")
    return 0 if ok else 1


def sets() -> None:
    sigma, length = numbers()
    for pattern in ("units", "sprouts"):
        source, target = g.SETS / f"g1_{pattern}_svc", g.SETS / f"g1w_{pattern}_svc"
        if not (source / "meta.json").exists():
            print("not there:", source)
            continue
        meta = json.loads((source / "meta.json").read_text())
        ids = sorted(p.stem for p in (source / "images").glob("*.png"))
        lm = g.set_maker("label_measures")
        records = {}
        base = json.loads((g.OUT / "sets" / f"g1_{pattern}_svc.json").read_text())
        for sid in ids:
            for sub in ("images", "labels/all", "labels/thick"):
                (target / sub).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / sub / f"{sid}.png", target / sub / f"{sid}.png")
            lines = np.asarray(Image.open(source / "labels" / "thin" / f"{sid}.png")) > 127
            thick = np.asarray(Image.open(source / "labels" / "thick" / f"{sid}.png")) > 127
            # the offset was measured on the lines OFF the thick vessels; the centre lines of the thick vessels stay where they are
            # (only the lines off thick are moved: moving all of them and cutting afterwards left a second line beside every thick vessel)
            moved = (lines & thick) | (wander_lines(lines & ~thick, sigma, length, zlib.crc32(f"{pattern}|{sid}".encode())) & ~thick)
            (target / "labels" / "thin").mkdir(parents=True, exist_ok=True)
            Image.fromarray(moved.astype(np.uint8) * 255).save(target / "labels" / "thin" / f"{sid}.png", format="PNG", optimize=True)
            row = dict(base["pictures"][sid])
            thin = lm.line_measures(moved)
            thin.update(grown_fraction=float(lm.grown(moved).mean()), share_of_line_pixels_on_thick=float((moved & thick).sum() / max(moved.sum(), 1)), off_thick_mm_per_mm2=lm.line_measures(moved & ~thick)["length_mm_per_mm2"],
                        share_of_the_pixels_on_the_line_before=float((moved & lines).sum() / max(moved.sum(), 1)),
                        share_of_the_pixels_off_thick_on_the_line_before=float((moved & lines & ~thick).sum() / max((moved & ~thick).sum(), 1)))
            row["thin"] = thin
            row["thick_or_thin_fraction"] = float((thick | moved).mean())
            records[sid] = row
        meta.update(name=target.name, variant="w", variant_reason=f"the thin lines wander beside the centre line of their vessel: sideways offset of SD {sigma:.2f} px (from the share of the graders' line pixels of ROSE-1 that lie "
                    f"on a centre line of their picture, 32 %: out/line_offsets.json, training part) that lasts {length:.0f} px along the line (an assumption, not measured); all and thick are those of the set g1")
        meta["labels"] = dict(meta["labels"], thin=meta["labels"]["thin"] + f" Then the lines off the thick label are moved by a smooth random displacement (SD {sigma:.2f} px across a line, lasting {length:.0f} px), as hand-drawn lines lie beside their vessels; "
                                                                           "the centre lines inside the thick label stay.")
        (target / "meta.json").write_text(json.dumps(meta, indent=1))
        (g.OUT / "sets" / f"{target.name}.json").write_text(json.dumps(dict(set=target.name, pictures_from=base["pictures_from"], parameters=dict(base["parameters"], WANDER_SIGMA=sigma, WANDER_LENGTH=length), pictures=records), indent=1))
        on = float(np.mean([r["thin"]["share_of_the_pixels_on_the_line_before"] for r in records.values()]))
        off = float(np.mean([r["thin"]["share_of_the_pixels_off_thick_on_the_line_before"] for r in records.values()]))
        print(f"{target.name}: of the line pixels off thick, {off:.3f} lie on the line before (the graders' lines: 0.324 on a centre line of their picture)")
        print(f"{target.name}: {len(ids)} pictures; share of the wandered line pixels that lie on the line before {on:.3f}; lines {np.mean([r['thin']['length_mm_per_mm2'] for r in records.values()]):.2f} mm/mm2")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "measure":
        measure()
    elif mode == "test":
        sys.exit(test())
    elif mode == "sets":
        sets()
    else:
        raise SystemExit(__doc__)
