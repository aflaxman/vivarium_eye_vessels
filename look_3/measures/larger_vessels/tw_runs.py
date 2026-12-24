"""Joint search over the deep bed, the intermediate bed and the camera: python tw_runs.py DESIGN.json OUT FIRST_BLOCK LAST_BLOCK WORKER WORKERS
A block is an eye with one draw of the numbers "A:" (the intermediate bed); in it five nets, each a draw of "p:"/"P:"; each net under four draws of "x:" (camera).  -> OUT/bB_nN_cC_EYE_deep.png and .json"""
import os, sys
os.environ["LOOK2_SRC"] = "/dev/shm/look2/src_x"; sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from deep_search_s import *  # noqa: F401,F403
from vs_runs import shot, all_numbers
from fit14_parts import plain as plain_of
from vivarium_eye_vessels.retina import lines
if __name__ == "__main__":
    D = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); out.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[3:7]); old = json.loads(Path(D["design"]).read_text()); vary = D["vary"]; cam = D["camera"]; eyes = D["eyes"]; per_net, per_block = D["cameras"], D["nets"]
    pick = lambda kind, seed, zero: {n: plain_of(vary[n], 0.0 if zero else float(np.clip(z, -1.8, 1.8))) for n, z in zip([n for n in vary if n[:2] in kind], np.random.default_rng(seed).normal(size=sum(n[:2] in kind for n in vary)))}
    for b in range(first, last + 1):
        if b % workers != worker or (out / f"b{b}.done").exists(): continue
        e = eyes[b % len(eyes)]; a = pick(("A:",), [51, b], b < len(eyes)); fixed = {**{n[2:]: v for n, v in D["net"].items()}}; KEPT.clear(); began = time.time()
        try:
            above(e, {**old["above"], **{k: (tuple(v) if isinstance(v, list) else v) for k, v in fixed.items()}, **{n[2:]: v for n, v in a.items()}})
        except Exception:  # noqa: BLE001
            print(b, e, "above failed", traceback.format_exc()[-600:], flush=True); continue
        print(b, e, "above", round(time.time() - began), "s", flush=True); up = out / f"up_b{b}_{e}.png"
        for n in range(per_block):
            began = time.time(); q = pick(("p:", "P:"), [52, b, n], b < len(eyes) and n == 0)
            try:
                p = {**fixed, **{k[2:]: v for k, v in q.items()}}; p["crown_arms"] = tuple(D["net"].get("p:crown_arms", (6.0, 11.0))); net, said = built(e, {k: (tuple(v) if isinstance(v, list) else v) for k, v in p.items()})
            except Exception:  # noqa: BLE001
                print(b, n, e, "net failed", traceback.format_exc()[-600:], flush=True); continue
            for c in range(per_net):
                name = f"b{b}_n{n}_c{c}_{e}"; j = out / f"{name}.json"
                if j.exists(): continue
                x = pick(("x:",), [53, b, n, c], b < len(eyes) and n == 0 and c == 0); of = {**cam, **{k[2:]: v for k, v in x.items()}}
                try:
                    if not up.exists(): Image.fromarray(shot(net, of, 300 + int(e), ("superficial",))["superficial"]).save(up)
                    pic = out / f"{name}_deep.png"; Image.fromarray(shot(net, of, 300 + int(e))["deep"]).save(pic); j.write_text(json.dumps({"eye": e, "block": b, "net": n, "x": {**a, **q, **x}, "numbers": all_numbers(up, pic), "length": length_of(net)}))
                except Exception:  # noqa: BLE001
                    print(name, traceback.format_exc()[-600:], flush=True)
            print(b, n, e, round(time.time() - began), "s", round(length_of(net), 1), "mm a mm2", flush=True)
        (out / f"b{b}.done").write_text("")
