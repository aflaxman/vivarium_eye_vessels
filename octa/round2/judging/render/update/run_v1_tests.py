"""The tests of version 1 (render/test_render.py, unchanged) against the module of version 2.

    python -I -B run_v1_tests.py [quick]     -> out/test_render_v1_on_v2.json; exit code = number of failures

The module beside this file is loaded under the name `octa_render` before the test script is run, so that its
`import octa_render` finds version 2. The test script is not changed; its result file is written here and
not over render/out/test_render.json.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
sys.path.insert(0, str(HERE))
import octa_render  # noqa: E402,F401  (version 2, first on the path)

sys.path.append(str(RENDER))
spec = importlib.util.spec_from_file_location("test_render_v1", RENDER / "test_render.py")
tests = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tests)
assert tests.R is octa_render and Path(octa_render.__file__).resolve().parent == HERE
before = (RENDER / "out" / "test_render.json").read_bytes() if (RENDER / "out" / "test_render.json").exists() else None
failures = tests.main()
(HERE / "out" / "test_render_v1_on_v2.json").write_text(json.dumps([{"test": a, "result": b, "detail": c} for a, b, c in tests.RESULTS], indent=1) + "\n")
if before is not None:  # the result file of version 1 stays as it was
    (RENDER / "out" / "test_render.json").write_bytes(before)
sys.exit(failures)
