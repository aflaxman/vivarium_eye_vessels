"""The last steps of the camera on kept arrays: python fast.py keep DESIGN.json ANSWER.json NETS PREFIX EYE,EYE OUT WORKER WORKERS   -> OUT/EYE.npz (flow, tail, what lies above, the quantiles of the noise and the um that the slab holds) and a check against the camera itself"""
import sys; sys.path[:0] = ["/dev/shm/look2"]
from vs_runs import *  # noqa: F401,F403
from whole_camera import scene_of
from vs_runs import _a
from vivarium_eye_vessels.octa import compose
from vivarium_eye_vessels.octa.randomise import Acquisition
from scipy import ndimage as nd
from scipy.special import ndtri


def of_noise(scene, fields, name="deep", number=1):
    """Quantile of the noise and the um held, of one zone, as compose.static_noise takes them."""
    of_slab, zone, rule, slab_rule = scene.slabs[name], scene.zones[number], scene.preset.noise[number], scene.preset.slabs[name]; inner = compose._inner_surface(scene)
    t, b = compose._tissue_between(of_slab.top_um, of_slab.bottom_um, inner); top, bottom = compose._tissue_between(zone.top_um, zone.bottom_um, inner); thick = bottom - top; held = np.clip(np.minimum(b, bottom) - np.maximum(t, top), 0.0, None)
    whole = (t <= top) & (bottom <= b); whole &= (thick > 0) | compose._holds_the_rule(slab_rule, rule, t < top, bottom < b); share = np.where(whole, 1.0, 0.0); np.divide(held, thick, out=share, where=(thick > 0) & (share == 0)); cells = share * (rule.cells_min + rule.cells_per_um * thick)
    with np.errstate(all="ignore"): u = np.where(cells > 0, np.asarray(fields[number], float) ** (1.0 / np.maximum(cells, 1e-9)), 0.0)
    return np.where(cells > 0, compose._quantile(rule.family, np.clip(u, compose._LEAST_QUANTILE, compose._MOST_QUANTILE)), -1e3), held, ndtri(np.clip(np.asarray(fields[number], float), 1e-6, 1 - 1e-6))


def kept(net, cam, seed):
    """The arrays of the deep slab of one scan, and the picture that the camera makes of them."""
    got, real, scores = [], _a.merged, {}
    def merged(*a, **k): v = real(*a, **k); got.append(np.array(v)); return v
    s = scene_of(net, cam); _a.merged = merged; old = _a.LOSS; _a.LOSS = 1e-12
    try: shot_ = _a.acquire(s, seed, Acquisition(), slabs=("deep",))
    finally: _a.merged = real; _a.LOSS = old
    unit = shot_.record.get("unit_v") if hasattr(shot_, "record") and isinstance(shot_.record, dict) else None; fields = compose.zone_fields(s, seed); q, held, z = of_noise(s, fields); return dict(flow=got[0], tail=got[1], above=got[2], q=q, held=held, z=z), s, shot_


def deep_picture(k, x, preset, unit, pitch):
    """The deep picture as printed, of kept arrays under the settings x."""
    A = np.minimum(k["above"] / unit, 1.0); lost = 1.0 - x["loss"] * (A if x.get("loss_pow", 1.0) == 1.0 else A ** x["loss_pow"]); g = x["n1_g"]; scale = x["n1_30"] / (1 + 30 * g); noise = np.maximum(x["n1_off"] + scale * (1.0 + g * k["held"]) * k["q"], 0.0) * unit * lost; flow = k["flow"]
    if x.get("blur", 0.0) > 0:
        m = np.clip(x["blur"] * A ** x.get("blur_pow", 1.0), 0.0, 1.0); flow = flow + m * (nd.gaussian_filter(flow, x["blur_px"], mode="nearest") - flow)
    flow = flow * lost
    left = x["residue"] * k["tail"]; shown = np.maximum(np.maximum(np.where(flow > left, x["gain"] * flow, 0.0), left), noise)
    if x["veil"] > 0:
        v = nd.gaussian_filter(A, x["veil_px"], mode="nearest") if x["veil_px"] > 0 else A; v = x["veil"] * unit * (np.maximum(v - x["veil_c"], 0.0) / (1.0 - x["veil_c"])) ** x.get("veil_pow", 1.0); shown = shown + (v * np.maximum(1.0 + x["veil_cv"] * k["z"], 0.0) if x.get("veil_cv", 0.0) > 0 else v)
    if x.get("grain", 0.0) > 0: shown = np.maximum(shown + x["grain"] * unit * A * k["z2"], 0.0)
    d = preset.display; p = _a.processed(shown / unit, d, 1.0, pitch); return as_print(_a.exported(_a.grey_levels(p, d.black, _a.white_of_shot(d, d.black, None), d.gamma, d.levels), preset.export_pixels, d.jpeg_quality))


if __name__ == "__main__" and sys.argv[1] == "keep":
    D, answer = (json.loads(Path(q).read_text()) for q in sys.argv[2:4]); nets, prefix, eyes, out, worker, workers = Path(sys.argv[4]), sys.argv[5], sys.argv[6].split(","), Path(sys.argv[7]), int(sys.argv[8]), int(sys.argv[9]); out.mkdir(exist_ok=True); x = {**D["camera"], **{k[2:]: v for k, v in answer.items() if k[:2] == "x:"}}; cam = camera_of({**BASE, **places(x)})
    for i, e in enumerate(eyes):
        if i % workers != worker or (out / f"{e}.npz").exists(): continue
        net = pickle.load(open(nets / f"{prefix}_{e}.pkl", "rb")); _a.VEIL = _a.VEIL_2 = (0.0, 2.0, 0.0, 1.0); k, s, sh = kept(net, cam, 7000 + int(e)); unit = float(_a._settled(cam, 1, Acquisition(), ("deep",))[3]); pitch = s.grid.pitch_um
        for y in ({**x, "veil": 0.0, "loss": 1e-12}, x):
            mine = deep_picture(k, y, cam, unit, pitch); _a.LOSS = y["loss"]; _a.VEIL = (y["veil"], y["veil_px"], y["veil_c"], 1.0); _a.VEIL_CV = 0.0; theirs = as_print(_a.acquire(s, 7000 + int(e), Acquisition(), slabs=("deep",)).images["deep"]); print(e, "largest difference in greys", int(np.abs(mine.astype(int) - theirs.astype(int)).max()), "pixels that differ", int((mine != theirs).sum()), "unit", unit, "pitch", pitch, flush=True)
        up = as_print(_a.acquire(s, 7000 + int(e), Acquisition(), slabs=("superficial",)).images["superficial"]); np.savez(out / f"{e}.npz", up=up, unit=unit, pitch=pitch, **{a: v.astype(np.float32) for a, v in k.items()})
