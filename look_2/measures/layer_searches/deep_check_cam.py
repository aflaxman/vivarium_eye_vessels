"""The deep pictures of saved networks under given numbers of the camera: python deep_check_cam.py CAMERA.json OUT_FOLDER NET.pkl ...   (writes NAME_deep.png and .json, prints every group)"""
import pickle
from whole_camera import *
from PIL import Image
from deep_search import length_of, numbers
from deep_fit import rms, targets
from numbers14 import as_print
import deep_noise2 as dn
if __name__ == "__main__":
    given = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); out.mkdir(exist_ok=True); s = {**dn.BASE, **given}
    if not isinstance(s["slabs.deep.top"], (list, tuple)):
        s["slabs.deep.top"] = ("ZEISS_IPL", -s["slabs.deep.top"])
    m, sd, groups = targets(); got = []
    for p in sys.argv[3:]:
        net = pickle.load(open(p, "rb")); name = Path(p).stem; pic = as_print(pictures(net, camera_of(s), 7100 + sum(map(ord, name)), ("deep",))["deep"]); q = out / f"{name}_deep.png"; Image.fromarray(pic).save(q); v = {**numbers(pic, q), "length": [length_of(net)]}; got.append(v); (out / f"{name}_deep.json").write_text(json.dumps({"numbers": {g: np.asarray(v[g], float).tolist() for g in groups}})); print(name, "mean", round(float(np.mean([rms((np.array(v[g]) - m[g]) / sd[g]) for g in groups])), 2), v["length"], flush=True)
    for g in groups:
        print(f"{g:14s}{np.mean([rms((np.array(v[g]) - m[g]) / sd[g]) for v in got]):7.2f}{rms((np.nanmean([v[g] for v in got], 0) - m[g]) / sd[g]):7.2f}")
    print(f"{'mean':14s}{np.mean([np.mean([rms((np.array(v[g]) - m[g]) / sd[g]) for v in got]) for g in groups]):7.2f}{np.mean([rms((np.nanmean([v[g] for v in got], 0) - m[g]) / sd[g]) for g in groups]):7.2f}")
