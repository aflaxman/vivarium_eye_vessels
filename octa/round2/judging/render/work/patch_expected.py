"""Applied once the calibration batch is done: the expected speckled signal by integration (work/patch_expected.py)."""
from pathlib import Path
p = Path(__file__).resolve().parents[1] / "octa_render.py"
s = p.read_text()
start = s.index("def _expected(scene: Scene, form: str) -> dict:")
end = s.index("def render(\n    scene: Scene,")
new = '''def _expected(scene: Scene, form: str) -> dict:
    """Expected speckled signal of every slab (signal units, before smoothing): the mean over the speckle
    of the largest cell of the slab, every cell its noise-free signal times a log-normal look of mean 1,
    independent between cells. From the three strongest cells of each A-scan by integration,
    E[max] = integral of 1 - prod_k P(look_k <= x / s_k) dx; where more than three cells are as strong as the
    strongest (a wide vessel) the expected largest of that many equal looks, if it is larger. No random
    number: the same for every seed."""
    key = ("expected", form)
    if key not in scene.cache:
        ranges = _cell_ranges(scene.device)
        sd = float(np.sqrt(np.log(1.0 + SPECKLE_CV * SPECKLE_CV)))
        grid = np.linspace(0.0, 5.0, 49)  # x in units of the strongest cell
        out = {}
        for name, pick in ranges["pick"].items():
            total = 0.0
            for s in scene.signals[form]:
                part = s[pick].astype(np.float64)
                n = min(3, part.shape[0])
                top = np.partition(part, part.shape[0] - n, axis=0)[-n:]
                strongest = top.max(axis=0)
                ratio = np.maximum(top / np.maximum(strongest, 1e-9), 1e-6)
                integral = np.zeros_like(strongest)
                before = np.ones_like(strongest)
                for x in grid[1:]:
                    below = np.ones_like(strongest)
                    for j in range(n):
                        below *= ndtr((np.log(x / ratio[j]) + 0.5 * sd * sd) / sd)
                    integral += 0.5 * (before + 1.0 - below) * (grid[1] - grid[0])
                    before = 1.0 - below
                equal = np.clip((part >= 0.95 * np.maximum(strongest, 1e-9)[None]).sum(axis=0), 0, PLATEAU_CELLS)
                total = total + strongest * np.maximum(integral, _LOOK_GAIN[equal]) / len(scene.signals[form])
            out[name] = total
        scene.cache[key] = out
    return scene.cache[key]


'''
p.write_text(s[:start] + new + s[end:])
print("patched _expected")
