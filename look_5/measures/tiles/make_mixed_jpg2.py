"""Whole pictures of real eyes and of several versions of simulated ones for one blind test: every reader gets all
real pictures and so many of every version, no simulated eye twice, as make_wholes_jpg.py prepares them, but
that all of them are cut at one level and brought to white from there: the greys of a picture many of whose places
are white already would else make its widest vessels grey between white rims, and no other picture has that.
What is at least 240 of 255 in a picture as it is given counts as white from the beginning.

    python make_mixed_jpg.py SPEC.json OUT_FOLDER

SPEC has "seed", "readers", "greys", "real" {name: picture}, "versions" {version: {eye: picture}} and
"of_each" (pictures of a version for a reader). The key goes to key/key.json, the version in "name" before the eye.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from greys2 import at_the_tissue  # noqa: E402
from make_wholes_jpg import COVER, TIMES, grey  # noqa: E402

def white(p: np.ndarray, least: int = 240) -> np.ndarray:
    return np.where(p >= least, 255, p).astype(np.uint8)


def main() -> None:
    spec, out = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2])
    (out / "key").mkdir(parents=True); rng = np.random.default_rng(int(spec["seed"])); reference = grey(spec["greys"]); names = sorted(spec["versions"]); eyes = sorted(spec["versions"][names[0]]); each = int(spec["of_each"])
    pictures = {("real", n): at_the_tissue(white(grey(p)), reference) for n, p in spec["real"].items()}
    pictures.update({("simulated", f"{v}_{e}"): at_the_tissue(white(grey(spec["versions"][v][e])), reference) for v in names for e in eyes})
    tops = {k: int(p.max()) for k, p in pictures.items()}; cut = min(tops.values())
    pictures = {k: np.clip(np.rint(np.minimum(p, cut) * (255.0 / cut)), 0, 255).astype(np.uint8) for k, p in pictures.items()}
    print("greatest level of a picture", min(tops.values()), "to", max(tops.values()), "- cut at", cut, "; white then", {n: round(float((p == 255).mean()), 3) for (_, n), p in list(pictures.items())[:4]})
    key, given = [], {(v, e): 0 for v in names for e in eyes}; used = {e: 0 for e in eyes}
    for reader in range(1, int(spec["readers"]) + 1):
        some = sorted(eyes, key=lambda e: (used[e], rng.random()))[: each * len(names)]
        for e in some: used[e] += 1
        left, shown = list(some), [("real", n) for n in sorted(spec["real"])]
        for v in rng.permutation(names).tolist():
            for e in sorted(left, key=lambda e: (given[(v, e)], rng.random()))[:each]: left.remove(e); given[(v, e)] += 1; shown.append(("simulated", f"{v}_{e}"))
        folder = out / f"reader_{reader}"; folder.mkdir()
        for number, k in enumerate(rng.permutation(len(shown)).tolist(), start=1):
            p = pictures[shown[k]].copy(); p[:COVER, :COVER] = 0; turn, mirror = int(rng.integers(4)), bool(rng.integers(2)); p = np.rot90(p, turn); p = np.fliplr(p) if mirror else p
            Image.fromarray(np.ascontiguousarray(p)).resize((300 * TIMES,) * 2, Image.BICUBIC).save(folder / f"picture_{number}.jpg", quality=88); key.append({"reader": reader, "picture": number, "is": shown[k][0], "name": shown[k][1], "turn": turn, "mirror": mirror})
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8"); print(len(key), "pictures for", spec["readers"], "readers;", {v: sum(n for (w, _), n in given.items() if w == v) for v in names})

if __name__ == "__main__":
    main()
