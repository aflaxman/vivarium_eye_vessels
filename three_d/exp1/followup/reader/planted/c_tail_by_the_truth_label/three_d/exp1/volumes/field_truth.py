"""The truth of a field on the grid of experiment 3D-1 (protocol, section 3 and 12.4).

    truth = arrays(scene, shown)       # the arrays of the table in 12.4, by their names

The truth is drawn by the truth raster as it is (``truth/tubes.py``): five draws of a
field, each by itself (all pieces, arteries and veins together, arteries, veins,
capillaries). Nothing is drawn a second way here; this module only puts the draws
together by the rules of the protocol. It is kept apart from the volume maker, which
imports nothing of the truth (check C5): ``volumes.py`` never imports this module.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

_TRUTH = Path(__file__).resolve().parents[1] / "truth"
if str(_TRUTH) not in sys.path:
    sys.path.insert(0, str(_TRUTH))
import tubes  # noqa: E402

# A class voxel holds this share of lumen or more, or a centre line (protocol, 3.1).
HALF = 0.5
# A thick voxel has a holder of this calibre or more, um (3.4); a voxel of K of this (3.5).
THICK_UM, LARGE_UM = 10.0, 15.0


def of_class(drawn: dict[str, np.ndarray]) -> np.ndarray:
    """The class of a draw: half lumen by volume, or a centre line passes."""
    return (drawn["lumen"] >= HALF) | (drawn["line"] >= 0)


def under_another(thick: np.ndarray, klass: np.ndarray) -> np.ndarray:
    """Protocol, 3.4: a thick voxel lies above in the A-scan and is not of the voxel's
    own run (thick voxels of one class without a gap)."""
    above = np.zeros(thick.shape[1:], dtype=bool)
    base = np.zeros(thick.shape[1:], dtype=bool)
    under = np.zeros(thick.shape, dtype=bool)
    for sample in range(thick.shape[0]):
        if sample:
            same_run = (
                thick[sample] & thick[sample - 1] & (klass[sample] == klass[sample - 1])
            )
            base = np.where(same_run, base, above)
        under[sample] = base
        above |= thick[sample]
    return under


def arrays(scene: Any, shown: np.ndarray) -> dict[str, np.ndarray]:
    """The truth arrays of the field of a scene, as the table of 12.4 names them.

    ``shown`` is what a scan of the field could show (3.3), from the instrument's
    cells; it is carried into the arrays that the protocol makes with it."""
    pieces, plane = tubes.of_scene(scene)

    def drawn(chosen: np.ndarray | None) -> dict[str, np.ndarray]:
        return tubes.experiment_grid(tubes.draw(pieces, plane, chosen), scene)

    full = drawn(None)
    wide = drawn(pieces.kind != 3)
    of_kind = {
        1: drawn(pieces.kind == 1),
        2: drawn(pieces.kind == 2),
        3: drawn(pieces.kind == 3),
    }
    c_full, c_wide = of_class(full), of_class(wide)
    c_art, c_vein = of_class(of_kind[1]), of_class(of_kind[2])

    klass = np.zeros(c_full.shape, dtype=np.uint8)
    klass[c_full & ~c_wide] = 3
    more_artery = of_kind[1]["lumen"] >= of_kind[2]["lumen"]
    klass[c_wide] = np.where(more_artery, 1, 2)[c_wide]
    klass[c_wide & c_art & ~c_vein] = 1
    klass[c_wide & c_vein & ~c_art] = 2
    both = c_wide & ~(c_art ^ c_vein)

    calibre = np.zeros(c_full.shape, dtype=np.float32)
    bed = np.full(c_full.shape, -1, dtype=np.int8)
    of_tube = 2.0 * pieces.radius_um
    for kind, draw_of_kind in of_kind.items():
        row = np.where(draw_of_kind["line"] >= 0, draw_of_kind["line"], draw_of_kind["piece"])
        held = (klass == kind) & (row >= 0)
        tube = np.searchsorted(pieces.row, row[held])
        calibre[held] = of_tube[tube]
        bed[held] = pieces.bed[tube]

    shown = np.asarray(shown, dtype=bool)
    thick = (klass > 0) & (calibre >= THICK_UM)
    k = np.zeros(c_full.shape, dtype=np.uint8)
    of_k = (klass > 0) & (klass < 3) & ~both & (calibre >= LARGE_UM) & shown
    k[of_k] = klass[of_k]
    label_large = (shown & (klass > 0) & (klass < 3) & (calibre >= LARGE_UM)).any(axis=0)
    has_artery, has_vein = (k == 1).any(axis=0), (k == 2).any(axis=0)
    return {
        "lumen": full["lumen"].astype(np.float32),
        "klass": klass,
        "both": both,
        "calibre_um": calibre,
        "bed": bed,
        "layer": full["layer"].astype(np.uint8),
        "shown": shown,
        "under": under_another(thick, klass),
        "k": k,
        "label_lumen": (shown & (klass > 0)).any(axis=0),
        "label_large": label_large,
        "label_capillary": (shown & (klass == 3)).any(axis=0) & ~label_large,
        "k2": (has_artery + 2 * has_vein).astype(np.uint8),
    }
