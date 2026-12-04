"""Does every stored label lie on its stored picture? Two measures on the files of the sets, as they are.

    /opt/vev/bin/python -I -B registration.py [NAME ...]      -> work/registration.json; exit code = sets with a fault

For every set, label and picture (every acquisition):
  a  the pilot's test (pilot/code/label_registration_check.py): the mean grey under the label where it is
     and moved by one pixel up, down, left and right; the label passes if the grey is highest where it is;
     a parabola through the three values of an axis gives the shift at which it would be highest;
  b  the renderer's (octa_render.registration): correlation of label and picture under shifts of -3 to 3
     pixels on both axes, the peak refined by a parabola; (dx, dy) = (0, 0) is registered;
  c  the mirror: the label must fit its picture better than the picture flipped left to right; and the
     fitted column shift must turn its sign between odd and even seeds (even seeds are stored mirrored);
  d  the eye: the picture is brighter under the label than under the label moved by 3 pixels (mean of the
     four directions), in SDs of the picture; the same label laid on the picture of the next eye of the
     set gives nothing; a deep label laid on the superficial picture of the same name gives nothing either
     (so no deep picture is its superficial picture).
A set has a fault if a label of it fails c for any picture, lies more than 0.5 px off by b in the mean, or
fits the next eye's picture as well as its own.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import common as c  # noqa: E402
import policies as P  # noqa: E402  (for the renderer's registration)

R = P.R


def under(picture: np.ndarray, label: np.ndarray, shift: int, axis: int) -> float:
    """Mean grey under the label moved by a whole number of pixels (the border left out); the pilot's."""
    moved = np.roll(label, shift, axis=axis)
    inner = np.zeros_like(label)
    inner[3:-3, 3:-3] = True
    pick = moved & inner
    return float(picture[pick].mean()) if pick.any() else float("nan")


def fitted_shift(low: float, here: float, high: float) -> float:
    bend = low - 2.0 * here + high
    return float(0.5 * (low - high) / bend) if bend < 0 else float("nan")


def stands_out(picture: np.ndarray, label: np.ndarray) -> float:
    beside = np.mean([under(picture, label, s, a) for s in (-3, 3) for a in (0, 1)])
    return float((under(picture, label, 0, 0) - beside) / max(picture.std(), 1e-9))


def one_set(folder: Path) -> tuple[dict, list[str]]:
    ids = sorted(p.stem for p in (folder / "images").glob("*.png"))
    names = sorted(p.name for p in (folder / "labels").iterdir() if p.is_dir())
    seeds = sorted({int(i[1:5]) for i in ids})
    next_eye = {s: seeds[(k + 1) % len(seeds)] for k, s in enumerate(seeds)}
    superficial = None
    if folder.name.endswith("_dvc"):
        superficial = folder.parent / (folder.name[: -len("dvc")] + "svc")
    out, faults = {}, []
    for name in names:
        rows = []
        for i in ids:
            label = c.read_png(folder / "labels" / name / f"{i}.png") > 127
            if not label.any():
                rows.append(dict(sample=i, empty=True))
                continue
            picture = c.read_png(folder / "images" / f"{i}.png").astype(float)
            seed = int(i[1:5])
            here = under(picture, label, 0, 0)
            r = (under(picture, label, -1, 0), here, under(picture, label, 1, 0))
            k = (under(picture, label, -1, 1), here, under(picture, label, 1, 1))
            corr = R.registration(label, picture)
            flipped = float(np.corrcoef(label[3:-3, 3:-3].ravel().astype(float), picture[:, ::-1][3:-3, 3:-3].ravel())[0, 1])  # as the renderer's at_zero, on the flipped picture
            other_path = folder / "images" / f"e{next_eye[seed]}_a0.png"
            row = dict(sample=i, empty=False, even=c.mirrored(seed), passes_whole_pixel=bool(here > max(r[0], r[2], k[0], k[2])), shift_rows=fitted_shift(*r), shift_cols=fitted_shift(*k),
                       dx=corr["dx"], dy=corr["dy"], at_zero=corr["at_zero"], on_flipped_picture=flipped, stands_out=stands_out(picture, label),
                       stands_out_on_next_eye=stands_out(c.read_png(other_path).astype(float), label))
            if superficial is not None:
                row["stands_out_on_superficial_picture"] = stands_out(c.read_png(superficial / "images" / f"{i}.png").astype(float), label)
            rows.append(row)
        full = [r for r in rows if not r["empty"]]
        entry: dict = dict(pictures=len(rows), empty_labels=len(rows) - len(full))
        if full:
            odd, even = [r for r in full if not r["even"]], [r for r in full if r["even"]]
            mean = lambda group, key: float(np.nanmean([r[key] for r in group])) if group else None  # noqa: E731
            entry.update(
                fails_whole_pixel_test=sum(not r["passes_whole_pixel"] for r in full),
                shift_rows_px=dict(odd=mean(odd, "shift_rows"), even=mean(even, "shift_rows")), shift_cols_px=dict(odd=mean(odd, "shift_cols"), even=mean(even, "shift_cols")),
                renderer_dx_px=dict(odd=mean(odd, "dx"), even=mean(even, "dx"), largest=float(np.max(np.abs([r["dx"] for r in full])))),
                renderer_dy_px=dict(odd=mean(odd, "dy"), even=mean(even, "dy"), largest=float(np.max(np.abs([r["dy"] for r in full])))),
                correlation_with_its_picture=mean(full, "at_zero"), correlation_with_the_flipped_picture=mean(full, "on_flipped_picture"),
                fits_the_flipped_picture_as_well=sum(r["on_flipped_picture"] >= r["at_zero"] for r in full),
                stands_out_sd=mean(full, "stands_out"), stands_out_on_next_eye_sd=mean(full, "stands_out_on_next_eye"),
                fits_the_next_eye_as_well=sum(r["stands_out_on_next_eye"] >= r["stands_out"] for r in full),
            )
            if superficial is not None:
                entry["stands_out_on_superficial_picture_sd"] = mean(full, "stands_out_on_superficial_picture")
                entry["fits_the_superficial_picture_as_well"] = sum(r["stands_out_on_superficial_picture"] >= r["stands_out"] for r in full)
            if entry["fits_the_flipped_picture_as_well"]:
                faults.append(f"{folder.name} {name}: {entry['fits_the_flipped_picture_as_well']} labels fit the flipped picture as well")
            if max(abs(entry["renderer_dx_px"][g] or 0.0) for g in ("odd", "even")) > 0.5 or max(abs(entry["renderer_dy_px"][g] or 0.0) for g in ("odd", "even")) > 0.5:
                faults.append(f"{folder.name} {name}: more than half a pixel off")
            if entry["fits_the_next_eye_as_well"]:
                faults.append(f"{folder.name} {name}: {entry['fits_the_next_eye_as_well']} labels fit the next eye's picture as well")
        out[name] = entry
    return out, faults


def main() -> int:
    names = sys.argv[1:] or sorted(p.name for p in c.HOME.glob("r2_*") if p.is_dir())
    path = c.WORK / "registration.json"
    import json

    result = json.loads(path.read_text()) if path.exists() else {}
    bad = 0
    for name in names:
        entry, faults = one_set(c.HOME / name)
        result[name] = dict(labels=entry, faults=faults)
        bad += bool(faults)
        c.write_json(path, result)
        for label, e in entry.items():
            if "shift_rows_px" not in e:
                c.say(f"{name} {label}: every label empty")
                continue
            c.say(f"{name} {label}: {e['pictures']} pictures, {e['empty_labels']} empty, {e['fails_whole_pixel_test']} fail the whole-pixel test; renderer dx odd {e['renderer_dx_px']['odd']:+.3f} even {e['renderer_dx_px']['even']:+.3f} "
                  f"dy {e['renderer_dy_px']['odd']:+.3f} {e['renderer_dy_px']['even']:+.3f} (largest {e['renderer_dx_px']['largest']:.2f}, {e['renderer_dy_px']['largest']:.2f}); flipped as good: {e['fits_the_flipped_picture_as_well']}; "
                  f"stands out {e['stands_out_sd']:+.2f} sd, on the next eye {e['stands_out_on_next_eye_sd']:+.2f}" + (f", on the superficial picture {e['stands_out_on_superficial_picture_sd']:+.2f}" if "stands_out_on_superficial_picture_sd" in e else ""))
        for fault in faults:
            c.say("FAULT", fault)
    return bad


if __name__ == "__main__":
    sys.exit(main())
