"""Small facts of the package side of the truth volume, printed from the code.

Patterns of the six presets (counts and sizes only), the slab rules and the inset of the
lumen of the presets that carry no notice, the counts of the data dictionary of the
instrument's data set, the role tables of three branches, the numpy names of the scratch
raster that the instrument's raster may not use, the installed distributions, and the
sizes and the keys of one prototype network. Nothing real is read and no array is made.

    python -B facts.py SCRATCHPAD DEVELOPMENT_CHECKOUT
"""

from __future__ import annotations

import ast
import importlib.metadata
import inspect
import json
import re
import sys
from pathlib import Path

from vivarium_eye_vessels.octa import dataset, labels, presets, scene
from vivarium_eye_vessels.retina import interchange

# What tests/test_octa_raster.py lets the raster of the instrument use of numpy.
RASTER_MAY_USE = {
    *("abs", "ceil", "clip", "floor", "maximum", "minimum", "round", "sqrt"),
    *("argsort", "argwhere", "flatnonzero", "lexsort", "searchsorted", "where"),
    *("arange", "asarray", "broadcast_to", "empty", "full", "ones", "r_", "zeros"),
    *("cumsum", "repeat"),
    *("bool_", "float64", "int16", "intp", "ndarray", "uint8"),
}
DISTRIBUTIONS = (
    *("nibabel", "h5py", "zarr", "SimpleITK", "netCDF4", "numcodecs", "vtk", "pynrrd"),
    *("tifffile", "imageio", "numpy", "scipy", "pandas", "pyarrow", "pillow"),
    *("scikit-image", "vivarium", "pytest", "black", "isort"),
)


def roles_of(source: Path) -> list[str]:
    """The names of the roles in the table of an ``interchange.py``."""
    table = re.search(r"_ROLE_TABLE[^=]*= \((.*?)\n\)\n", source.read_text(), re.S)
    return re.findall(r'^\s+\("([^"]+)"', table.group(1), re.M) if table else []


def numpy_names(source: Path) -> set[str]:
    """The names that a source takes of numpy as ``np.<name>``."""
    tree = ast.parse(source.read_text())
    return {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "np"
    }


def main(scratchpad: Path, development: Path) -> None:
    """Print the facts."""
    print("== the six presets: pattern (counts and sizes)")
    for name, device in presets.PRESETS.items():
        under = presets.terms(name) is not None
        print(
            f"{name}: notice={under} field_mm={device.field_mm} a_scans={device.a_scans} "
            f"b_scans={device.b_scans} export_pixels={device.export_pixels} "
            f"volumes={device.volumes} slabs={list(device.slabs)} "
            f"pitch_um={1000 * device.field_mm / device.a_scans:.4g}"
        )
    print(
        "== the presets without a notice: inset of the lumen, slab rules, rule of the looks"
    )
    for name, device in presets.PRESETS.items():
        if presets.terms(name) is None:
            rules = {
                slab: (rule.top, rule.bottom, rule.removal)
                for slab, rule in device.slabs.items()
            }
            print(
                f"{name}: scatter_inset_um={device.scatter_inset_um} {device.looks_rule} "
                f"border_um={scene.border_um(device):.0f}"
            )
            print(f"   {rules}")
    print("== the data dictionary of the instrument's data set")
    print("label entries:", len(labels.LABELS))
    for table, (_, columns) in dataset.TABLES.items():
        print(f"{table}: {len(columns)} columns")
    print("kinds of picture file:", len(dataset.PICTURES))
    print("known misses:", len(dataset.KNOWN_MISSES))
    print("other files with everything:", sorted(dataset.other_files(True, True, True)))
    print(
        "format version:", dataset.FORMAT_VERSION, "of a network:", interchange.FORMAT_VERSION
    )
    print(
        "options of write_dataset:", list(inspect.signature(dataset.write_dataset).parameters)
    )
    print("== the roles of three branches")
    for label, root in (
        ("port", scratchpad / "wt" / "port_base"),
        ("instrument", scratchpad / "wt" / "octa_base"),
        ("development", development),
    ):
        names = roles_of(root / "src" / "vivarium_eye_vessels" / "retina" / "interchange.py")
        print(f"{label}: {len(names)} roles: {names}")
    print("== numpy names of the scratch raster that the instrument's raster may not use")
    tubes = scratchpad / "three_d" / "exp1" / "truth" / "tubes.py"
    print(sorted(numpy_names(tubes) - RASTER_MAY_USE))
    print("== distributions in this environment")
    for name in DISTRIBUTIONS:
        try:
            print(f"{name} {importlib.metadata.version(name)}")
        except importlib.metadata.PackageNotFoundError:
            print(f"{name} NOT INSTALLED")
    print("== one prototype network: files and keys of its description")
    networks = scratchpad / "octa" / "round3" / "combined" / "networks"
    total = 0
    for ending in ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json"):
        path = networks / f"eye6001_3mm_fovea{ending}"
        total += path.stat().st_size
        print(f"{path.name}: {path.stat().st_size} bytes")
    print("together:", total, "bytes")
    described = json.loads((networks / "eye6001_3mm_fovea.json").read_text())
    print("keys:", sorted(described))
    print("field:", described["field"], "format_version:", described.get("format_version"))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
