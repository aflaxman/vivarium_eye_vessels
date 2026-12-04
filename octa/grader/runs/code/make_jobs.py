"""Writes code/jobs.json: the trainings of stage 2 in their order (at most 30). To add a job, add it here at the end
and run again (the queue reads the file anew before every job; jobs that have a record stay done).

Order, as the task sets it, so that an early stop still answers the first questions:
  A   seed 0 of the main set of each label kind on its test, both patterns (10). For the label kind "large" BOTH
      forms of large2 on the standard pictures are main sets: g1_<pattern>_inner (large2 read from the picture) and
      g1lumen_<pattern>_inner (large2 cut by lumen, the form that scored 0.867 on the pictures of the form "loss").
      The coordinator's note 2 asks for "large2 labels on r2_units_all_inner and r2_sprouts_all_inner" and can be read
      either way; the colleague made both sets, and the lumen form on these pictures is also the combination that the
      transfer experiment names as not trained (second label rule, slab of both, every capillary).
  A2  seed 0 of the SAME PICTURES WITH THE OLD LABEL for the deep test, both patterns (2). The transfer experiment
      trained the deep sets of the form "loss" only, so no row exists for the pictures of g1_*_dvc (form "all")
      with the label they had before; without it the deep comparison would mix label and form. The set is round
      2's as it stands (round2/judging/sets/r2_<pattern>_all_dvc, nothing copied or changed); its tag here is
      g1old_<pattern>_dvc and not the set's name, because the transfer experiment's report reads every record
      whose tag begins with r2_ and counts them against its 54 planned trainings.
  B   seed 1 of A (10), and B2: seed 1 of A2 (2)
  C   the variants, seed 0 (6): the stricter cut, the wandering lines, the looser cut, on the units pictures.
(First list, 22:17: the lumen form stood among the variants with one seed; changed at 22:37, before any training,
for the reason under A. Left out for it: g1s_sprouts_dvc and g1w_sprouts_svc; never in the list: g1l_sprouts_*.
22:40, still before any training: the order WITHIN a block changed, see mains(); the jobs are the same.
00:08 on 4 December, after 13 trainings: the second training of g1_units_dvc lay 6.6 points from the first, so the
deep comparison needs a second training of the OLD label on the same pictures too: block B2 (seed 1 of A2), in place
of the two variants of least weight (g1l_units_svc on giarratano, g1s_sprouts_svc on rose1_svc). Still 30 jobs.)
"""
from __future__ import annotations

import json
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
G = OCTA / "grader" / "sets"
R2 = OCTA / "round2" / "judging" / "sets"


def job(block: str, folder: Path, tag: str, test: str, seed: int) -> dict:
    assert (folder / "meta.json").is_file(), folder
    return {"block": block, "set": str(folder), "tag": tag, "test": test, "seed": seed}


def mains(block: str, seed: int, block_of_the_old_deep_label: str) -> list[dict]:
    """Within a block: one pattern after the other, and within a pattern the tests whose outcome is least known first
    (the deep test and its comparison, then OCTA-500 with both forms of large2, then ROSE-1 superficial, then
    Giarratano), so that a queue that is cut short has every label kind for one pattern before it starts the next."""
    out = []
    for d in ("units", "sprouts"):
        out.append(job(block, G / f"g1_{d}_dvc", f"g1_{d}_dvc", "rose1_dvc", seed))
        out.append(job(block_of_the_old_deep_label, R2 / f"r2_{d}_all_dvc", f"g1old_{d}_dvc", "rose1_dvc", seed))
        out += [job(block, G / f"g1_{d}_inner", f"g1_{d}_inner", "octa500_3m", seed), job(block, G / f"g1lumen_{d}_inner", f"g1lumen_{d}_inner", "octa500_3m", seed),
                job(block, G / f"g1_{d}_svc", f"g1_{d}_svc", "rose1_svc", seed), job(block, G / f"g1_{d}_svc", f"g1_{d}_svc", "giarratano", seed)]
    return out


jobs = mains("A", 0, "A2")
jobs += mains("B", 1, "B2")
jobs += [job("C", G / "g1s_units_svc", "g1s_units_svc", "rose1_svc", 0),
         job("C", G / "g1s_units_dvc", "g1s_units_dvc", "rose1_dvc", 0),
         job("C", G / "g1w_units_svc", "g1w_units_svc", "rose1_svc", 0),
         job("C", G / "g1s_units_svc", "g1s_units_svc", "giarratano", 0),
         job("C", G / "g1l_units_svc", "g1l_units_svc", "rose1_svc", 0),
         job("C", G / "g1l_units_dvc", "g1l_units_dvc", "rose1_dvc", 0)]
assert len(jobs) <= 30, len(jobs)
out = Path(__file__).resolve().parent / "jobs.json"
tmp = out.with_suffix(".tmp")
tmp.write_text(json.dumps(jobs, indent=1))
tmp.replace(out)
print(f"{len(jobs)} jobs written to {out}")
