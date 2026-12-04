"""E35: the SECOND DRAW OF THE RANDOM CURVES (C2), and the check that it shares no picture with the first (C1). No PyTorch.

    ( ulimit -v 6000000; nice -n 15 PY -I -B code/lg_make_c2.py )

Design, section 4.4: `make_null_set.make(<E35>/sets/null_curves_b, 300, seed=20261204)`, the harness's own function,
unchanged (picture i comes from a generator seeded with [seed, i]; the first set, eval/simsets/null_curves, has the seed
20261203). Simulated material only: no real picture is opened, nothing is written outside larger/build/sets/.

A set that is there already (300 pictures, meta.json with the seed 20261204) is not made again; the checks are.
Written: sets/null_curves_b/ and sets/c2_check.json (the hashes of the checks, the fingerprints of the four sets for the
label policy `large`, which the plan block of the addendum repeats).
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402  (puts the harness on the import path; loads no PyTorch)

import make_null_set  # noqa: E402  the harness's
import simset  # noqa: E402

SEED_C2 = 20261204
N = 300
OUT = fd_paths.SETS / "null_curves_b"
CHECK = fd_paths.SETS / "c2_check.json"


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def hashes(folder: Path, sub: str) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((folder / sub).glob("*.png"))}


def main() -> int:
    assert "torch" not in sys.modules
    t0 = time.time()
    made = False
    meta_path = OUT / "meta.json"
    if not (meta_path.exists() and json.loads(meta_path.read_text()).get("seed") == SEED_C2 and len(list((OUT / "images").glob("*.png"))) == N):
        print(f"{utc()} making {OUT} (make_null_set.make, n = {N}, seed = {SEED_C2})", flush=True)
        make_null_set.make(OUT, N, seed=SEED_C2)
        made = True
    meta = json.loads(meta_path.read_text())
    c1 = fd_paths.SET_FOLDERS["C1"]
    meta1 = json.loads((c1 / "meta.json").read_text())
    doc: dict = {"made_now": made, "made_s": round(time.time() - t0, 1), "checked_utc": utc(), "folder": str(OUT), "seed": meta["seed"], "n_images": meta["n_images"],
                 "label_fractions": meta["label_fractions"], "versions": meta["versions"], "c1": {"folder": str(c1), "seed": meta1["seed"], "n_images": meta1["n_images"],
                                                                                              "label_fractions": meta1["label_fractions"], "versions": meta1.get("versions")}}
    checks = {}
    checks["the set on disk is what make_null_set makes now (its own check of the first five pictures)"] = bool(make_null_set.check(OUT))
    checks["300 pictures, seed 20261204, role null, the same library versions as the first set"] = (
        meta["n_images"] == N == len(simset.identifiers(OUT)) and meta["seed"] == SEED_C2 and meta["role"] == "null" and meta["versions"] == meta1.get("versions"))
    checks["the first set has the seed 20261203 and 300 pictures"] = meta1["seed"] == 20261203 and meta1["n_images"] == 300 == len(simset.identifiers(c1))
    shared = {}
    for sub in ("images", "labels/large"):
        a, b = hashes(c1, sub), hashes(OUT, sub)
        common = set(a.values()) & set(b.values())
        shared[sub] = len(common)
        checks[f"no file of {sub} of the second set has the bytes of a file of the first (300 against 300, by SHA-256)"] = len(a) == len(b) == N and not common and len(set(b.values())) == N
    info_policy = "large"
    doc["fingerprints_large"] = {name: simset.fingerprint(folder, info_policy) for name, folder in fd_paths.SET_FOLDERS.items()}
    doc["pictures"] = {name: len(simset.identifiers(folder)) for name, folder in fd_paths.SET_FOLDERS.items()}
    checks["the four sets are four sets of pictures (four fingerprints)"] = len(set(doc["fingerprints_large"].values())) == 4
    checks["pictures: U 96, N 96, C1 300, C2 300"] = doc["pictures"] == {"U": 96, "N": 96, "C1": 300, "C2": 300}
    doc["checks"], doc["shared_files"] = checks, shared
    CHECK.write_text(json.dumps(doc, indent=1))
    for k, v in checks.items():
        print(f"  {'ok  ' if v else 'FAIL'} {k}", flush=True)
    print(f"{utc()} {'made and ' if made else ''}checked in {time.time() - t0:.0f} s: {CHECK}", flush=True)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
