from pathlib import Path
def swap(path, pairs):
    p = Path(path); s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:80])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
swap("src/vivarium_eye_vessels/octa/dataset.py", [
('''    "large as in those pictures, as about one eye in five has it; the camera was set on "
    "scans of the same eyes. Most readers told the superficial pictures of the model from "
    "the published ones, and half of them took the simulated kind for the real one; every "
    "reader told the deep ones from them every time. What readers name against a deep one: "
    "the grain of the dark middle, which lies evenly up to its rim; fine vessels that run "
    "side by side at one distance and seldom join; places where vessels gather that are all "
    "alike; lines of one width and one brightness; and bright pieces that end bluntly at "
    "the rim. This says nothing of fields away from the fovea or of fields of 6 mm, and no "
    "human grader has seen such pictures in a blind test"
''', '''    "large as in those pictures, as about one eye in five has it; the camera was set on "
    "scans of the same eyes. They told the superficial pictures of the model from the "
    "published ones nearly every time, and the deep ones every time. What readers name "
    "against a superficial one: vessels of middle width that keep one width, run from one "
    "larger vessel to the next and close rings; a fine net of short pieces that does not "
    "follow from the vessels beside it; a round smooth rim of the dark middle; a grain in "
    "that middle which lies evenly up to the rim; and wide vessels in flat white. Against a "
    "deep one: the grain of the dark middle, which lies evenly up to its rim; fine vessels "
    "that run side by side at one distance and seldom join; places where vessels gather "
    "that are all alike; lines of one width and one brightness; and bright pieces that end "
    "bluntly at the rim. This says nothing of fields away from the fovea or of fields of 6 "
    "mm, and no human grader has seen such pictures in a blind test"
'''),
])
swap("src/vivarium_eye_vessels/octa/presets.py", [
('''        "chosen for it, on nominal scans of eyes with side trees, and side by side readers, "
        "AI vision models, still see two kinds of picture, and tell the deep ones from the "
        "published ones "
        "(docs/validation.md, section 7.9).",
''', '''        "chosen for it, on nominal scans of eyes with side trees, and side by side readers, "
        "AI vision models, tell its superficial pictures from the published ones nearly "
        "every time and its deep ones every time (docs/validation.md, section 7.9).",
'''),
])
swap("tests/test_octa_dataset.py", [
('''    """Where a scene with side trees was scanned under the preset whose numbers were
    chosen with them, the README says how that was done, what readers made of the
    pictures and what still gives a deep one away, each as the document of the validation
    reports it:''', '''    """Where a scene with side trees was scanned under the preset whose numbers were
    chosen with them, the README says how that was done, what readers made of the
    pictures and what still gives one of either slab away, each as the document of the
    validation reports it:'''),
('''        "Most readers told the superficial pictures of the model from the published ones": (
            "So side by side the two kinds are told apart by most readers"
        ),
        "half of them took the simulated kind for the real one": (
            "four of the eight readers took the simulated kind for the real one"
        ),
        "every reader told the deep ones from them every time": (
            "A deep picture of the model beside published ones is told from them every time"
        ),
''', '''        "They told the superficial pictures of the model from the published ones nearly every": (
            "So a superficial picture of the model beside published ones is told from them "
            "nearly every time"
        ),
        "and the deep ones every time": (
            "A deep picture of the model beside published ones is told from them every time"
        ),
'''),
('''    # what gives a deep picture away: the first five signs of the document, in the order in
    # which it numbers them
    named = {
        "the grain of the dark middle, which lies evenly up to its rim": (
''', '''    # what gives a picture away: the first five signs of the document for either slab, in the
    # order in which it numbers them
    of_the_document = reported[reported.index("**What still differs**") :]
    of_the_superficial, of_the_deep = of_the_document.split("*In the deep slab*:")
    named = {
        "vessels of middle width that keep one width": "vessels of middle width, some 15 to 30",
        "a fine net of short pieces": "the fine net, which all eight named",
        "a round smooth rim of the dark middle": "the rim of the dark middle (all eight): round",
        "a grain in that middle which lies evenly up to the rim": (
            "the grain of the dark middle (all eight): it lies evenly up to the ring"
        ),
        "wide vessels in flat white": "the widest vessels (all eight): flat white",
    }
    for number, in_the_document in enumerate(named.values(), start=1):
        assert f"{number}. {in_the_document}" in of_the_superficial, in_the_document
    against = said[said.index("against a superficial one: ") :]
    places = [against.index(in_the_readme) for in_the_readme in named]
    assert places == sorted(places) and places[-1] < against.index("Against a deep one: ")
    named = {
        "the grain of the dark middle, which lies evenly up to its rim": (
'''),
('''    of_the_document = reported[reported.index("**What still differs**") :]
    of_the_deep = of_the_document[of_the_document.index("*In the deep slab*:") :]
    for number, in_the_document in enumerate(named.values(), start=1):
        assert f"{number}. {in_the_document}" in of_the_deep, in_the_document
    assert "It lies evenly up to the first vessel;" in of_the_deep
''', '''    for number, in_the_document in enumerate(named.values(), start=1):
        assert f"{number}. {in_the_document}" in of_the_deep, in_the_document
    assert "It lies evenly up to the first vessel;" in of_the_deep
'''),
])
