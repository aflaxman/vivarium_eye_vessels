"""List the nodes of an HDF5 / MATLAB v7.3 file with PyTables (already in the project environment).

usage: h5_tree.py FILE.mat
"""
import sys
import warnings

import tables

warnings.simplefilter("ignore")


def main() -> None:
    with tables.open_file(sys.argv[1], mode="r") as handle:
        for node in handle.walk_nodes("/"):
            if isinstance(node, tables.Group):
                print("  group", node._v_pathname)
                continue
            shape = getattr(node, "shape", None)
            dtype = getattr(node, "dtype", None)
            attrs = {}
            for name in node._v_attrs._f_list("all"):
                try:
                    value = node._v_attrs[name]
                    attrs[name] = value.decode() if isinstance(value, bytes) else str(value)[:40]
                except Exception as error:  # noqa: BLE001
                    attrs[name] = f"<{type(error).__name__}>"
            print(f"  {type(node).__name__} {node._v_pathname}: shape={shape} dtype={dtype} attrs={attrs}")


if __name__ == "__main__":
    main()
