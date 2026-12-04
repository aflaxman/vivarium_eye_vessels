"""The queue: every eye through every design, one process at a time, resumable.

    /opt/vev/bin/python -I -B run_queue.py [--forms loss,all] [--designs units,sprouts,lobules,fitted] [--seeds 6301-6324]
                                       [--keep-networks] [--retry]

For each eye, for each design: build the network (py.sh build_network.py; the first design of an eye
grows the eye into work/eyes, the others read it), render it (render_sets.py: pictures, labels, kept
data, records), delete the network. What has its render records and files is not made again; a network
that is still on disk is not built again. Before every build and every render the load average is
looked at; above 4 the queue waits (the rule of the machine). A job that fails leaves
work/records/failed_DESIGN_SEED.json and the queue goes on; such a job is tried again only with --retry.

A further form (forms.py) is made for all eyes with  --forms NAME : the networks are built again from
their records' recipe (design, seed, field, margin) and only the new form is rendered.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common as c  # noqa: E402

PY = "/opt/vev/bin/python"
NETWORK_SUFFIXES = ("_nodes.parquet", "_segments.parquet", ".json", "_layers.npz")


def render_done(design: str, form: str, seed: int) -> bool:
    if not (c.RECORDS / f"render_{design}_{form}_e{seed}.json").exists():
        return False
    for a in c.acquisitions_of(seed):
        sample = c.sample_id(seed, a)
        for slab, spec in c.SLABS.items():
            folder = c.set_dir(design, form, slab)
            if not (folder / "images" / f"{sample}.png").exists() or not all((folder / "labels" / n / f"{sample}.png").exists() for n in spec["labels"]):
                return False
    return True


def run(command: list[str], log_name: str) -> tuple[int, float, str]:
    env = dict(os.environ, MPLBACKEND="Agg", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    start = time.time()
    done = subprocess.run(command, capture_output=True, text=True, env=env, cwd=str(HERE))
    text = (done.stdout or "") + (done.stderr or "")
    with open(c.LOGS / log_name, "a") as handle:
        handle.write(text)
    return done.returncode, time.time() - start, text


def parse_seeds(text: str) -> list[int]:
    out: list[int] = []
    for part in text.split(","):
        if "-" in part:
            first, last = part.split("-")
            out += list(range(int(first), int(last) + 1))
        else:
            out.append(int(part))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--forms", default=",".join(c.FORMS))
    parser.add_argument("--designs", default="units,sprouts,lobules,fitted")
    parser.add_argument("--seeds", default=f"{c.SEEDS[0]}-{c.SEEDS[-1]}")
    parser.add_argument("--keep-networks", action="store_true")
    parser.add_argument("--retry", action="store_true")
    args = parser.parse_args()
    forms, designs, seeds = args.forms.split(","), args.designs.split(","), parse_seeds(args.seeds)
    c.LOGS.mkdir(parents=True, exist_ok=True)
    c.say(f"queue: {len(seeds)} eyes x {designs} x forms {forms}")
    for seed in seeds:
        for design in designs:
            todo = [f for f in forms if not render_done(design, f, seed)]
            prefix = c.network_prefix(design, seed)
            if not todo:
                if not args.keep_networks:  # a network left by an earlier run or a test
                    for suffix in NETWORK_SUFFIXES:
                        Path(f"{prefix}{suffix}").unlink(missing_ok=True)
                continue
            failed = c.RECORDS / f"failed_{design}_{seed}.json"
            if failed.exists() and not args.retry:
                continue
            waited = 0.0
            if not all(Path(f"{prefix}{s}").exists() for s in NETWORK_SUFFIXES) or not (c.RECORDS / f"net_{design}_{seed}.json").exists():
                waited += c.wait_for_load(what=f"before building {design} {seed}")
                code, seconds, text = run([str(HERE / "py.sh"), "build_network.py", design, str(seed)], "build.log")
                if code != 0:
                    c.write_json(failed, dict(design=design, seed=seed, stage="build", exit=code, tail=text[-3000:]))
                    c.say("FAILED build", design, seed, text[-300:].replace("\n", " | "))
                    continue
            waited += c.wait_for_load(what=f"before rendering {design} {seed}")
            code, seconds, text = run([PY, "-I", "-B", "render_sets.py", design, str(seed), "--forms", ",".join(todo)], "render.log")
            if code != 0 or any(not render_done(design, f, seed) for f in todo):
                c.write_json(failed, dict(design=design, seed=seed, stage="render", exit=code, tail=text[-3000:]))
                c.say("FAILED render", design, seed, text[-300:].replace("\n", " | "))
                continue
            if failed.exists():
                failed.unlink()
            if not args.keep_networks:
                for suffix in NETWORK_SUFFIXES:
                    Path(f"{prefix}{suffix}").unlink(missing_ok=True)
            last = [line for line in text.strip().splitlines() if "rendered" in line]
            c.say("done", design, seed, todo, f"render stage {seconds:.0f} s, waited for the load {waited:.0f} s;", last[-1].split("rendered", 1)[-1].strip() if last else "")
    c.say("queue: end of the list")


if __name__ == "__main__":
    main()
