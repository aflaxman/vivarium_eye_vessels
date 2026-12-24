"""Deep pictures before and after for the page: eyes 104 and 119 (as printed and as exported)."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from deep_noise import *
nets.update({e: interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6") for e in (104, 119)}); out = Path("/dev/shm/look2/deep_page"); out.mkdir(exist_ok=True)
was = {"offset": 0.0776, "scale": 0.0413, "corr_fast_px": 0.7, "corr_slow_px": 0.5, "top": 0.0, "gain": 1.0, "residue": 0.26}; now = {"offset": 0.02, "scale": 0.038, "corr_fast_px": 0.80, "corr_slow_px": 0.64, "top": 16.0, "gain": 1.0, "residue": 0.26}
for e in (104, 119):
    nd, sg, meta, grid = nets[e]
    for n, x in (("before", was), ("after", now)):
        pic = acquire.acquire(scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), cam(x), (0.0, 0.0)), 5, Acquisition(), slabs=("deep",)).images["deep"]
        Image.fromarray(pic).save(out / f"{n}_{e}_export.png"); Image.fromarray(as_print(pic)).save(out / f"{n}_{e}.png")
def tone(a):
    a = np.asarray(a, float); t = np.percentile(a[45:], 99.5); return Image.fromarray(np.clip(a / t * 235, 0, 255).astype(np.uint8))
S = Image.new("L", (3 * 610, 2 * 610), 255)
for i, p in enumerate((C / "sacconi.png", out / "before_104.png", out / "after_104.png", C / "singer.png", out / "before_119.png", out / "after_119.png")):
    S.paste(tone(Image.open(p).convert("L")).resize((600, 600), Image.LANCZOS), ((i % 3) * 610, (i // 3) * 610))
S.save("/dev/shm/look2/deep_page/sheet.png")
