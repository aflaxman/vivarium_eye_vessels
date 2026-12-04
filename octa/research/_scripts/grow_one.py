"""Grow one default eye in a fresh process; time it and record peak memory.

Usage: grow_one.py SEED STAGE CACHE_DIR
  STAGE = growth    : plexus.run(seed); pickles the state to CACHE_DIR/state_<seed>.pkl
  STAGE = geometry  : loads the pickled state, runs network.vessel_network; pickles the nodes
  STAGE = baseline  : imports only

Prints one JSON line with wall time, CPU time and the peak resident set size (ru_maxrss, the
high-water mark of the process, in MB) at each stage, plus the tracemalloc peak when
TRACE=1 is in the environment (slower; a separate run).
"""

import json
import os
import pickle
import resource
import sys
import time
import tracemalloc
from pathlib import Path


def rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def current_rss_mb() -> float:
    with open("/proc/self/statm") as f:
        pages = int(f.read().split()[1])
    return pages * os.sysconf("SC_PAGE_SIZE") / 2**20


def main() -> None:
    seed, stage, cache = int(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    trace = os.environ.get("TRACE") == "1"
    out = {"seed": seed, "stage": stage, "trace": trace}
    t0 = time.perf_counter()
    import numpy as np  # noqa: F401

    from vivarium_eye_vessels.retina import geometry, network, plexus

    out["import_s"] = time.perf_counter() - t0
    out["rss_after_import_mb"] = rss_mb()
    if stage == "baseline":
        print(json.dumps(out))
        return
    if stage == "growth":
        if trace:
            tracemalloc.start()
        t0, c0 = time.perf_counter(), time.process_time()
        state = plexus.init_state(seed)
        out["init_s"] = time.perf_counter() - t0
        out["rss_after_init_mb"] = rss_mb()
        t1 = time.perf_counter()
        step_times = []
        while True:
            s0 = time.perf_counter()
            more = plexus.step(state)
            step_times.append(time.perf_counter() - s0)
            if not more:
                break
        out["steps"] = int(state["step"])
        out["steps_s"] = time.perf_counter() - t1
        out["growth_s"] = time.perf_counter() - t0
        out["growth_cpu_s"] = time.process_time() - c0
        out["step_ms_mean"] = 1000 * float(np.mean(step_times))
        out["step_ms_max"] = 1000 * float(np.max(step_times))
        out["rss_peak_mb"] = rss_mb()
        out["rss_now_mb"] = current_rss_mb()
        if trace:
            out["tracemalloc_peak_mb"] = tracemalloc.get_traced_memory()[1] / 2**20
            tracemalloc.stop()
        out["n_sites"] = int(len(state["pts"]))
        if not trace:
            with open(cache / f"state_{seed}.pkl", "wb") as f:
                pickle.dump(state, f, protocol=pickle.HIGHEST_PROTOCOL)
            out["state_pickle_mb"] = (cache / f"state_{seed}.pkl").stat().st_size / 2**20
    elif stage == "geometry":
        with open(cache / f"state_{seed}.pkl", "rb") as f:
            state = pickle.load(f)
        out["rss_after_load_mb"] = rss_mb()
        out["rss_now_after_load_mb"] = current_rss_mb()
        if trace:
            tracemalloc.start()
        t0, c0 = time.perf_counter(), time.process_time()
        nodes = network.vessel_network(state, seed)
        out["geometry_s"] = time.perf_counter() - t0
        out["geometry_cpu_s"] = time.process_time() - c0
        out["rss_peak_mb"] = rss_mb()
        if trace:
            out["tracemalloc_peak_mb"] = tracemalloc.get_traced_memory()[1] / 2**20
            tracemalloc.stop()
        # a second computation in the same process: the cost without first-call overheads
        t0 = time.perf_counter()
        geometry.vessel_nodes(state)
        out["geometry_second_s"] = time.perf_counter() - t0
        out["n_nodes"] = int(len(nodes))
        out["nodes_memory_mb"] = float(nodes.memory_usage(deep=True).sum() / 2**20)
        if not trace:
            with open(cache / f"nodes_{seed}.pkl", "wb") as f:
                pickle.dump({"nodes": nodes, "attrs": dict(nodes.attrs)}, f)
            paths = network.save_network(nodes, cache / f"nodes_{seed}.parquet")
            out["parquet_mb"] = paths[0].stat().st_size / 2**20
    print(json.dumps(out))


if __name__ == "__main__":
    main()
