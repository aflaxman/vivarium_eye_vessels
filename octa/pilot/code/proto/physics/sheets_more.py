"""Sheets of the straight-channel pictures and of randomised scans.

    python sheets_more.py BUILD_DIR SHEET_DIR
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image

import interchange as ix
import measure_render
import octa_instrument as oi
from sheets_labels import sheet


def main() -> None:
    build, out = Path(sys.argv[1]), Path(sys.argv[2])
    tiles = []
    for name, title in (("angiovue_3mm", "AngioVue 3 mm"), ("triton_3mm", "Triton 3 mm"), ("plex_3mm", "PLEX Elite 3 mm")):
        tiles.append((f"{title}: lumens 6, 15 and 40 um, no noise\n(the picture of the plateau and widening tests)", np.asarray(Image.open(build / f"channels_{name}_clean.png"))))
        tiles.append((f"{title}: the same with noise\n ", np.asarray(Image.open(build / f"channels_{name}_noisy.png"))))
        tiles.append((f"{title}: a slab without vessels\n(background only, no lines)", np.asarray(Image.open(build / f"empty_{name}.png"))))
    size = max(t[1].shape[0] for t in tiles)
    tiles = [(c, np.pad(p, ((0, size - p.shape[0]), (0, size - p.shape[1])), constant_values=255)) for c, p in tiles]
    sheet("Straight channels of known lumen and an empty slab, three presets", "round vessels at 45 um depth, tilted 7 degrees against the scan grid; superficial slab of each preset; numbers in measured.json and bench_tests.png", tiles, out / "channel_pictures.png", scale=2)

    # The stand-in networks with the slab boundaries that the task fixes for them (91 and 136 um).
    for eye, names in (("eye2001_3mm", ("angiovue_3mm", "triton_3mm", "plex_3mm")), ("eye2003_3mm", ("angiovue_3mm", "plex_3mm")), ("eye2001_6mm", ("angiovue_6mm_hd", "plex_6mm"))):
        nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
        layers = measure_render.standin_layers(meta)
        tiles, side = [], 0
        for name in names:
            preset = oi.PRESETS[name]
            result = oi.render(nodes, segments, layers, oi.replace(preset, removal="residual"), seed=1, slabs=("superficial", "deep_complex", "intermediate", "deep", "all"), rules=oi.STANDIN_SLABS)
            got = result["slabs"]
            side = max(side, preset.export_px)
            tiles += [
                (f"{name}: superficial slab (ILM to 91 um)\n{result['seconds']:.1f} s for the five slabs of this row", got["superficial"]["picture"]),
                ("deep complex (91 um to OPL + 9 um),\nremoval of projections by its result", got["deep_complex"]["picture"]),
                ("deep complex without removal\n ", got["deep_complex"]["picture_no_removal"]),
                ("all beds together\n ", got["all"]["picture"]),
                ("intermediate bed (91 to 136 um), with removal\n ", got["intermediate"]["picture"]),
                ("deep bed (below 136 um), with removal\n ", got["deep"]["picture"]),
            ]
        tiles = [(c, np.pad(t, ((0, side - t.shape[0]), (0, side - t.shape[1])), constant_values=255)) for c, t in tiles]
        sheet(f"Prototype on the stand-in network {eye}: slabs with the boundaries fixed for the stand-in", "one row per preset; pictures at the pixels of the export; the meshes of the stand-in are crude (judge the instrument, not the pattern)", tiles, out / f"prototype_{eye}.png", scale=1 if side > 320 else 2, per_row=6)

    nodes, segments, meta = ix.load(measure_render.STANDIN / "eye2003_3mm")
    layers = measure_render.standin_layers(meta)
    tiles = []
    for index in range(9):
        rng = np.random.default_rng([2026, index])
        preset, strengths = oi.randomise(oi.PRESETS[("angiovue_3mm", "triton_3mm", "plex_3mm")[index % 3]], rng)
        result = oi.render(nodes, segments, layers, preset, seed=index, strengths=strengths, slabs=("superficial", "deep_complex"))
        picture = result["slabs"]["superficial" if index < 6 else "deep_complex"]["picture"]
        events = sum(len(e) for e in result["events"])
        caption = f"{preset.name}, {'superficial' if index < 6 else 'deep'}: S {strengths.signal_offset:+.0f}, noise x{strengths.noise:.1f}, {events} events\nbeam {preset.beam_fwhm_um:.1f} um, defocus {strengths.defocus_um:.0f} um, shadows {int(strengths.shadows > 0)}, removal {preset.removal}"
        tiles.append((caption, np.pad(picture, ((0, 320 - picture.shape[0]), (0, 320 - picture.shape[1])), constant_values=255)))
    sheet("Nine randomised scans of one eye (eye2003_3mm) for training data", "constants of the preset perturbed and artifacts drawn down to none (octa_instrument.randomise); one in ten scans is clean", tiles, out / "randomised_scans.png", scale=2)


if __name__ == "__main__":
    main()
