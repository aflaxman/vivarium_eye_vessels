"""Planted cases for the checker's own tables (v_tables.py): copies of the builder's records with a known difference
put into the scores of the null set, to see that the code gives the word the addendum's rule asks for. No PyTorch.
The copies lie in verify/work/planted_*/runs and are deleted afterwards; nothing of the builder's is touched."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent
BUILD = VERIFY.parent / "build"


def plant(name: str, shift) -> Path:  # noqa: ANN001
    root = VERIFY / "work" / f"planted_{name}"
    if root.exists():
        shutil.rmtree(root)
    (root / "runs").mkdir(parents=True)
    for p in sorted((BUILD / "runs").glob("*.json")):
        r = json.loads(p.read_text())
        s = shift(r)
        if s:
            for rows in (r["per_image"], r["wider_grid"]["per_image"] if r.get("wider_grid") else []):
                for i, row in enumerate(rows):
                    row["dice"] += s(i) if callable(s) else s
            r["summary"]["dice"]["mean"] = sum(x["dice"] for x in r["per_image"]) / 10.0
        (root / "runs" / p.name).write_text(json.dumps(r))
    return root


def run(root: Path) -> dict:
    out = subprocess.run([sys.executable, "-I", "-B", str(HERE / "v_tables.py"), str(root / "runs")], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr[-2000:]
    return json.loads((VERIFY / "work" / f"v_tables_{root.name}.json").read_text())


def main() -> int:
    checks = []
    null = lambda r: r["k"] > 0 and r["init"].startswith("null")  # noqa: E731
    # 1. null 0.030 above U everywhere: 'differ' in every cell and after every k
    t = run(plant("up", lambda r: 0.030 if null(r) else 0))
    checks.append(("null planted 0.030 above: every cell reads 'differ' and every k 'the draws differ'", all(c["reading"]["word"] == "differ" for c in t["cells"].values()) and all("differ after" in w for w in t["after_k"].values())))
    checks.append(("... and D is the builder's D plus 0.030 in every cell", all(abs(c["reading"]["D"] - (json.loads((VERIFY / "work" / "v_tables.json").read_text())["cells"][k]["reading"]["D"] + 0.030)) < 1e-9 for k, c in t["cells"].items())))
    # 2. 0.008 above: over W, under the floor -> no difference
    t = run(plant("under_floor", lambda r: 0.008 if null(r) else 0))
    checks.append(("null planted 0.008 above (over W, under the floor): no cell reads 'differ'", all(c["reading"]["word"] != "differ" and c["reading"]["larger_than_W"] and not c["reading"]["not_under_the_floor"] for c in t["cells"].values())))
    # 3. 0.030 above at the fast rate only: it depends on the rate
    t = run(plant("one_rate", lambda r: 0.030 if null(r) and r["variant"] == "fast" else 0))
    checks.append(("null planted 0.030 above at 0.002 only: 'it depends on the rate' at every k", all(w == "it depends on the rate" for w in t["after_k"].values())))
    # 4. +0.030 on draws 0 and 1, -0.030 on draw 2: the draws of the labelled images do not agree
    t = run(plant("sign", lambda r: (0.030 if r["draw"] < 2 else -0.030) if null(r) else 0))
    checks.append(("a planted difference that changes sign with the draw of the labelled images: no cell reads 'differ'", all(c["reading"]["word"] != "differ" and not c["reading"]["one_sign"] for c in t["cells"].values())))
    # 5. one training of null 0.060 above its sisters: D = +0.020 over the floor, but W is larger -> no difference
    t = run(plant("one_training", lambda r: 0.060 if r["k"] > 0 and r["init"] == "null_s2" else 0))
    checks.append(("one training of null planted 0.060 above its sisters (D about +0.020, W about 0.060): no cell reads 'differ'", all(c["reading"]["word"] != "differ" and c["reading"]["not_under_the_floor"] and not c["reading"]["larger_than_W"] for c in t["cells"].values())))
    # 6. the whole difference on ONE validation image (0.150 on image 3 = 0.015 in the mean, beside the real D of -0.0016 to +0.0005): 'differ', marked THIN
    #    (my first try planted 0.110 = 0.011 in the mean and expected 'differ' everywhere: wrong expectation, the real D of the cell adds to it and
    #    leaves four cells under the floor; the code was right, the case was not)
    t = run(plant("one_image", lambda r: (lambda i: 0.150 if i == 3 else 0.0) if null(r) else 0))
    checks.append(("0.150 planted on one validation image of the null's runs (0.015 in the mean): 'differ' with the mark THIN in every cell", all(c["reading"]["word"] == "differ" and "THIN" in c["reading"]["marks"] for c in t["cells"].values())))
    # 7. nothing planted: the builder's words
    t = run(plant("nothing", lambda r: 0))
    checks.append(("nothing planted: every cell reads 'no difference that can be read'", all(c["reading"]["word"] == "no difference that can be read" for c in t["cells"].values())))
    for name in ("up", "under_floor", "one_rate", "sign", "one_training", "one_image", "nothing"):
        shutil.rmtree(VERIFY / "work" / f"planted_{name}")
        (VERIFY / "work" / f"v_tables_planted_{name}.json").unlink()
    (VERIFY / "work" / "v_tables_planted.json").write_text(json.dumps([{"test": a, "holds": bool(b)} for a, b in checks], indent=1))
    print(f"{sum(b for _, b in checks)} of {len(checks)} planted cases hold")
    for a, b in checks:
        print("  ", "holds" if b else "DOES NOT HOLD", "-", a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
