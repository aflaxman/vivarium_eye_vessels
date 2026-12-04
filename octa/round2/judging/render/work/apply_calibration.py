"""Write the numbers that calibrate.py found into DEVICES of octa_render.py (the numbers live in the code, in
one place; the result files are their evidence).

    python -I work/apply_calibration.py [DEVICE ...]

For each device with out/calibration_DEVICE.json: the two noise zones, the residue of tails, the amount of the
local background, the display white and the loss number, rounded to four significant digits."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
MODULE = HERE / "octa_render.py"


def g(x: float) -> str:
    text = f"{float(x):.4g}"
    return text if ("." in text or "e" in text) else text + ".0"


def noise(found: dict, zone: str) -> str:
    args = [repr(found[f"{zone}.family"]), g(found[f"{zone}.scale"]), g(found[f"{zone}.offset"]), g(found[f"{zone}.cells_min"]), g(found[f"{zone}.cells_per_um"]), g(found[f"{zone}.corr_px"])]
    if abs(found[f"{zone}.corr_slow_px"] - found[f"{zone}.corr_px"]) > 1e-9:
        args.append(g(found[f"{zone}.corr_slow_px"]))
    return "Noise(" + ", ".join(args).replace("'", '"') + ")"


def main() -> None:
    text = MODULE.read_text()
    for name in sys.argv[1:] or ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        path = HERE / "out" / f"calibration_{name}.json"
        if not path.exists():
            print(name, "no calibration file")
            continue
        data = json.loads(path.read_text())
        if "floor" not in data:
            print(name, "no floor step in the calibration file")
            continue
        found = data["floor"]["found"]
        number = float(data.get("loss", {}).get("loss_number", found.get("loss_number", 0.0)))
        start = text.index(f'    "{name}": Device(')
        end = text.index("    ),  # fmt: skip", start)
        block = text[start:end]
        block, n1 = re.subn(r"noise_inner=Noise\([^\n]*\),\n", f"noise_inner={noise(found, 'inner')},\n", block)
        block, n2 = re.subn(r"noise_outer=Noise\([^\n]*\),\n", f"noise_outer={noise(found, 'outer')},\n", block)
        block, n3 = re.subn(r"removal_residue=[0-9.e+-]+,(?: loss_number=[0-9.e+-]+,)?", f"removal_residue={g(found['removal_residue'])}, loss_number={g(number)},", block)
        assert (n1, n2, n3) == (1, 1, 1), (name, n1, n2, n3)
        if found.get("white") is not None:
            block, n4 = re.subn(r"white=[0-9.e+-]+,", f"white={g(found['white'])},", block)
            assert n4 == 1, (name, "white", n4)
        if "local_background=" in block:
            block, n5 = re.subn(r"local_background=\(([0-9.e+-]+), ([0-9.e+-]+)\)", lambda m: f"local_background=({g(found['local_amount'])}, {m.group(2)})", block)
            assert n5 == 1, (name, "local background", n5)
        text = text[:start] + block + text[end:]
        print(name, "written: loss number", g(number), "white", found.get("white"), "residue", g(found["removal_residue"]))
    MODULE.write_text(text)


if __name__ == "__main__":
    main()
