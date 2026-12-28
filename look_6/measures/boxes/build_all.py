"""Build every field of the report, one after the other, each in a process of its own (a fork)
so that only one is at work; a field that lies in out/ already is passed over.

build_all.py [GROUP ...]: the groups of JOBS below, the first two of them without one."""
import os
import sys
import time
import traceback

import fields_of as f

TWELVE = [
    (12, (0.6137, -0.4051), 1.5),
    (12, (-9.4, 0.0), 1.0),
    (12, (0.0, 7.2), 1.0),
    (12, (4.5, 0.4), 2.0),
    (12, (-6.5, 5.0), 1.0),
    (12, (0.0, 0.0), 1.5),
    (2003, (-2.4, 1.7), 1.5),
    (2003, (4.6, 0.4), 2.0),
    (2003, (0.0, 0.0), 1.5),
    (2003, (-9.3, 0.5), 1.0),
    (2003, (0.0, -7.2), 1.0),
    (2003, (8.8, -3.0), 1.0),
]
# Six pairs whose saved squares (side + 0.8 mm) overlap by a half.
PAIRS = [
    ((12, (-8.97, 1.4), 1.0), (12, (-8.97, 2.3), 1.0)),
    ((12, (9.53, -0.6), 1.0), (12, (9.53, 0.3), 1.0)),
    ((12, (0.6137, -0.4051), 1.5), (12, (1.7637, -0.4051), 1.5)),
    ((2003, (-2.4, 1.7), 1.5), (2003, (-2.4, 2.85), 1.5)),
    ((2001, (-7.6, -2.0), 1.0), (2001, (-7.6, -1.1), 1.0)),
    ((2005, (2.0, 4.0), 1.5), (2005, (3.15, 4.0), 1.5)),
]
# The fields whose built deep beds the paragraph cut to smaller boxes, with the wider halo.
MORE = [(12, (0.0, 0.0), 3.0, 2.0), (2001, (-4.24, 4.24), 2.0, 2.0)]
JOBS = {
    "twelve": [(*job, halo) for job in TWELVE for halo in (1.5, 2.0)],
    "pairs": [(*job, 1.5) for pair in PAIRS for job in pair],
    "more": MORE,
}


def main(groups):
    jobs, seen = [], set()
    for group in groups or ["twelve", "pairs"]:
        for job in JOBS[group]:
            if job not in seen:
                seen.add(job)
                jobs.append(job)
    of_eye, of_plan = {}, {}
    for seed, centre, side, halo in jobs:
        name = f.name_of(seed, centre, side, halo)
        if os.path.exists(f"{f.OUT}/{name}.pkl"):
            continue
        if os.path.exists(f.HERE + "/stop"):
            print("stopped", flush=True)
            return
        if seed not in of_eye:
            start = time.time()
            of_eye, of_plan = {seed: f.eye(seed)}, {}
            print(f"eye {seed}: {time.time() - start:.0f} s", flush=True)
        if (seed, halo) not in of_plan:
            start = time.time()
            made = f.plan(seed, halo)
            # the side trees of the eye are grown by the first field that reads them, and kept
            # with the plan: grow them here, so that every fork finds them
            with f.np.errstate(all="ignore"):
                f.capillaries._side_trees_of_the_eye(
                    f.capillaries._plan_of_the_eye(
                        f.capillaries._begin(
                            *of_eye[seed], centre, side, None, None, made, False, None
                        )
                    )
                )
            of_plan[seed, halo] = made
            print(f"plan of {seed}, halo {halo}: {time.time() - start:.0f} s", flush=True)
        child = os.fork()
        if child == 0:
            code = 0
            try:
                done = f.build(
                    seed, centre, side, halo, of_eye[seed], of_plan[seed, halo]
                )
                print(
                    f"{name}: {done['seconds']:.0f} s, {done['peak_gb']:.2f} GB, "
                    f"{len(done['net'][1])} pieces, {time.strftime('%H:%M:%S')}",
                    flush=True,
                )
            except BaseException:
                print(name, "FAILED", traceback.format_exc(), flush=True)
                code = 1
            os._exit(code)
        os.waitpid(child, 0)
    print("ended", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
