"""Whole saved scans, real and simulated, for one blind test: every reader gets real scans of eyes that no other reader gets, and so many of
every version, no simulated eye twice; the files as they are (300 x 300 pixels, no change of their greys), turned and mirrored at random,
enlarged three times, a black square over one corner.

    python make_saved.py SPEC.json OUT_FOLDER

SPEC has "seed", "readers", "real" {name: picture}, "of_real", "versions" {version: {eye: picture}} and "of_each" (pictures of a version for
a reader). The key goes to OUT_FOLDER/key/key.json, the version in "name" before the eye, as make_mixed_raw.py writes it."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

COVER, TIMES = 30, 3


def main() -> None:
    spec, out = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2])
    (out / "key").mkdir(parents=True); rng = np.random.default_rng(int(spec["seed"])); names = sorted(spec["versions"]); eyes = sorted(spec["versions"][names[0]]); each, of_real, readers = int(spec["of_each"]), int(spec["of_real"]), int(spec["readers"])
    grey = lambda p: np.asarray(Image.open(p).convert("L"), np.uint8)
    pictures = {("real", n): grey(p) for n, p in spec["real"].items()}; pictures.update({("simulated", f"{v}_{e}"): grey(spec["versions"][v][e]) for v in names for e in eyes})
    assert {p.shape for p in pictures.values()} == {(300, 300)}, {p.shape for p in pictures.values()}
    real = rng.permutation(sorted(spec["real"])).tolist(); assert len(real) >= readers * of_real
    key, given, used = [], {(v, e): 0 for v in names for e in eyes}, {e: 0 for e in eyes}
    for reader in range(1, readers + 1):
        some = sorted(eyes, key=lambda e: (used[e], rng.random()))[: each * len(names)]
        for e in some: used[e] += 1
        left, shown = list(some), [("real", n) for n in real[(reader - 1) * of_real:reader * of_real]]
        for v in rng.permutation(names).tolist():
            for e in sorted(left, key=lambda e: (given[(v, e)], rng.random()))[:each]: left.remove(e); given[(v, e)] += 1; shown.append(("simulated", f"{v}_{e}"))
        folder = out / f"reader_{reader}"; folder.mkdir()
        for number, k in enumerate(rng.permutation(len(shown)).tolist(), start=1):
            p = pictures[shown[k]].copy(); p[:COVER, :COVER] = 0; turn, mirror = int(rng.integers(4)), bool(rng.integers(2)); p = np.rot90(p, turn); p = np.fliplr(p) if mirror else p
            Image.fromarray(np.ascontiguousarray(p)).resize((300 * TIMES,) * 2, Image.BICUBIC).save(folder / f"picture_{number}.png"); key.append({"reader": reader, "picture": number, "is": shown[k][0], "name": shown[k][1], "turn": turn, "mirror": mirror})
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8"); print(len(key), "pictures for", readers, "readers;", {v: sum(n for (w, _), n in given.items() if w == v) for v in names}, "eyes a version", {v: sum(n > 0 for (w, _), n in given.items() if w == v) for v in names})


if __name__ == "__main__":
    main()
