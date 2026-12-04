"""The layer model of the prototype (units' layers.py) against the layer model of the package on the base,
on the eyes 6001 to 6003: the traits of each, and, with the prototype's traits put into the package's model,
what the two return for the same places."""
import pickle, sys
import numpy as np
P = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
sys.path.insert(0, P + "proto")
import layers as PL  # the prototype's
import hashing as PH
import tissue as PT
from vivarium_eye_vessels.retina import layers as KL, tissue as KT, plexus

def proto_as_package_traits(eye):
    return dict(pit_width=eye["pit_width"], t_crit=eye["t_crit"], pit_floor=eye["pit_floor"], outer_centre=eye["outer_centre"],
                layer_scale=eye["layer_scale"], nfl_scale=eye["nfl_scale"], hump_shift_superior=eye["hump_shift"][0],
                hump_shift_inferior=eye["hump_shift"][1], density=eye["density"], density_bed_0=eye["density_bed"][0],
                density_bed_1=eye["density_bed"][1], density_bed_2=eye["density_bed"][2], density_bed_3=eye["density_bed"][3],
                lumen=eye["lumen_um"], free_zone=eye["free_zone_um"], blood_flow=eye["blood_flow_ul_min"])

rng = np.random.default_rng(1)
for seed in (6001, 6002, 6003):
    state, nodes = pickle.load(open(P + f"cache/eye{seed}.pkl", "rb"))
    eye = PL.eye_traits(seed, state["anat"])
    model = KL.Layers(seed, state["anat"], state["params"])
    print(f"=== eye {seed}: traits, prototype | package")
    ours = proto_as_package_traits(eye)
    for name in KL.TRAITS:
        print(f"   {name:22s} {ours.get(name, float('nan')):12.5f} | {model.traits[name]:12.5f}")
    print(f"   outline_phase (prototype) {eye['outline_phase']:.5f}; vortex_bias {eye['vortex_bias']:.4f}; disc {eye['disc']} r {eye['disc_radius']:.4f}")
    # the package's closed forms with the prototype's traits
    model.traits = dict(model.traits, **ours)
    x = rng.uniform(-3.2, 3.2, 20000); y = rng.uniform(-3.2, 3.2, 20000)
    far_x = rng.uniform(-9, 9, 5000); far_y = rng.uniform(-9, 9, 5000)
    for label, (px, py) in (("box of a 3 mm field", (x, y)), ("18 mm square", (far_x, far_y))):
        lay = PL.layers(px, py, eye)
        th = model.thickness(px, py); bd = model.boundaries(px, py)
        worst = {k: float(np.max(np.abs(lay[k] - th[k]))) for k in ("nfl", "gcl", "ipl", "inl", "opl", "outer")}
        worst.update({k: float(np.max(np.abs(lay[k] - bd[k]))) for k in ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl")})
        worst["z_rpe(proto) - z_bm(package)"] = float(np.max(np.abs(lay["z_rpe"] - bd["z_bm"])))
        worst["z_rpe(proto) - z_rpe(package)"] = float(np.max(np.abs(lay["z_rpe"] - bd["z_rpe"])))
        print(f"   {label}: largest difference, mm:", {k: f"{v:.2e}" for k, v in worst.items()})
        ident = [k for k in ("nfl", "gcl", "ipl", "inl", "opl", "outer") if np.array_equal(lay[k], th[k])]
        print("      bit-identical thickness arrays:", ident)
    theta = np.linspace(0, 2 * np.pi, 721)[:-1]
    for extra, capped in ((0.0, True), (2.0, False), (32.0, False)):
        a = PL.zone_radius(theta, eye, eye["t_crit"] + extra, capped)
        b = model.zone_radius(theta, extra)
        print(f"   zone_radius extra {extra:4.1f} um: prototype mean {a.mean():.5f} (min {a.min():.4f}, max {a.max():.4f}); package NaN in {int(np.isnan(b).sum())} of 720; largest difference where both {np.nanmax(np.abs(a - b)):.2e}")
    # the depth of a drawn vessel: the prototype's rule in field.py against Layers.vessel_depth
    tx, ty = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    rad = nodes["radius"].to_numpy(); vt = nodes["vtype"].to_numpy()
    ok = np.isfinite(rad) & (rad > 0)
    tx, ty, rad, vt = tx[ok], ty[ok], rad[ok], vt[ok]
    lay = PL.layers(tx, ty, eye)
    disc = np.asarray(eye["disc"]); on_disc = np.hypot(tx - disc[0], ty - disc[1]) < eye["disc_radius"]
    cover = 0.006
    at_boundary = lay["z_nfl_gcl"] + 1e-3 * np.where(vt == 1, -3.0, 8.0)
    riding = rad + cover + 0.3 * np.clip(lay["nfl"] - 2 * rad - cover, 0.0, None)
    t = np.clip((2e3 * rad - 20.0) / 40.0, 0, 1); sm = t * t * (3 - 2 * t)
    large = np.where(on_disc, 1.0, sm)
    proto_depth = np.maximum(rad + cover, (1 - large) * at_boundary + large * riding)
    pack_depth = model.vessel_depth(tx, ty, rad, vt)
    diff = np.abs(proto_depth - pack_depth)
    d_disc = np.hypot(tx - disc[0], ty - disc[1]) - eye["disc_radius"]
    cheb = np.maximum(np.abs(tx), np.abs(ty))
    print(f"   vessel depth over {len(tx)} rows: differs by more than 1e-12 mm at {int((diff > 1e-12).sum())} rows; all of them within 0.3 mm outside the disc rim: {bool(((diff > 1e-12) <= ((d_disc > 0) & (d_disc < 0.3))).all())}; largest {1e3 * diff.max():.1f} um")
    print(f"      nearest such row to the fovea (largest of |x|, |y|): {cheb[diff > 1e-12].min() if (diff > 1e-12).any() else None}; box of the 3 mm field with its pad reaches 3.15; rows that differ inside it: {int(((diff > 1e-12) & (cheb <= 3.15)).sum())}")
    print(f"      disc rim nearest to the fovea at x = {disc[0] - eye['disc_radius']:.3f}")
# hashes
key = PH.seed_key(6001)
print("=== hashes: prototype hashing.py against tissue.py of the base")
print("   seed_key equal:", int(key) == int(KT.seed_key(6001)))
i = np.arange(-50, 50); j = np.arange(100)
for stream in (51001, 777):
    a = PH.hash_u64(key, stream, i, j, 3); b = KT.hash_u64(KT.seed_key(6001), stream, i, j, np.int64(3), any_stream=True)
    print(f"   hash_u64 stream {stream} equal:", np.array_equal(a, b), "| hash01 equal:", np.array_equal(PH.hash01(key, stream, i, j, 3), KT.hash01(KT.seed_key(6001), stream, i, j, np.int64(3), any_stream=True)),
          "| hash_normal equal:", np.array_equal(PH.hash_normal(key, stream, i, j, 3), KT.hash_normal(KT.seed_key(6001), stream, i, j, np.int64(3), any_stream=True)))
try:
    KT.hash_u64(KT.seed_key(6001), 51001, i, j, any_stream=False)
except Exception as e:
    print("   a stream of the prototype without any_stream:", type(e).__name__)
try:
    sk = PH.hash_u64(key, 51001, i, j, 10)
    KT.hash_u64(sk, 51012, np.int64(0), np.int64(3), any_stream=True)
except Exception as e:
    print("   an array of names as the key (the key of a sprout):", type(e).__name__, str(e)[:90])
bk = PH.hash_u64(key, 777, 1)
print("   key of a bed is one number of type", type(bk).__name__, "| tissue gives", type(KT.hash_u64(KT.seed_key(6001), 777, np.int64(1), any_stream=True)).__name__, "equal:", int(bk) == int(KT.hash_u64(KT.seed_key(6001), 777, np.int64(1), any_stream=True)))
# a uint64 name (the name of a vessel) as a key of a hash
names = PH.hash_u64(key, 51014, i, j)
a = PH.hash01(key, 51032, names, 21); b = KT.hash01(KT.seed_key(6001), 51032, names, np.int64(21), any_stream=True)
print("   a uint64 name among the keys: equal", np.array_equal(a, b))
# noise
n1 = PH.Noise(key, 51020, (0.4, 1.0), components=2)
f = KT.waves(KT.seed_key(6001), 51020, (0.4, 1.0)) if False else None
xy = rng.uniform(-2, 2, (1000, 2))
w = KT.waves(KT.seed_key(6001), KT.STREAMS["ring_noise"], (0.4, 1.0))
print("   noise: hashing.Noise keys (component, wave, 0|1|2: length, direction, phase); tissue.waves keys (wave, 1|2|3: direction, phase, length) -> other numbers by construction")
print("   prototype tissue.Noise (generator) vs hashing.Noise (hash) at one place:", float(PT.Noise(6001, 41121, (0.06, 0.25), components=3)(xy[:1, 0], xy[:1, 1], 0)[0]), float(n1(xy[:1, 0], xy[:1, 1], 0)[0]))
