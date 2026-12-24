"""Whole pictures of several kinds for readers who rate their finest vessels from web to tree: python make_web_test.py SPEC.json OUT
SPEC: "seed", "readers", "greys", "a_reader" {kind: how many}, "kinds" {kind: {name: picture}}.  Every picture 300 x 300, brought to one distribution of greys, a black square in one corner, turned and mirrored at random, enlarged three times.  The key goes to key/key.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from greys2 import at_the_tissue
from make_wholes import COVER, TIMES, grey


def main():
    spec = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); (out / "key").mkdir(parents=True); rng = np.random.default_rng(int(spec["seed"])); reference = grey(spec["greys"]); key = []
    pictures = {(k, n): at_the_tissue(grey(p), reference) for k, some in spec["kinds"].items() for n, p in some.items()}; given = {q: 0 for q in pictures}
    for reader in range(1, int(spec["readers"]) + 1):
        shown = []
        for k, many in spec["a_reader"].items():
            of = sorted((q for q in pictures if q[0] == k), key=lambda q: (given[q], rng.random()))[: int(many)]; shown += of
            for q in of:
                given[q] += 1
        folder = out / f"reader_{reader}"; folder.mkdir()
        for number, i in enumerate(rng.permutation(len(shown)).tolist(), start=1):
            p = pictures[shown[i]].copy(); p[:COVER, :COVER] = 0; turn, mirror = int(rng.integers(4)), bool(rng.integers(2)); p = np.rot90(p, turn); p = np.fliplr(p) if mirror else p
            Image.fromarray(np.ascontiguousarray(p)).resize((300 * TIMES, 300 * TIMES), Image.BICUBIC).save(folder / f"picture_{number}.png"); key.append({"reader": reader, "picture": number, "kind": shown[i][0], "name": shown[i][1], "turn": turn, "mirror": mirror})
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1)); print(len(key), "pictures;", {f"{k}/{n}": v for (k, n), v in given.items()})


if __name__ == "__main__":
    main()
