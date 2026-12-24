import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
import numpy as np
from deep_noise import *
base = {"offset": 0.0346, "scale": 0.0326, "corr_fast_px": 0.80, "corr_slow_px": 0.64, "top": 14.0, "gain": 1.0, "residue": 0.28}
tries = {"was": {"offset": 0.0776, "scale": 0.0413, "corr_fast_px": 0.7, "corr_slow_px": 0.5, "residue": 0.26}, "a": {}, "b": {"offset": 0.02, "scale": 0.038}, "c": {"offset": 0.01, "scale": 0.045}, "d": {"offset": 0.03, "scale": 0.045}, "e": {"offset": 0.0, "scale": 0.05}, "f": {"offset": 0.0, "scale": 0.042}}
print("target", np.round(target[at["grain"]], 3), "spread", np.round(spread[at["grain"]], 3), "| along", np.round(target[at["grain along"]], 2), "across", np.round(target[at["grain across"]], 2))
for n, c in tries.items():
    y = np.mean([vector(deep_numbers(picture(e, {**base, **c}, 7))) for e in EYES], 0); z = (y - target) / spread
    print(f"{n:6s}", np.round(y[at["grain"]], 3), "| along", np.round(y[at["grain along"]], 2), "across", np.round(y[at["grain across"]], 2), "|", " ".join(f"{g} {rms(z[at[g]]):.2f}" for g in GROUPS))
