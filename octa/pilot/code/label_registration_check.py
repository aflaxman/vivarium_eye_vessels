"""Experiment: where does a label lie on its picture, to a fraction of a pixel, and which images fail the
whole-pixel test of 05_finish_sets.py (mean grey under the label highest without a shift), and why.

    /opt/vev/bin/python -I -B label_registration_check.py > ../work/logs/label_registration_check.log

For every set, label and image: the mean grey under the label where it is and moved by one pixel either way
along rows and along columns. A parabola through the three values of an axis gives the shift at which the grey
under the label would be highest: 0 for a label that lies on its picture, +-0.5 for one that is half a pixel
off. A wide label on a wide vessel has a flat top, so its whole-pixel test can fail by noise while the fitted
shift stays near 0; a label that is truly displaced shows as a mean shift over the 128 images that is not 0.
Reads the finished sets and the records of the renders; writes work/label_registration.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import common as c  # noqa: E402


def under(picture: np.ndarray, label: np.ndarray, shift: int, axis: int) -> float:
    """Mean grey under the label moved by a whole number of pixels (rows of the border left out)."""
    moved = np.roll(label, shift, axis=axis)
    inner = np.zeros_like(label)
    inner[2:-2, 2:-2] = True
    return float(picture[moved & inner].mean())


def fitted_shift(low: float, here: float, high: float) -> float:
    """Top of the parabola through the grey at -1, 0 and +1 pixel; nan where the three do not bend down."""
    bend = low - 2.0 * here + high
    return float(0.5 * (low - high) / bend) if bend < 0 else float("nan")


def acquisition_note(network: str, instrument: str, sample: str) -> str:
    record = json.loads((c.RECORDS / f"render_{instrument}_{network}_{sample}.json").read_text())
    s = record["strengths"]
    if instrument == "physics":
        events = [e for volume in record["events"] for e in volume]
        largest = max((max(abs(v) for v in e["offset_um"]) for e in events if e["kind"] == "motion"), default=0.0)
        kinds = sorted({e["kind"] for e in events})
        return (f"noise x{s['noise']:.2f}, defocus {s['defocus_um']:.0f} um, doubling {s['doubling_um']:.0f} um, blink {s['blink']:.2f}, "
                f"events {len(events)} {kinds}, largest offset {largest:.0f} um, beam {record['preset']['beam_fwhm_um']:.1f} um, grey {record['grey_mean']}")
    e = record["events"]
    return (f"defocus {s['defocus_um']:.0f} um, tilt {s['tilt']:.2f}, floaters {s['floaters']:.2f}, blinks {s['blinks']:.2f}, motion x{s['motion']:.2f}, "
            f"breaks {[v['breaks'] for v in e]}, largest shift {record['info']['largest_shift_px']} px, bands {record['info']['bands']}, grey {record['grey_mean']}")


def second_copies() -> dict:
    """How often the sampler of each instrument drew a picture that shows its vessels twice in places: the
    thin-volume instrument misregisters its second volume as a whole (doubling_um), the picture-plane one
    displaces B-scans of either volume (breaks) and its hard labels follow the first volume."""
    out: dict = {}
    physics = [json.loads(p.read_text()) for p in sorted(c.RECORDS.glob("render_physics_mesh_*.json"))]
    doubled = {r["sample"]: round(r["strengths"]["doubling_um"], 1) for r in physics if r["strengths"]["doubling_um"] > 0}
    out["physics_doubling_um"] = doubled
    print(f"thin-volume instrument: {len(doubled)} of {len(physics)} acquisitions with a misregistered second volume (um): {doubled}")
    export = [json.loads(p.read_text()) for p in sorted(c.RECORDS.glob("render_export_mesh_*.json"))]
    second = {r["sample"]: [r["events"][1]["breaks"], r["events"][1]["largest_shift_quarter_px"] / 4.0] for r in export if len(r["events"]) > 1 and r["events"][1]["breaks"] > 0}
    first = {r["sample"]: [r["events"][0]["breaks"], r["events"][0]["largest_shift_quarter_px"] / 4.0] for r in export if r["events"][0]["breaks"] > 0}
    out["export_breaks_second_volume"] = second
    out["export_breaks_first_volume"] = first
    print(f"picture-plane instrument: {len(first)} of {len(export)} acquisitions with a break in the first volume (the labels follow it), "
          f"{len(second)} with a break in the second (the labels do not); second volume [breaks, largest shift px]: {second}")
    return out


def main() -> None:
    out: dict = {"second_copies": second_copies()}
    for network, instrument in c.COMBINATIONS:
        for slab in c.SLABS:
            name = c.set_name(network, instrument, slab)
            folder = c.SETS / name
            labels = c.SVC_LABELS if slab == "svc" else c.DVC_LABELS
            ids = sorted(p.stem for p in (folder / "images").glob("*.png"))
            entry: dict = {}
            for label_name in labels:
                shifts_rows, shifts_cols, shifts_cols_eye, failing, contrast = [], [], [], [], []
                for i in ids:
                    label = np.asarray(Image.open(folder / "labels" / label_name / f"{i}.png")) > 127
                    if not label.any():
                        continue
                    picture = np.asarray(Image.open(folder / "images" / f"{i}.png")).astype(float)
                    here = under(picture, label, 0, 0)
                    rows = (under(picture, label, -1, 0), here, under(picture, label, 1, 0))
                    cols = (under(picture, label, -1, 1), here, under(picture, label, 1, 1))
                    shifts_rows.append(fitted_shift(*rows))
                    shifts_cols.append(fitted_shift(*cols))
                    shifts_cols_eye.append(-shifts_cols[-1] if c.mirrored(int(i[1:5])) else shifts_cols[-1])
                    contrast.append(here - picture.mean())
                    if not (here > max(rows[0], rows[2], cols[0], cols[2])):
                        failing.append(dict(sample=i, grey_rows=[round(v, 2) for v in rows], grey_cols=[round(v, 2) for v in cols],
                                            picture_mean=round(float(picture.mean()), 1), acquisition=acquisition_note(network, instrument, i)))
                r, k, ke = np.array(shifts_rows), np.array(shifts_cols), np.array(shifts_cols_eye)
                entry[label_name] = dict(
                    images=len(shifts_rows), failing=len(failing),
                    shift_rows_px=dict(mean=float(np.nanmean(r)) if len(r) else None, sd=float(np.nanstd(r)) if len(r) else None, no_top=int(np.isnan(r).sum())),
                    shift_cols_px=dict(mean=float(np.nanmean(k)) if len(k) else None, sd=float(np.nanstd(k)) if len(k) else None, no_top=int(np.isnan(k).sum())),
                    shift_cols_before_mirror_px=dict(mean=float(np.nanmean(ke)) if len(ke) else None, sd=float(np.nanstd(ke)) if len(ke) else None),
                    grey_under_label_minus_picture_mean=float(np.mean(contrast)) if contrast else None, failing_images=failing)
                if shifts_rows:
                    print(f"{name} {label_name}: {len(shifts_rows)} images, {len(failing)} fail the whole-pixel test; fitted shift rows {np.nanmean(r):+.3f} +- {np.nanstd(r):.3f} px, "
                          f"columns {np.nanmean(k):+.3f} +- {np.nanstd(k):.3f} px, columns before the mirror {np.nanmean(ke):+.3f} +- {np.nanstd(ke):.3f} px (no top: {int(np.isnan(r).sum())}, {int(np.isnan(k).sum())}); grey under label minus picture mean {np.mean(contrast):+.1f}")
                else:
                    print(f"{name} {label_name}: every label empty")
                for f in failing:
                    print(f"    FAILS {f['sample']}: rows {f['grey_rows']} columns {f['grey_cols']} picture mean {f['picture_mean']}; {f['acquisition']}")
            out[name] = entry
    c.write_json(c.WORK / "label_registration.json", out)


if __name__ == "__main__":
    main()
