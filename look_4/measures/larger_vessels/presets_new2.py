from pathlib import Path
F = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa/presets.py")
s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)
put("chosen = (_OF_THE_SPECKLE, _OF_THE_GRAIN, _CHOSEN_OF_THE_REMOVAL)", "chosen = (_OF_THE_SPECKLE, _OF_THE_GRAIN, _CHOSEN_BY_THE_PAIRS)")
F.write_text(s)
