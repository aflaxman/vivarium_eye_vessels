"""One whole picture a reader. python make_single.py SPEC.json OUT_FOLDER
SPEC has "seed", "greys", "show" [[kind, name, picture], ...]: one reader for every entry, in a random order.
The pictures are made as those of make_wholes.py. The key goes to key/key.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_wholes import COVER, TIMES, at_the_tissue, grey  # noqa: E402
spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")); out = Path(sys.argv[2]); (out / "key").mkdir(parents=True)
rng = np.random.default_rng(int(spec["seed"])); reference = grey(spec["greys"]); key = []
for reader, k in enumerate(rng.permutation(len(spec["show"])).tolist(), start=1):
    kind, name, path = spec["show"][k]
    picture = at_the_tissue(grey(path), reference).copy(); picture[:COVER, :COVER] = 0
    turn, mirror = int(rng.integers(4)), bool(rng.integers(2))
    picture = np.rot90(picture, turn); picture = np.fliplr(picture) if mirror else picture
    folder = out / f"reader_{reader}"; folder.mkdir()
    Image.fromarray(np.ascontiguousarray(picture)).resize((300 * TIMES, 300 * TIMES), Image.BICUBIC).save(folder / "picture_1.png")
    key.append({"reader": reader, "picture": 1, "is": kind, "name": name, "turn": turn, "mirror": mirror})
(out / "key" / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8"); print(len(key), "readers, one picture each")
