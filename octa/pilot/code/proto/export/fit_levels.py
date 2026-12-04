"""Fit the display white level and the background of every slab of a preset to the real pictures.

    python -I fit_levels.py PRESET [key=value ...] [--rounds 4] [--save NAME]

Per slab, by proportional steps on the stand-in renderings (two eyes, one seed):
  display.white        so that V (brightness of large vessels, grey levels) matches;
                       deeper slabs without large vessels: so that the 99th percentile matches
  background.scale     so that the SD of the grey level in the avascular zone matches
  background.cells     so that the share of zero pixels in the avascular zone matches (laplace family)
  background.offset    so that the mean grey level in the avascular zone matches (normal family)
The targets are the medians over the real pictures of the group named in fit_show.REAL.
"""
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import fitlib
import fit_show
import instrument as oi
import summarise


def main() -> None:
    args = sys.argv[1:]
    name = args[0]
    rounds = int(args[args.index("--rounds") + 1]) if "--rounds" in args else 4
    preset = fit_show.apply(oi.PRESETS[name], [a for a in args[1:] if "=" in a])
    real = fitlib.real_summary()["images"]
    # a device whose real deep slab is exported without projection removal is fitted on the slab before removal
    targets = {slab: real[key] for slab, key in fit_show.REAL[name].items() if slab in oi.SLABS or (slab == "deep_raw" and "deep" not in fit_show.REAL[name])}
    eyes = ("eye2001_6mm",) if preset.field_mm > 4 else ("eye2001_3mm", "eye2003_3mm")
    for round_index in range(rounds):
        data = fitlib.records(preset, eyes=eyes, seeds=(1, 2) if preset.field_mm < 4 else (1, 2, 3), slabs=tuple(targets), widths=False)
        by_slab = {key.split("/")[2]: entry for key, entry in summarise.summarise(data)["images"].items()}
        background, display = dict(preset.background), dict(preset.display)
        for slab, target in targets.items():
            r = by_slab[slab]
            get = lambda entry, label: entry[label]["median"] if entry[label]["n"] else float("nan")
            store = "deep" if slab == "deep_raw" else slab
            b, d = background[store], display[store]
            # one display scale for every slab of a device: the white level is fitted on the large vessels of
            # the superficial slab (the brightness of a deeper slab depends on its capillaries, not on the display)
            white = d.white * get(r, "V") / get(target, "V") if store == "superficial" else display["superficial"].white
            scale = b.scale * get(target, "zone.sd") / max(get(r, "zone.sd"), 1e-6) * white / d.white
            changes = {"scale": float(scale)}
            if b.family == "laplace":
                share_r, share_t = np.clip(get(r, "zone.share_0"), 1e-4, 0.9), np.clip(get(target, "zone.share_0"), 1e-4, 0.9)
                # a share of zeros below half a per cent does not determine the number of cells: keep it
                ratio = float(np.clip(np.log(share_t) / np.log(share_r), 0.6, 1.6)) if min(share_r, share_t) > 0.005 else 1.0
                changes["cells"] = float(np.clip(b.cells * ratio, 0.6, 30.0))
                changes["cells_tissue"] = float(max(b.cells_tissue, changes["cells"] + 0.5)) if b.cells_tissue >= b.cells + 0.5 else changes["cells"]
            else:
                grey_per_unit = 255.0 / white
                changes["offset"] = float(b.offset * white / d.white + (get(target, "zone.mean") - get(r, "zone.mean")) / grey_per_unit)
            background[store] = replace(b, **changes)
            display[store] = replace(d, white=float(white))
            print(
                f"round {round_index} {slab:11s} V {get(r, 'V'):6.1f}/{get(target, 'V'):6.1f} p99 {get(r, 'grey.p99'):6.1f}/{get(target, 'grey.p99'):6.1f} zone mean {get(r, 'zone.mean'):5.1f}/{get(target, 'zone.mean'):5.1f} "
                f"sd {get(r, 'zone.sd'):5.1f}/{get(target, 'zone.sd'):5.1f} zeros {get(r, 'zone.share_0'):.3f}/{get(target, 'zone.share_0'):.3f} p99 {get(r, 'zone.p99'):5.1f}/{get(target, 'zone.p99'):5.1f} -> white {white:.3f} scale {scale:.4f} {changes}"
            )
        if round_index < rounds - 1:
            preset = replace(preset, background=background, display=display)
    fitted = {"deep" if slab == "deep_raw" else slab for slab in targets}
    for slab in oi.SLABS:
        if slab not in fitted:  # no real picture of this slab for the device: it takes the background of the deep slab
            source = "deep" if "deep" in fitted else "superficial"
            preset = replace(preset, background={**preset.background, slab: preset.background[source]})
        preset = replace(preset, display={**preset.display, slab: preset.display["superficial"]})
    if "--save" in args:
        target_file = Path(__file__).resolve().parent / "presets_fitted.json"
        saved = json.loads(target_file.read_text()) if target_file.exists() else {}
        saved[args[args.index("--save") + 1]] = asdict(preset)
        target_file.write_text(json.dumps(saved, indent=1))
        print("saved", args[args.index("--save") + 1])


if __name__ == "__main__":
    main()
