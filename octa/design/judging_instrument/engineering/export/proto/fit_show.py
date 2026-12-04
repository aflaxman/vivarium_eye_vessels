"""Render the stand-in with a preset (with overrides) and print the matched measurements beside the real ones.

    python -I fit_show.py PRESET [key=value ...] [--slabs superficial,deep,all] [--save NAME] [--fast]

Keys: any field of the preset (smooth_px=0.5), bg.<slab>.<field>, display.<slab>.<field>, motion.<field>.
--save writes the resulting preset into presets_fitted.json under NAME (the presets the prototype uses).
"""
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fitlib
import instrument as oi

REAL = {
    "angiovue_3mm": {"superficial": "angiovue/3.0/superficial/rose1", "deep": "angiovue/3.0/deep_pr/rose1", "all": "angiovue/3.0/all/rose1", "deep_raw": "angiovue/6.0/deep/edmond"},
    "triton_3mm": {"superficial": "triton/3.0/superficial/octagon", "deep": "triton/3.0/deep/octagon"},
    "plex_3mm": {"superficial": "plex/3.0/superficial/aroma", "deep": "plex/3.0/deep_pr/aroma", "all": "plex/3.0/retina/aroma"},
    "angiovue_6mm": {"superficial": "angiovue/6.0/superficial/edmond", "deep_raw": "angiovue/6.0/deep/edmond"},
    "triton_6mm": {"superficial": "triton/6.0/superficial/octagon", "deep": "triton/6.0/deep/octagon"},
    "plex_6mm": {"superficial": "plex/6.0/superficial/aroma", "deep": "plex/6.0/deep_pr/aroma", "all": "plex/6.0/retina/aroma"},
}
PAIRS = {
    "angiovue_3mm": {"deep": "angiovue/3.0/deep_pr/rose1", "all": "angiovue/3.0/all/rose1", "deep_raw": "angiovue/6.0/deep/edmond"},
    "triton_3mm": {"deep": "triton/3.0/deep/octagon"},
    "plex_3mm": {"deep": "plex/3.0/deep_pr/aroma", "all": "plex/3.0/retina/aroma"},
    "angiovue_6mm": {"deep_raw": "angiovue/6.0/deep/edmond"},
    "triton_6mm": {"deep": "triton/6.0/deep/octagon"},
    "plex_6mm": {"deep": "plex/6.0/deep_pr/aroma", "all": "plex/6.0/retina/aroma"},
}


def convert(text: str):
    for cast in (int, float):
        try:
            return cast(text)
        except ValueError:
            pass
    return {"None": None, "True": True, "False": False}.get(text, text)


def apply(preset: oi.Preset, overrides: list[str]) -> oi.Preset:
    for item in overrides:
        key, value = item.split("=", 1)
        value = convert(value)
        parts = key.split(".")
        if parts[0] == "bg":
            slabs = oi.SLABS if parts[1] == "*" else (parts[1],)
            background = dict(preset.background)
            for slab in slabs:
                background[slab] = replace(background[slab], **{parts[2]: value})
            preset = replace(preset, background=background)
        elif parts[0] == "display":
            slabs = oi.SLABS if parts[1] == "*" else (parts[1],)
            display = dict(preset.display)
            for slab in slabs:
                display[slab] = replace(display[slab], **{parts[2]: value})
            preset = replace(preset, display=display)
        elif parts[0] == "motion":
            preset = replace(preset, motion=replace(preset.motion, **{parts[1]: value}))
        else:
            preset = replace(preset, **{key: value})
    return preset


def main() -> None:
    args = sys.argv[1:]
    name = args[0]
    slabs = ("superficial", "deep", "deep_raw", "all")
    if "--slabs" in args:
        slabs = tuple(args[args.index("--slabs") + 1].split(","))
    overrides = [a for a in args[1:] if "=" in a]
    preset = apply(oi.PRESETS[name], overrides)
    fast = "--fast" in args
    eyes = ("eye2001_6mm",) if preset.field_mm > 4 else ("eye2001_3mm", "eye2003_3mm")
    data = fitlib.records(preset, eyes=eyes, seeds=(1,) if fast else (1, 2, 3), slabs=slabs, widths=not fast)
    real = fitlib.real_summary()
    labels = [l for l in fitlib.BASIC if not (fast and l.startswith("width"))]
    base = "_".join(name.split("_")[:2])  # a variant of a preset (plex_3mm_x) is compared with the pictures of the preset
    slab_map = {slab: key for slab, key in REAL[base].items() if slab in slabs}
    fitlib.compare(data, real, slab_map, labels, {slab: key for slab, key in PAIRS[base].items() if slab in slabs})
    if "--save" in args:
        target = Path(__file__).resolve().parent / "presets_fitted.json"
        saved = json.loads(target.read_text()) if target.exists() else {}
        saved[args[args.index("--save") + 1]] = asdict(preset)
        target.write_text(json.dumps(saved, indent=1))
        print("saved", args[args.index("--save") + 1])


if __name__ == "__main__":
    main()
