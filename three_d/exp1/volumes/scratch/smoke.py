import json, resource, sys, time
import numpy as np
sys.path.insert(0, "..") if False else None
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
import volumes as vm
NET = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks/eye%d_3mm_fovea"
t0 = time.time()
eye = vm.open_eye(NET % 6001)
print("open", round(time.time() - t0, 2), eye.field)
for fam in vm.FAMILIES:
    t0 = time.time()
    made = vm.scan(eye, fam, 0)
    print(fam, "s", round(time.time() - t0, 2), {k: v for k, v in made.physics.items() if k not in ("drawn", "streams")})
    for name in ("flow", "tail", "noise", "signal", "tail_free"):
        a = getattr(made, name)
        print("   ", name, a.dtype, a.shape, "min %.4g mean %.4g max %.4g" % (a.min(), a.mean(), a.max()), "share>0 %.3f" % (a > 0).mean())
    print("    bytes mean", made.volume.mean(), "max", made.volume.max(), "tail label share", made.tail_label.mean(), "shown share", made.shown.mean(), made.counts)
    print("    zone codes", np.bincount(made.zone.ravel(), minlength=3))
    print("    projection", json.dumps(vm.projection_against_the_picture(made, eye)))
print("peak MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
