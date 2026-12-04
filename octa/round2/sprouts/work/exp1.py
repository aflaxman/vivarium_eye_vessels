"""Variants of the growth parameters at 2 mm nasal of one eye: the judge's numbers and a drawing of each bed.
usage: exp1.py SEED OUT.png BED "name: k=v k=v" "name: ..." """
import sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import calib as C
import assemble as A
import drawlib as D
W = C.W
seed, out, bed = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
panels = []
for spec in sys.argv[4:]:
    name, _, rest = spec.partition(":")
    params = {}
    for item in rest.split():
        k, v = item.split("=", 1)
        node = params
        keys = k.split(".")
        for kk in keys[:-1]:
            node = node.setdefault(kk, {})
        node[keys[-1]] = eval(v)
    prefix = W / "nets" / f"exp_{seed}"
    res = A.make(seed, (2.0, 0.0), 1.6, 0.4, prefix=prefix, params=params)
    rows, _ = C.measure(prefix)
    r = rows[bed]
    text = f"{name}: L {r['L']:.1f} loop {r['loops'].get('mean_um2', 0):.0f} closed {r['closed']:.2f} strand {r['strand_mean_um']:.0f} tort {r['tortuosity']:.3f}"
    print(text, {k: res["meta"]["growth"][("svp", "icp", "dcp")[bed - 1]][k] for k in ("lattice_seeds", "sprouts", "second_wave_places", "left_the_plane")}, flush=True)
    panels.append(D.label(D.draw_bed(res["nodes"], res["segments"], (bed,), (2.0, 0.0), 1.0, 900, trees=(bed == 1), colour=True), text, 15))
D.row(panels).save(out)
