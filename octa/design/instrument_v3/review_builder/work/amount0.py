import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base/tests")
import octa_helpers as h
from vivarium_eye_vessels.octa.randomise import draw
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.presets import preset
from vivarium_eye_vessels.octa.scene import build_scene
device = preset("angiovue_3mm", **h.PATTERN)
scan = draw(device, 5, 0.0)
print("draw at amount 0:", scan)
made = build_scene(*h.little_eye(), h.FLAT, device)
try:
    acquire(made, 5, scan)
    print("taken")
except NotImplementedError as e:
    print("refused:", str(e)[:160])
print("only=():", draw(device, 5, 1.0, only=()))
