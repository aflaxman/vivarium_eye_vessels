"""The scans of experiment 3D-2 on disk.

data.py truth SET EYES            the truth of the eyes -> data/truth_EYE.npz
data.py scans SET FAMILY EYES N   N scans of every eye in a family -> data/SET_FAMILY.npy
                                  (eyes, scans, 24, 300, 300), bytes, and ..._shown.npy
                                  (which voxels hold a vessel that the scan shows, as bits)
SET is train, dev or test; EYES like 558021-558044 or 444007,444123 or "test", the eyes of
data/test_eyes.json (grow.py); networks are read from NETS."""

from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "pkg" / "src"))
DATA = Path(os.environ.get("T3D_DATA", HERE / "data"))
NETS = Path(os.environ.get("T3D_NETS", HERE / "eyes" / "nets"))
SHAPE = (24, 300, 300)
FAMILIES = {"random": 1, "held": 2, "fixed": 3}  # what they are: maker.py


def eyes_of(text: str) -> list[int]:
    if text == "test":
        return json.loads((DATA / "test_eyes.json").read_text())["eyes"]
    parts = [part.partition("-") for part in text.split(",")]
    return [e for low, _, high in parts for e in range(int(low), int(high or low) + 1)]


def truth_of(eye: int) -> dict[str, np.ndarray]:
    with np.load(DATA / f"truth_{eye}.npz") as f:
        return {n: f[n] for n in f.files}


def _one(job: tuple) -> str:
    import maker

    what, eye, place, family, scans, name = job
    e = maker.Eye(NETS / f"pk_{eye}.pkl", eye)
    if what == "truth":
        if e.outside:
            raise ValueError(f"eye {eye}: {e.outside} voxels of vessels lie outside the volume")
        np.savez_compressed(
            DATA / f"truth_{eye}.npz", vessel=e.vessel, under=e.under, under_wide=e.under_wide,
            calibre_um=np.rint(np.minimum(e.calibre_um, 255)).astype(np.uint8), kind=e.kind,
        )  # fmt: skip
        return f"{eye} truth: {int(e.vessel.sum())} voxels, {int((e.vessel & e.under).sum())} under another"
    volumes = np.lib.format.open_memmap(DATA / f"{name}.npy", mode="r+")
    shown = np.lib.format.open_memmap(DATA / f"{name}_shown.npy", mode="r+")
    for q in range(scans):
        s = maker.scan(e, q, family)
        volumes[place, q], shown[place, q] = s["volume"], np.packbits(s["shown"])
    volumes.flush(), shown.flush()
    return f"{eye} {family}: {scans} scans"


def make(what: str, name: str, eyes: list[int], family: str = "", scans: int = 0) -> None:
    DATA.mkdir(exist_ok=True)
    if what == "scans":
        bits = int(np.prod(SHAPE)) // 8
        np.lib.format.open_memmap(DATA / f"{name}.npy", "w+", np.uint8, (len(eyes), scans, *SHAPE)).flush()
        np.lib.format.open_memmap(
            DATA / f"{name}_shown.npy", "w+", np.uint8, (len(eyes), scans, bits)
        ).flush()
        (DATA / f"{name}.json").write_text(json.dumps({"eyes": eyes, "scans": scans, "family": family}))
    with Pool(int(os.environ.get("JOBS", 3)), maxtasksperchild=2) as pool:
        for line in pool.imap_unordered(
            _one, [(what, e, i, family, scans, name) for i, e in enumerate(eyes)]
        ):
            print(line, flush=True)


class Scans:
    """The scans of a set in a family, read where they lie on disk."""

    def __init__(self, name: str) -> None:
        about = json.loads((DATA / f"{name}.json").read_text())
        self.eyes, self.scans, self.family = about["eyes"], about["scans"], about["family"]
        self.volumes = np.load(DATA / f"{name}.npy", mmap_mode="r")
        self._shown = np.load(DATA / f"{name}_shown.npy", mmap_mode="r")

    def shown(self, i: int, q: int) -> np.ndarray:
        return np.unpackbits(self._shown[i, q]).reshape(SHAPE).astype(bool)


if __name__ == "__main__":
    if sys.argv[1] == "truth":
        make("truth", "", eyes_of(sys.argv[3]))
    else:
        _, _, which, family, eyes, scans = sys.argv
        make("scans", f"{which}_{family}", eyes_of(eyes), family, int(scans))
