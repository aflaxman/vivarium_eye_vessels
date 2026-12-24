import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from deep_search import *
import dataclasses
from vivarium_eye_vessels.octa.randomise import Acquisition
e = 119; net = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); rule, cam, dip = split({**json.loads((Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p/deep_best_1.json")).read_text()), "uneven": 0.2})
new, _ = relaid(net, e, stars=True, sight=0.9, **rule); one = d.scene.build_scene(*new[:3], d.surfaces.from_layer_grid(new[3]), d.cam(cam), (0.0, 0.0)); S = Image.new("L", (4 * 460, 460), 255)
pics = [d.acquire.acquire(one, 5, Acquisition(), slabs=("superficial", "deep")), d.acquire.acquire(one, 5, Acquisition(tails=0), slabs=("deep",))]
for i, p in enumerate((pics[0].images["superficial"], pics[0].images["deep"], pics[1].images["deep"])):
    S.paste(Image.fromarray(p).resize((450, 450), Image.LANCZOS), (i * 460, 0))
x, y = new[0]["x"].to_numpy(), new[0]["y"].to_numpy(); sg = new[1]; q = (sg["bed"] == 3).to_numpy(); L = Image.new("L", (900, 900), 0); from PIL import ImageDraw; D = ImageDraw.Draw(L)
for a, b in zip(sg["a"].to_numpy()[q], sg["b"].to_numpy()[q]):
    D.line([(300 * (x[a] + 1.5), 300 * (1.5 - y[a])), (300 * (x[b] + 1.5), 300 * (1.5 - y[b]))], fill=255, width=2)
S.paste(L.resize((450, 450), Image.LANCZOS), (3 * 460, 0)); S.save("/dev/shm/look2/lane.png")
