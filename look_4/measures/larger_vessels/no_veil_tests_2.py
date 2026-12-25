exec(open("/dev/shm/look2/no_veil_tests.py").read().split('edit("tests/octa_helpers.py"')[0])
edit("tests/test_octa_acquire.py", [
    ("# the eight forms that came later, which are off in these six. The seventh preset, which\n# has all of the eight on,", "# the seven forms that came later, which are off in these six. The seventh preset, which\n# has all of the seven on,", 1),
    ('len(of_renamed["preset_changes"]) == 41', 'len(of_renamed["preset_changes"]) == 38', 1),
    ("len(dataclasses.fields(Preset)) == 41", "len(dataclasses.fields(Preset)) == 38", 1),
])
print("ok")
