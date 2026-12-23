"""spec_whole_6.json: four real prints of 3 mm, and nine eyes of the port, one version."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
old = json.loads((HERE / "spec_whole_2.json").read_text(encoding="utf-8"))
simulated = {f"w8_{e}": str(HERE / "port" / "w8" / f"e{e}_print.png") for e in (6001, 11, 12, 2003, 2004, 2005, 2006, 2007, 2008)}
for path in simulated.values():
    assert Path(path).is_file(), path
spec = {"seed": 20261267, "readers": 6, "simulated_a_reader": 6, "greys": old["greys"], "real": old["real"], "simulated": simulated}
(HERE / "spec_whole_6.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
