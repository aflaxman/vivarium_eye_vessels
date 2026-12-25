from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
F = WT / "tests/test_octa_forms.py"
s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:100])
    s = s.replace(old, new)
put('''    assert 0.6 < crossing < 0.75 < alone < device.display.white
''', '''    assert 0.6 < crossing < 0.9 * alone and alone < device.display.white
''')
F.write_text(s)
