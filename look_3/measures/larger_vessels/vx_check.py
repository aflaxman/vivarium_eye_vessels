"""Old and new camera on saved fields that the search did not see: python vx_check.py NAME=X.json,NAME=X.json NETS PREFIX EYE,EYE OUT WORKER WORKERS"""
import sys; sys.path[:0] = ["/dev/shm/look2"]
from vs_runs import *  # noqa: F401,F403
OLD = {"veil": 0.0, "veil_px": 2.0, "veil_c": 0.0, "loss": 0.42, "n1_g": 0.0455, "n1_30": 0.0125 * (1 + 30 * 0.0455), "n1_off": -0.00269, "gain": 0.944, "fast": 0.721, "slow": 0.57, "residue": 0.0639, "pit": 0.0}
kinds = {k: (OLD if f == "old" else json.loads(Path(f).read_text())) for k, f in (q.split("=") for q in sys.argv[1].split(","))}; nets, prefix, eyes, out, worker, workers = Path(sys.argv[2]), sys.argv[3], sys.argv[4].split(","), Path(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]); out.mkdir(exist_ok=True); num = Path(str(out) + "_num"); num.mkdir(exist_ok=True)
for i, e in enumerate(eyes):
    if i % workers != worker: continue
    net = pickle.load(open(nets / f"{prefix}_{e}.pkl", "rb"))
    for k, x in kinds.items():
        q = num / f"{k}_{e}.json"
        if q.exists(): continue
        t = time.time(); two = shot(net, x, 7000 + int(e), ("superficial", "deep")); a, b = out / f"{k}_{e}.png", out / f"{k}_{e}_deep.png"; Image.fromarray(two["superficial"]).save(a); Image.fromarray(two["deep"]).save(b); q.write_text(json.dumps(all_numbers(a, b))); print(k, e, round(time.time() - t), "s", flush=True)
