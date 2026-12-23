"""The settings of the port at which its numbers would lie nearest to the prints, and pictures of
them asked for elsewhere.

    python fit_port.py DESIGN.json FOLDER[,FOLDER] OUT.json [most]
"""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parent / "probe"))
import fit_design  # noqa: E402
from numbers2 import targets2  # noqa: E402
from design_port import settings_of  # noqa: E402
fit_design.targets = targets2
fit_design.WEIGHT["wide"] = 1.0
fit_design.main()
design = json.loads(Path(sys.argv[1]).read_text())
found = json.loads(Path(sys.argv[3]).read_text())
Path(sys.argv[3]).write_text(json.dumps(settings_of(design["base"], found), indent=1))
print("settings written", sys.argv[3])
