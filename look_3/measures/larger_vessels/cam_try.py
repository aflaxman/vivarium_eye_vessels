"""Changes of the camera alone on saved fields of an answer: python cam_try.py DESIGN.json ANSWER.json VARIANTS.json NETS PREFIX EYE,EYE OUT WORKER WORKERS  (names without x:) -> OUT/VARIANT_EYE.png, _deep.png, OUT_num/"""
import sys; sys.path[:0] = ["/dev/shm/look2"]
from vs_runs import *  # noqa: F401,F403
D, A, V = (json.loads(Path(q).read_text()) for q in sys.argv[1:4]); nets, prefix, eyes, out, worker, workers = Path(sys.argv[4]), sys.argv[5], sys.argv[6].split(","), Path(sys.argv[7]), int(sys.argv[8]), int(sys.argv[9]); out.mkdir(exist_ok=True); num = Path(str(out) + "_num"); num.mkdir(exist_ok=True); base = {**D["camera"], **{k[2:]: v for k, v in A.items() if k[:2] == "x:"}}
for i, e in enumerate(eyes):
    if i % workers != worker: continue
    net = pickle.load(open(nets / f"{prefix}_{e}.pkl", "rb"))
    for k, x in V.items():
        q = num / f"{k}_{e}.json"
        if q.exists(): continue
        t = time.time(); two = shot(net, {**base, **x}, 300 + int(e), ("superficial", "deep")); a, b = out / f"{k}_{e}.png", out / f"{k}_{e}_deep.png"; Image.fromarray(two["superficial"]).save(a); Image.fromarray(two["deep"]).save(b); q.write_text(json.dumps(all_numbers(a, b))); print(k, e, round(time.time() - t), "s", flush=True)
