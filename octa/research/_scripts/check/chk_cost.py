"""Time and peak resident memory of one stage in a process of its own.
python chk_cost.py growth|geometry SEED"""
import sys, time, resource, pickle, json, io
mode, seed = sys.argv[1], int(sys.argv[2])
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
import numpy, scipy, pandas
from vivarium_eye_vessels.retina import plexus, network
out = {"mode": mode, "seed": seed, "rss_after_imports_mb": rss()}
if mode == "growth":
    t0 = time.perf_counter(); c0 = time.process_time()
    state = plexus.init_state(seed)
    t1 = time.perf_counter()
    steps = []
    while True:
        s0 = time.perf_counter()
        more = plexus.step(state)
        steps.append(time.perf_counter() - s0)
        if not more:
            break
    t2 = time.perf_counter()
    out.update(init_s=t1 - t0, steps=len(steps), step_ms_mean=1000 * sum(steps) / len(steps), step_ms_max=1000 * max(steps), growth_wall_s=t2 - t0, growth_cpu_s=time.process_time() - c0, rss_peak_mb=rss())
    blob = pickle.dumps(state)
    out["state_pickle_mb"] = len(blob) / 1e6
    with open(f"cache/state_only_{seed}.pkl", "wb") as f:
        f.write(blob)
else:
    with open(f"cache/state_only_{seed}.pkl", "rb") as f:
        state = pickle.load(f)
    out["rss_state_loaded_mb"] = rss()
    t0 = time.perf_counter(); nodes = network.vessel_network(state, seed); t1 = time.perf_counter()
    out["geometry_first_s"] = t1 - t0
    out["rss_peak_mb"] = rss()
    t0 = time.perf_counter(); network.vessel_network(state, seed); out["geometry_second_s"] = time.perf_counter() - t0
    out["rows"] = len(nodes)
    out["table_mb_in_memory"] = float(nodes.memory_usage(deep=True).sum() / 1e6)
    buf = io.BytesIO(); nodes.rename_axis("node").reset_index().to_parquet(buf, index=False)
    out["parquet_mb"] = len(buf.getvalue()) / 1e6
print(json.dumps(out))
