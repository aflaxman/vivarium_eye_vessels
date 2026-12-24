import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from deep_search import *
from soft_top import softened
from deep_fit import rms, targets
from deep_ring import ring
x = json.loads((Path(__file__).with_name("deep_centre_2.json")).read_text()); m, sd, groups = targets(); names = []
for e in (103, 130):
    rule, cam, dip = split(x); net = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); net, _ = relaid(net, e, stars=True, sight=0.9, **rule); net = dipped(net, e, dip)
    for soft, top in ((0.0, 14.5), (4.0, 14.5), (7.0, 13.0)):
        q = dataclasses.replace(d.cam({**cam, "top": top}), looks_max=LOOKS)
        if soft:
            slabs = dict(q.slabs); slabs["deep"] = dataclasses.replace(slabs["deep"], fade=(1e-6, 0.0, 1.0)); q = dataclasses.replace(q, slabs=slabs)
        one = d.scene.build_scene(*net[:3], d.surfaces.from_layer_grid(net[3]), q, (0.0, 0.0)); one = softened(one, soft) if soft else one
        pic = d.as_print(d.acquire.acquire(one, 9, d.Acquisition(), slabs=("deep",)).images["deep"]); p = f"/dev/shm/look2/soft_{e}_{soft:g}.png"; Image.fromarray(pic).save(p); names.append(p); v = numbers(pic, p); v["ring"] = ring(pic)
        print(e, soft, "mean", round(float(np.mean([rms((np.array(v[g]) - m[g]) / sd[g]) for g in groups])), 2), {g: round(rms((np.array(v[g]) - m[g]) / sd[g]), 2) for g in ("radius", "grey", "vessel", "ring", "rim grey", "rim holes")}, "ring", np.round(v["ring"][2:5], 3), np.round(v["ring"][9:12], 3), flush=True)
print("prints ring", np.round(m["ring"][2:5], 3), np.round(m["ring"][9:12], 3))
