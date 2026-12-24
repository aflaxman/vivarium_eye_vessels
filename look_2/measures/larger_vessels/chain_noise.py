import pickle, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from whole_camera import *
import deep_noise3 as dn
from vivarium_eye_vessels.octa import compose
net = pickle.load(open("/dev/shm/look2/nets_d/h6_102.pkl", "rb")); dn.BASE["slabs.deep.top"] = ("ZEISS_IPL", -14.6); cam = camera_of(dn.BASE); print({k: dn.BASE[k] for k in dn.BASE if k.startswith(("noise.1", "display", "slabs", "removal"))}); print("display", cam.display)
one = scene_of(net, cam); n = compose.static_noise(one, compose.zone_fields(one, 7), "deep", 1.0, 1.0, 1.0); print(n.shape); c = n.shape[0] // 2; yy, xx = np.mgrid[: n.shape[0], : n.shape[1]]; m = np.hypot(yy - c, xx - c) < 30; print("noise in the middle: mean %.4f sd %.4f share at 0 %.2f, quantiles" % (n[m].mean(), n[m].std(), (n[m] <= 0).mean()), np.round(np.percentile(n[m], (10, 25, 50, 75, 90, 97)), 3)); s = one.slabs["deep"]; print("slab thick um", float((s.bottom_um - s.top_um)[m].mean())); z = one.zones; print("zones", [(float(q.top_um[m].mean()), float(q.bottom_um[m].mean())) for q in z], "slab", float(s.top_um[m].mean()), float(s.bottom_um[m].mean()))
