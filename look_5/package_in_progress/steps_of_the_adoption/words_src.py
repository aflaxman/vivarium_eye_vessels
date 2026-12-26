import pathlib, re
W = pathlib.Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
def edit(name, pairs):
    p = W / name; t = p.read_text()
    for a, b in pairs: assert t.count(a) == 1, (name, a[:90], t.count(a)); t = t.replace(a, b)
    p.write_text(t)
def wrapped(s, first, more, width=94, prefix=""):
    """a sentence as lines of a source string"""
    out, line = [], ""; words = s.split(" ")
    for k, w in enumerate(words):
        piece = w + (" " if k < len(words) - 1 else "")
        if len(more) + 2 + len(line) + len(piece) > width: out.append(line); line = piece
        else: line += piece
    out.append(line); return "\n".join(f'{more}"{l}"' for l in out)
SAID_1 = "What readers name against a superficial one: "
OLD = """    "ophthalmologists. The last of these tests were of nine eyes (nominal scans, resized as "
    "the printed pictures were), picked so that the dark middle of their deep slab is as "
    "large as in those pictures, as about one eye in five has it; the camera was set on "
    "scans of the same eyes. Eight pictures of the model beside the four published ones "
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
    "mm, and no human grader has seen such pictures in a blind test"
"""
NEW = ("ophthalmologists. The last of these tests were of nine eyes (nominal scans, resized as the printed pictures were), picked so that the dark middle of their deep slab is as large as in those pictures, as about one eye in five has it; the camera was set on scans of the same eyes. A single picture of the model among the four published ones was held the least real of the five by 4 of 16 readers in the superficial slab and by 7 of 16 in the deep one, where chance gives 3.2. Eight pictures of an earlier version beside the four were told from them nearly every time. What readers name against a superficial one: a rim of the dark middle that is nearly round and smooth; a fine net that is equally fine and bright everywhere; vessels of middle width that keep one width and close loops; and a grain of the dark middle that is as strong at its rim. Against a deep one: lines of one width and one brightness; an even grain of the dark middle up to its rim; a black ground between the lines; a smooth rim with the bare ends of lines; and places where vessels gather like a star. This says nothing of fields away from the fovea or of fields of 6 mm, and no human grader has seen such pictures in a blind test")
D = "src/vivarium_eye_vessels/octa/dataset.py"; t = (W / D).read_text()
edit(D, [(OLD, wrapped(NEW, "", "    ") + "\n"), ("said of ten to thirteen pictures side by side whether each is \"\n", "said of pictures side by side whether each is \"\n")])
edit("src/vivarium_eye_vessels/octa/presets.py", [("""        "chosen for it, on nominal scans of eyes with side trees, and side by side readers, "
        "AI vision models, tell its superficial pictures from the published ones nearly "
        "every time and its deep ones every time (docs/validation.md, section 7.9).",
""", """        "chosen for it, on nominal scans of eyes with side trees, and readers, AI vision "
        "models, who saw a single picture among four published ones still tell a part of its "
        "deep ones (docs/validation.md, section 7.9).",
""")])
T = "tests/test_octa_dataset.py"; t = (W / T).read_text(); i = t.index('    "ophthalmologists. The last of these tests were of nine eyes (nominal scans, resized as "\n', t.index("BESIDE_PUBLISHED_PICTURES = (")); j = t.index(")\n# Words by which that paragraph is known", i)
t = t[:i] + wrapped(NEW + " (in the repository of the package, `docs/validation.md`, section 7.9, has the pictures and the numbers).", "", "    ") + "\n" + t[j:]
a = '    "not know which was which said of ten to thirteen pictures side by side whether each is "\n'; assert t.count(a) == 1; t = t.replace(a, '    "not know which was which said of pictures side by side whether each is "\n')
head = pathlib.Path("/dev/shm/look2/head_test_octa_dataset.py").read_text(); k = head.index('    reported = said_in("validation.md", THE_PICTURES_READ)\n'); l = head.index("\n\ndef ", k); m = t.index('    reported = said_in("validation.md", THE_PICTURES_READ)\n'); n = t.index("\n\ndef ", m); body = head[k:l]
def sub(a, b):
    global body; assert body.count(a) == 1, (a[:80], body.count(a)); body = body.replace(a, b)
sub('        "of ten to thirteen pictures side by side": "Every reader saw ten to thirteen pictures",\n', "")
sub('''        "Eight pictures of the model beside the four published ones they told from them nearly "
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
''', '''        "A single picture of the model among the four published ones was held the least real of "
        "the five by 4 of 16 readers in the superficial slab": (
            "| superficial | as they are now | 16 | 4 | 10 |"
        ),
        "and by 7 of 16 in the deep one": "| deep | as they are now | 16 | 7 | 8 |",
        "where chance gives 3.2": "Chance gives 3.2 of 16",
        "Eight pictures of an earlier version beside the four were told from them nearly every "
        "time": (
            "So eight pictures of the model beside four published ones were told from them "
            "nearly every time"
        ),
''')
i = body.index("    # what gives a picture away: the first five signs"); body = body[:i] + '''    # what gives a picture away: the signs of the document for either slab, in the order in
    # which it numbers them
    of_the_document = reported[reported.index("**What still differs**") :]
    of_the_superficial, of_the_deep = of_the_document.split("*In the deep slab*:")
    of_either = (
        {
            "a rim of the dark middle that is nearly round and smooth": (
                "the rim of the dark middle (five of the six): near-circular and smooth"
            ),
            "a fine net that is equally fine and bright everywhere": (
                "the fine net (four): equally fine and equally bright everywhere"
            ),
            "vessels of middle width that keep one width and close loops": (
                "vessels of middle width that keep one width and join their neighbours, so that "
                "they close loops"
            ),
            "a grain of the dark middle that is as strong at its rim": (
                "the grain of the dark middle (two): equally strong up to the rim"
            ),
        },
        {
            "lines of one width and one brightness": "lines of one width and one brightness",
            "an even grain of the dark middle up to its rim": (
                "the grain of the dark middle (all eight): it lies evenly up to its rim"
            ),
            "a black ground between the lines": (
                "hardly any haze (seven): the ground between the lines is black"
            ),
            "a smooth rim with the bare ends of lines": (
                "a smooth oval rim with the bare ends of lines (six)"
            ),
            "places where vessels gather like a star": (
                "places where vessels gather like a star"
            ),
        },
    )
    against = said[said.index("against a superficial one: ") :].split("Against a deep one: ")
    for named, in_the_readme, in_the_document in zip(
        of_either, against, (of_the_superficial, of_the_deep)
    ):
        for number, sign in enumerate(named.values(), start=1):
            assert f"{number}. {sign}" in in_the_document, sign
        places = [in_the_readme.index(sign) for sign in named]
        assert places == sorted(places)
'''
t = t[:m] + body + t[n:]; (W / T).write_text(t); print("written")
