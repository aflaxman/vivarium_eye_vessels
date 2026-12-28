"""Part 1: every one of the twelve fields with a halo of 1.5 and with one of 2.0 mm, piece by
piece in the whole square that both save, and whether each network is one."""
import json
import os
import pickle

import fields_of as f
from build_all import TWELVE
from compare import compare, numbers, pieces, told

from vivarium_eye_vessels.retina import interchange
from vivarium_eye_vessels.vnv import capillary_anatomy

DONE = f.HERE + "/part1.json"
done = json.load(open(DONE)) if os.path.exists(DONE) else {}
for seed, centre, side in TWELVE:
    name = f.name_of(seed, centre, side, 0)[:-3]
    paths = [f"{f.OUT}/{f.name_of(seed, centre, side, halo)}.pkl" for halo in (1.5, 2.0)]
    if name in done or not all(map(os.path.exists, paths)):
        continue
    nets = [pickle.load(open(path, "rb"))["net"] for path in paths]
    half = side / 2 + 0.4
    square = (centre[0] - half, centre[0] + half, centre[1] - half, centre[1] + half)
    # the two save one square: every piece of either is compared, those on its border too
    one, two = (pieces(net, square, edge=-1.0) for net in nets)
    assert [len(p["key"]) for p in (one, two)] == [len(net[1]) for net in nets]
    found = compare(one, two)
    checks = []
    for net in nets:
        try:
            with f.np.errstate(all="ignore"):
                interchange.validate(*net)
            valid = "taken"
        except ValueError as error:
            valid = f"refused: {error}"
        with f.np.errstate(all="ignore"):
            way = capillary_anatomy.without_a_way(capillary_anatomy.network(*net))
        removal = {k: net[2]["removed"][k] for k in ("left_saved", "left_built", "smaller_box")}
        checks.append(dict(validate=valid, way={k: float(v) for k, v in way.items()}, removal=removal))
    text = told(one, two, found)
    whole = [len(net[1]) for net in nets]
    done[name] = dict(text=text, whole=whole, checks=checks, numbers=numbers(one, two, found))
    with open(DONE, "w") as file:
        json.dump(done, file, indent=1)
    print(f"{name}: {whole} saved; {text}", flush=True)
    for halo, check in zip((1.5, 2.0), checks):
        way = check["way"]
        print(
            f"   halo {halo}: validate {check['validate']}; blind_ends {way['blind_ends']:g}, "
            f"islands {way['islands']:g}, on_no_way {way['on_no_way']:g} of {way['vessels']:g}, "
            f"arteries_only {way['arteries_only']:g}, veins_only {way['veins_only']:g}, neither "
            f"{way['neither']:g}; the removal left {check['removal']['left_saved']['pieces']} pieces "
            f"in what is saved, a box smaller by 0.3 mm decides "
            f"{check['removal']['smaller_box']['pieces']} pieces otherwise",
            flush=True,
        )
