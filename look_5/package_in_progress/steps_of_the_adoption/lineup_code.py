from pathlib import Path
def swap(path, pairs):
    p = Path(path); s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
old = '''    "scans of the same eyes. They told the superficial pictures of the model from the "
    "published ones nearly every time, and the deep ones every time. What readers name "
    "against a superficial one: vessels of middle width that keep one width, run from one "
    "larger vessel to the next and close rings; a fine net of short pieces that does not "
    "follow from the vessels beside it; a round smooth rim of the dark middle; a grain in "
    "that middle which lies evenly up to the rim; and wide vessels in flat white. Against a "
    "deep one: the grain of the dark middle, which lies evenly up to its rim; fine vessels "
    "that run side by side at one distance and seldom join; places where vessels gather "
    "that are all alike; lines of one width and one brightness; and bright pieces that end "
    "bluntly at the rim. This says nothing of fields away from the fovea or of fields of 6 "
'''
new = '''    "scans of the same eyes. Eight pictures of the model beside the four published ones "
    "they told from them nearly every time, and in the deep slab every time. A single one "
    "among the four was held the least real by two of eight readers in the superficial "
    "slab, where chance gives 1.6, and by seven of eight in the deep one. What readers name "
    "against a superficial one: vessels of middle width that keep one width, run from one "
    "larger vessel to the next and close rings; a fine net of short pieces that does not "
    "follow from the vessels beside it; a round smooth rim of the dark middle; a grain in "
    "that middle which lies evenly up to the rim; and wide vessels in flat white. Against a "
    "deep one: the grain of the dark middle, which lies evenly up to its rim; fine vessels "
    "that run side by side at one distance and seldom join; places where vessels gather "
    "that are all alike; lines of one width and one brightness; and bright pieces that end "
    "bluntly at the rim. This says nothing of fields away from the fovea or of fields of 6 "
'''
swap("src/vivarium_eye_vessels/octa/dataset.py", [(old, new)])
swap("tests/test_octa_dataset.py", [(old, new),
('''        "They told the superficial pictures of the model from the published ones nearly every": (
            "So a superficial picture of the model beside published ones is told from them "
            "nearly every time"
        ),
        "and the deep ones every time": (
            "A deep picture of the model beside published ones is told from them every time"
        ),
''', '''        "Eight pictures of the model beside the four published ones they told from them nearly "
        "every time": (
            "So eight superficial pictures of the model beside four published ones are told "
            "from them nearly every time"
        ),
        "and in the deep slab every time": (
            "A deep picture of the model beside published ones is told from them every time"
        ),
        "A single one among the four was held the least real by two of eight readers in the "
        "superficial slab, where chance gives 1.6": (
            "In the superficial slab the simulated picture was held the least real of the five "
            "by two of the eight readers, where chance gives 1.6"
        ),
        "and by seven of eight in the deep one": (
            "In the deep slab it was held the least real by seven of the eight"
        ),
''')])
swap("src/vivarium_eye_vessels/octa/presets.py", [('''        "chosen for it, on nominal scans of eyes with side trees, and side by side readers, "
        "AI vision models, tell its superficial pictures from the published ones nearly "
        "every time and its deep ones every time (docs/validation.md, section 7.9).",
''', '''        "chosen for it, on nominal scans of eyes with side trees, and readers, AI vision "
        "models, who saw eight of its pictures beside four published ones told them nearly "
        "every time, and a single deep one among the four as well (docs/validation.md, "
        "section 7.9).",
''')])
