"""Random settings of the last steps of the camera on kept arrays, with all counts: python fs_runs.py DESIGN.json OUT FIRST LAST WORKER WORKERS   (design: "kept" {eye: folder}, "base" settings, "vary")"""
import sys; sys.path[:0] = ["/dev/shm/look2"]
import es
from es import *  # noqa: F401,F403
from fast import Image, all_numbers
from fit14_parts import plain
D = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); out.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[3:7]); eyes, vary, names = list(D["kept"]), D["vary"], list(D["vary"]); cam = camera_of({**BASE, **places(D["base"])}); K = {}
for k in range(first, last + 1):
    e = eyes[k % len(eyes)]
    if k % workers != worker or (out / f"b{k}_n0_c0_{e}.json").exists(): continue
    if e not in K: K.update(load(D["kept"][e], [e]))
    z = np.zeros(len(names)) if k < len(eyes) else np.clip(np.random.default_rng([61, k]).normal(size=len(names)), -1.8, 1.8); x = {**D["base"], **{n: plain(vary[n], v) for n, v in zip(names, z)}}; q = K[e]; pic = deep_picture(q, x, cam, q["unit"], q["pitch"]); up, p = out / f"up_{e}.png", out / f"r{k}_{e}_deep.png"
    if not up.exists(): Image.fromarray(q["up"].astype(np.uint8)).save(up)
    Image.fromarray(pic).save(p); g = groups(q["up"], pic.astype(float)); (out / f"b{k}_n0_c0_{e}.json").write_text(json.dumps({"eye": e, "x": {n: x[n] for n in names}, "numbers": {**all_numbers(up, p), **{n: [float(v) for v in g[n]] for n in ("bands", "scales", "greys")}}})); print(k, e, flush=True)
