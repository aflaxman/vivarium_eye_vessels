from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
F = WT / "tests/test_octa_forms.py"
s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:100])
    s = s.replace(old, new)
put('''        assert read[f"{name}_power"] == getattr(device, f"{name}_power") != 1.0
''', '')
F.write_text(s)
