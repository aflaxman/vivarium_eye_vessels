"""A probe (never delivered; proto/nfl.py is not changed): the wall of a drawn vessel is also asked in space, so that a
drawn piece that is steep in depth (at the nerve head) is not passed through: a piece of a capillary or a join is not made
where its axis comes nearer in space than the lumen radius and the 4 um of item 4 to the axis of a drawn piece.

    probe_wall3.py NAME SEED SIDE CX CY      (CX = disc: the centre of the nerve head)  -> work/probes/NAME"""
import hashlib, json, sys, time
from pathlib import Path
import numpy as np
import assemble as A
import nfl as NF
from plan import eye_plan

planar = NF.Walls.hit
extra = dict(pieces_stopped_by_the_test_in_space_alone=0)


def hit(self, p0, p1, z0, z1):
    out = planar(self, p0, p1, z0, z1)
    if len(p0) == 0 or len(self.a) == 0:
        return out
    pi, dj = self._near(0.5 * (p0 + p1), 0.5 * float(np.hypot(*(p1 - p0).T).max()), self.clear)
    if len(pi):
        a3, b3 = np.column_stack([p0, z0]), np.column_stack([p1, z1])
        dist, _, _ = NF.seg_seg(a3[pi], b3[pi], self.a3[dj], self.b3[dj])
        more = np.zeros(len(p0), bool)
        more[pi[dist < self.d["radius"][dj] + self.clear]] = True
        extra["pieces_stopped_by_the_test_in_space_alone"] += int((more & ~out).sum())
        out |= more
    return out


NF.Walls.hit = hit
name, seed, side = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
t = eye_plan(seed)["traits"]
cx, cy = (float(t["disc"][0]), float(t["disc"][1])) if sys.argv[4] == "disc" else (float(sys.argv[4]), float(sys.argv[5]))
out = Path(__file__).resolve().parent / "probes"
out.mkdir(exist_ok=True)
start = time.time()
res = A.make(seed, (cx, cy), side, 0.4, prefix=str(out / name))
md5 = {tail: hashlib.md5((out / f"{name}{tail}").read_bytes()).hexdigest() for tail in ("_nodes.parquet", "_segments.parquet")}
rec = res["meta"]["growth"]["nfl"]
(out / f"{name}.record.json").write_text(json.dumps(dict(probe=name, what="walls of drawn vessels asked in space too", extra=extra, md5=md5, seconds=round(time.time() - start, 1), nfl=rec), indent=1, default=str))
print(name, extra, md5, "seconds", round(time.time() - start, 1), "| made over asked", rec["length_in_what_is_saved_step_by_step"]["bed_made_over_asked"])
