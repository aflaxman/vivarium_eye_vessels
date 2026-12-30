"""The presets of the OCTA instrument that carry a notice of their own.

Three of the presets are held in a module of their own, whose head is a notice, with
what else rests on the pictures behind them; a text file beside the module holds the
notice a second time. What is held:

- that the move changed no preset: every preset has the digest that it had;
- where the two data sets that the notice names may be named: in that module and in its
  text file, and outside them in the lines of a list alone, which hold no number; and
  among the tests in the two files of the tests of the notice, this one and the file
  beside it that holds the numbers of the three presets a second time. The rule is read
  off the sources, and a name that is planted in a copy of a source is found, however
  it is spelt, wrapped or cut in two. A preset carries the notice exactly if its
  evidence names one of the two sets;
- where a number of the two sets may stand without the name of its set: the numbers
  of the three presets whose evidence names one of the two sets are read from the
  module, and none of them stands in a line of a source, of a test or of a document
  outside the four files under the notice together with the name of its field, or,
  where its digits tell it from every other number of the instrument, with the name
  of its preset; a copy that is planted is found. What is beyond such a reading is
  listed at its test, and is held by review;
- which presets carry the notice, the notice, and the file that is shipped with it;
- what a data set says of the notice: one that was made with such presets, one that was
  made with both kinds and one that was made without;
- that the scans of a preset are drawn with the shape of the motion that the preset
  brings, and those of the other presets with the randomiser's.

No test holds the words of the notice. They are one constant of the package, and whoever
changes them changes the constant and the text file: what is held here is that the two
agree, which presets and which data sets the notice names, and that nothing else says
its words again.
"""

import ast
import dataclasses
import functools
import json
import re
import shutil
import subprocess
import unicodedata
from collections.abc import Iterator, Mapping, Sequence
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from octa_helpers import PATTERN, REPOSITORY, SOURCE, as_format, forked_tree
from octa_presets_noncommercial import MARKS
from octa_presets_noncommercial import MOTION_SHAPE as SHAPE_OF_THE_PRESETS
from octa_presets_noncommercial import SET_OF_THE_NOISE, SET_OF_THE_TRITONS
from scipy import stats

from vivarium_eye_vessels.octa import (
    dataset,
    labels,
    presets,
    presets_noncommercial,
    randomise,
)
from vivarium_eye_vessels.retina import interchange

# The digest of every preset (``presets.digest``: SHA-256 of its fields): of six as it was
# before three of them were moved into a module of their own and before a preset could
# have the twenty-five forms that are off in these six, and of the two others as their numbers
# were set. A digest changes with any number or form of its preset: whoever means such a change
# writes the new digest here, and a move of the presets between modules never does.
DIGESTS = {
    "angiovue_3mm": "d10fd18abf2b673f97dc2575e101fef316dd029aa608c1699d3d8b5f6491d39a",
    "angiovue_6mm_hd": "fb9fab47966d1512b4a266f4a8cf0e28597b735a049ba519402d026ca7056928",
    "triton_3mm": "b6e5a2673a6bf8f7828b8ab9ae07cc19ea321926ba3ecc9a19036f9472b8ef28",
    "triton_6mm": "42576c6a52e79320ee59b4850ab6bd54fb50424a4ba6baf909244c32469e71b1",
    "plex_3mm": "4a4b47effd8f9f0b6101778901b75846707735133e09100ba422d296f787e254",
    "plex_6mm": "56754f220d410f66f1e7219b9644398e7638b586b910afa39421251ce5fbc5dd",
    "plex_3mm_matched": "b13714af3c19f4d0f2c7f09bfe594fb57f614095ea80f8d4200ccc78f64f4195",
    "plex_3mm_export": "a48132bd7f15199973970cfff86d372b6c3ee780fd82310489d64ef38eb1e0c8",
}
# The presets that carry the notice, and the others.
UNDER_THE_NOTICE = ("angiovue_3mm", "triton_3mm", "triton_6mm")
THE_OTHERS = (
    "angiovue_6mm_hd",
    "plex_3mm",
    "plex_6mm",
    "plex_3mm_matched",
    "plex_3mm_export",
)
# The module under the notice and its text file, by their places in the package, and
# the two files of the tests of the notice, by their places among the tests.
MODULE = "octa/presets_noncommercial.py"
NOTICE_FILE = "octa/presets_noncommercial_notice.txt"
TESTS_OF_THE_NOTICE = ("test_octa_presets_noncommercial.py", "octa_presets_noncommercial.py")
# Where else in the package the name of one of the two sets may stand, by the file and
# the line: the names by which the README of a data set finds the citation of a real
# set in an entry of evidence. Such a line names a set and holds no number.
ALLOWED = {"octa/dataset.py": ('"UT-FSOCTA",', '"OCTAGON",')}
# How many entries of the evidence of a preset name each of the two sets.
NAMING = {
    "angiovue_3mm": {SET_OF_THE_NOISE: 14},
    "angiovue_6mm_hd": {},
    "triton_3mm": {SET_OF_THE_TRITONS: 36},
    "triton_6mm": {SET_OF_THE_TRITONS: 35},
    "plex_3mm": {},
    "plex_6mm": {},
    "plex_3mm_matched": {},
    "plex_3mm_export": {},
}
# The shape of the motion with which the scans of the presets under the notice are
# drawn stands in the file beside this one (``SHAPE_OF_THE_PRESETS``); this is the
# randomiser's, with which those of four others are.
SHAPE_OF_THE_RANDOMISER = 1.0
# What two of the others bring to the randomiser: the one the spread of its black, V, which
# follows from that black, and the spread of its speckle, its least gain and the shape of its
# motion, which were read on published pictures; the other the spreads with which its scans
# lie as far apart as those on which it was fitted.
ITS_BLACK = presets.PRESETS["plex_3mm_matched"].display.black
BROUGHT_BY_AN_OTHER = {
    "plex_3mm_matched": {
        "black_shift_sd": float(f"{ITS_BLACK / 2.3263479:.3g}"),
        "speckle_sd": 0.233,
        "display_gain_least": 0.85,
        "motion_shape": 3.0,
    },
    "plex_3mm_export": {
        "signal_sd": 0.01,
        "speckle_sd": 0.08,
        "background_sd": 0.03,
        "black_shift_sd": 0.002,
    },
}
# The motion of the scans of four seeds at the rates of the clinic as it was before a
# preset brought its shape, when every scan was drawn with the shape that the three
# presets now bring: their scans are the scans that they were.
THE_MOTION_AS_IT_WAS = {
    0: 0.9499428791378094,
    7: 3.5962520953017028,
    41: 1.1744669297457835,
    2**64 + 5: 2.3672823403656085,
}
# What a text says of terms that do not allow every use, in any spelling.
OF_SUCH_TERMS = r"commercial|by-nc"
# The files of a tree that are not read as text.
NO_TEXT = (".pyc", ".png", ".gif", ".jpg", ".npz", ".npy", ".parquet")


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn."""
    with np.errstate(all="raise"):
        yield


def squeezed(text: str) -> str:
    """A text as its letters and digits alone, in lower case and without accents: by
    this a sentence or a name is found however it is wrapped, quoted, marked up or cut
    in two."""
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKD", text).lower())


def sets_named(text: str) -> list[str]:
    """The sets of the two that a text names, in any spelling."""
    letters = squeezed(text)
    return [name for name, marks in MARKS.items() if re.search(marks, letters)]


def named(text: str) -> list[tuple[int, str, str]]:
    """Where a text names one of the two sets: the number of the line on which the name
    begins, the set, and that line without the blanks around it.

    The text is read as its letters and digits alone, so a name is found with an accent
    or without, with hyphens or without, between quotes that cut it in two, and where a
    line ends inside it."""
    if not sets_named(text):
        return []
    folded = unicodedata.normalize("NFKD", text).lower()
    kept = [(match.start(), match.group()) for match in re.finditer("[a-z0-9]", folded)]
    letters = "".join(letter for _, letter in kept)
    lines = text.split("\n")
    found = set()
    for name, marks in MARKS.items():
        for match in re.finditer(marks, letters):
            number = folded.count("\n", 0, kept[match.start()][0]) + 1
            found.add((number, name, lines[number - 1].strip()))
    return sorted(found)


@functools.lru_cache(maxsize=None)
def named_in_strings(source: str) -> tuple[tuple[int, str, str], ...]:
    """Where a string constant of a Python source names one of the two sets, read as
    the syntax tree joins the pieces in which it is written: the line on which the
    constant begins, the set, and that line. Kept for a source that was read before."""
    lines = source.split("\n")
    try:
        nodes = list(ast.walk(ast.parse(source)))
    except SyntaxError:
        return ()
    found = set()
    for node in nodes:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            for name in sets_named(node.value):
                found.add((node.lineno, name, lines[node.lineno - 1].strip()))
    return tuple(sorted(found))


def named_in(path: Path) -> list[tuple[int, str, str]]:
    """Where a file names one of the two sets (:func:`named`). In a Python source a
    name is also found where a string is written in pieces with something between
    them, a comment or a line break (:func:`named_in_strings`)."""
    text = as_text(path)
    found = set(named(text))
    if path.suffix == ".py":
        found.update(named_in_strings(text))
    return sorted(found)


def sentences_of(notice: str) -> list[str]:
    """The sentences of the notice, cut where a full stop is followed by a capital."""
    return re.split(r"(?<=\.) (?=[A-Z])", notice)


def as_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


# ----------------------------------------------------------------------------
# the presets are the presets that they were
# ----------------------------------------------------------------------------
def test_every_preset_is_the_preset_that_it_was() -> None:
    assert list(presets.PRESETS) == list(DIGESTS)
    for name, record in presets.PRESETS.items():
        assert presets.digest(record) == DIGESTS[name], (
            f"The preset {name!r} is not the preset that it was: a number or a form of it "
            "has changed."
        )
    # the three of the module are made of its numbers, in their places among the others
    assert list(DIGESTS) == sorted(DIGESTS, key=list(presets.PRESETS).index)
    for name in presets_noncommercial.NAMES:
        values = presets_noncommercial.VALUES[name]
        assert list(values) == list(presets_noncommercial.EVIDENCE[name])
        assert presets.EVIDENCE[name] == presets_noncommercial.EVIDENCE[name]
        assert presets.PRESETS[name].name == name == values["name"]
        assert presets.PRESETS[name].field_mm == values["field_mm"]


# ----------------------------------------------------------------------------
# where the two data sets are named
# ----------------------------------------------------------------------------
def names_out_of_place(
    tree: Path,
    under_the_notice: Sequence[str] = (MODULE, NOTICE_FILE),
    in_a_list: Mapping[str, Sequence[str]] = ALLOWED,
) -> list[str]:
    """Where a tree of files names one of the two sets outside the files that stand
    under the notice, but for the lines of a list: the file, the number of the line and
    the line. By default the tree is one of the package, with its module under the
    notice, the text file of that module and the list of this test."""
    found = []
    for path in sorted(tree.rglob("*")):
        place = path.relative_to(tree).as_posix()
        if not path.is_file() or path.suffix in NO_TEXT or place in under_the_notice:
            continue
        for number, _, line in named_in(path):
            if line not in in_a_list.get(place, ()):
                found.append(f"{place}:{number}: {line}")
    return sorted(set(found))


def test_the_two_sets_are_named_under_the_notice_and_in_the_lines_of_a_list_alone() -> None:
    """No file of the package names one of the two sets together with a number that was
    fitted or measured on it, but for the module under the notice and its text file.
    Outside them a name stands in the lines of a list alone, and such a line holds no
    number."""
    assert (SOURCE / MODULE).is_file() and (SOURCE / NOTICE_FILE).is_file()

    out_of_place = names_out_of_place(SOURCE)

    assert not out_of_place, (
        "Files of the package name a data set whose numbers stand under the notice of "
        f"three presets: {out_of_place}. Such a name stands in {MODULE}, with what was "
        "fitted or measured on the set, or in a line of the list of this test, which "
        "holds no number."
    )
    # the module and its text file do name both sets
    for place in (MODULE, NOTICE_FILE):
        assert {name for _, name, _ in named(as_text(SOURCE / place))} == set(MARKS), place
    # and every line of the list stands in its file, names a set and holds no number
    for place, lines in ALLOWED.items():
        in_the_file = [line for _, _, line in named(as_text(SOURCE / place))]
        assert sorted(in_the_file) == sorted(lines), place
        assert not [line for line in lines if re.search(r"\d", line)]


# What is planted in a copy of the package: the file, and lines that name one of the
# two sets, of which the name begins on the last but so many (0: on the last). Each is
# found, whatever the kind of the file and however the name is written: a number beside
# the name, the name in small letters, a record without a name, a number beside a name
# of the list, the author of the paper, a file that is new; the author as the documents
# spell the name, the set with hyphens and without its first letters, a name between
# quotes that cut it in two, a record whose number a line break cuts, the number of a
# record and that of the article alone (where no digit follows it: a number that stands
# among other numbers is not told from a part of a longer one), and a name whose halves
# are joined by the syntax tree alone, with a comment between them.
PLANTED = [
    (
        "octa/randomise.py",
        '_SPREAD = "0.55 of the spread between the 36 pictures of OCTAGON"',
        0,
    ),
    ("octa/presets.py", "# the scale was fitted on the pictures of ut-fsocta", 0),
    ("octa/labels.py", '_DATA = "doi:10.5281/zenodo.24341401"', 0),
    ("octa/dataset.py", '"OCTAGON",  # 36 eyes of 3 mm', 0),
    ("vnv/octa_measures.py", "# the line counts of Diaz et al. 2019", 0),
    ("octa/fitted.json", '{"UT_FSOCTA": {"scale": 0.12}}', 0),
    ("model_specifications/model_spec.yaml", "# noise as in zenodo.6476639", 0),
    ("octa/acquire.py", "# 0.013, the spread of the plateau (D\u00edaz et al. 2019)", 0),
    ("octa/compose.py", "# the scale 0.0381 of UT-FS-OCTA", 0),
    ("octa/motion.py", '_FITTED_ON = "FS-OCTA"', 0),
    ("octa/scene.py", '_FITTED_ON = "OCTA" "GON 0.91"', 0),
    ("octa/surfaces.py", '_RECORD = (\n    "doi:10.5281/zenodo.2434"\n    "1401"\n)', 2),
    ("octa/raster.py", "# 0.12, as in the pictures of the record 6476639", 0),
    ("docs.md", "the article e0212364 has the counts", 0),
    ("octa/labels.py", '_NAME = (\n    "OCTA"  # the first half\n    "GON"\n)', 2),
]


def test_a_name_that_is_planted_in_a_copy_of_the_source_is_found(tmp_path: Path) -> None:
    copy = tmp_path / "vivarium_eye_vessels"
    shutil.copytree(SOURCE, copy, ignore=shutil.ignore_patterns("__pycache__"))
    assert names_out_of_place(copy) == []

    for place, planted, before_the_last in PLANTED:
        path = copy / place
        before = path.read_bytes() if path.is_file() else None
        text = "" if before is None else before.decode("utf-8")
        path.write_text(f"{text}{planted}\n", encoding="utf-8")

        found = names_out_of_place(copy)

        lines = planted.split("\n")
        number = len(text.split("\n")) + len(lines) - 1 - before_the_last
        line = lines[len(lines) - 1 - before_the_last].strip()
        assert found == [f"{place}:{number}: {line}"], (place, planted)
        if before is None:
            path.unlink()
        else:
            path.write_bytes(before)
    assert names_out_of_place(copy) == []
    # where the names may stand, a name more is not out of place
    for place in (MODULE, NOTICE_FILE):
        with (copy / place).open("a", encoding="utf-8") as file:
            file.write("# OCTAGON, 36 eyes; UT-FSOCTA\n")
    assert names_out_of_place(copy) == []
    # the reading does not take a part of a longer number for the number of a record
    for no_name in (
        "0.2434140136 and 164766390 are numbers",
        "digests 9a6476639123 and 024341401",
        "0.0212364 and 0212364.5",
    ):
        assert named(no_name) == [], no_name
    # it does take two words for a name where the end of one and the beginning of the
    # next make it: that is the price of finding a name that is cut in two, and such a
    # line is worded anew
    assert sets_named("the refs: OCTA, gone since") == [SET_OF_THE_TRITONS, SET_OF_THE_NOISE]


def test_no_other_file_of_the_tests_names_one_of_the_two_sets(tmp_path: Path) -> None:
    """The rule holds for the tests as for the package. The numbers of the three presets
    are written down a second time for the tests, and what the tests know of the two
    sets (their names, their marks, their citations) stands beside them: in the file
    whose head is the notice, and in this file. No other file of the tests names one of
    the two sets; a test that needs a name takes it from there."""
    tests = REPOSITORY / "tests"
    assert all((tests / name).is_file() for name in TESTS_OF_THE_NOTICE)

    assert names_out_of_place(tests, TESTS_OF_THE_NOTICE, {}) == []

    # the file beside this one has the notice for its head, by the constant, and holds
    # the three columns of the table of the presets
    import octa_presets_noncommercial as beside

    assert (beside.__doc__ or "").startswith(presets.NOTICE + "\n\n")
    assert squeezed(sentences_of(presets.NOTICE)[0]) not in squeezed(
        as_text(tests / TESTS_OF_THE_NOTICE[1])
    )
    assert beside.NAMES == UNDER_THE_NOTICE == presets.NONCOMMERCIAL
    assert len(beside.SPECIFIED.strip().splitlines()) > 80
    # both sets are named where they may be, and a name that is planted elsewhere among
    # the tests is found
    for name in TESTS_OF_THE_NOTICE:
        assert {of_set for _, of_set, _ in named_in(tests / name)} == set(MARKS), name
    copy = tmp_path / "tests"
    copy.mkdir()
    for name in ("test_octa_presets.py", "octa_helpers.py", *TESTS_OF_THE_NOTICE):
        shutil.copyfile(tests / name, copy / name)
    assert names_out_of_place(copy, TESTS_OF_THE_NOTICE, {}) == []
    with (copy / "test_octa_presets.py").open("a", encoding="utf-8") as file:
        file.write('OCTAGON_DOI = "doi:10.5281/zenodo.24341401"\n')
    with (copy / "octa_helpers.py").open("a", encoding="utf-8") as file:
        file.write("# as in UT-FSOCTA\n")
    found = names_out_of_place(copy, TESTS_OF_THE_NOTICE, {})
    assert [entry.split(":")[0] for entry in found] == [
        "octa_helpers.py",
        "test_octa_presets.py",
    ]


def presets_out_of_place(
    evidence: Mapping[str, Mapping[str, str]], under_the_notice: Sequence[str]
) -> dict[str, str]:
    """The presets that break the rule of the notice, each with what is wrong: one whose
    evidence names one of the two sets and that does not carry the notice, and one that
    carries it and whose evidence names neither."""
    wrong = {}
    for name, entries in evidence.items():
        naming = sum(bool(named(entry)) for entry in entries.values())
        if naming and name not in under_the_notice:
            wrong[name] = f"{naming} entries name one of the two sets, without the notice"
        if not naming and name in under_the_notice:
            wrong[name] = "the notice, and no entry that names one of the two sets"
    return wrong


def test_a_preset_carries_the_notice_exactly_if_its_evidence_names_one_of_the_sets() -> None:
    assert presets_out_of_place(presets.EVIDENCE, presets.NONCOMMERCIAL) == {}
    counted = {}
    for name, entries in presets.EVIDENCE.items():
        of_sets = [of_set for entry in entries.values() for _, of_set, _ in named(entry)]
        counted[name] = {
            of_set: of_sets.count(of_set) for of_set in MARKS if of_set in of_sets
        }
    assert counted == NAMING
    assert [name for name in NAMING if NAMING[name]] == list(presets.NONCOMMERCIAL)

    # the rule finds a preset that is out of place, either way
    borrowed = presets.EVIDENCE["triton_3mm"]["speckle_cv"]
    assert named(borrowed)
    planted = {name: dict(entries) for name, entries in presets.EVIDENCE.items()}
    planted["plex_3mm"]["speckle_cv"] = borrowed
    assert list(presets_out_of_place(planted, presets.NONCOMMERCIAL)) == ["plex_3mm"]
    fewer = ("triton_3mm", "triton_6mm")
    assert list(presets_out_of_place(presets.EVIDENCE, fewer)) == ["angiovue_3mm"]
    more = (*presets.NONCOMMERCIAL, "plex_6mm")
    assert list(presets_out_of_place(presets.EVIDENCE, more)) == ["plex_6mm"]

    # what goes with a preset follows the same rule: the lines of what it does not
    # claim, and its entries for the numbers of the randomiser
    of_the_sets = [holds_for for line, holds_for in presets.NOT_CLAIMED if named(line)]
    assert of_the_sets == [presets.NONCOMMERCIAL] * 2
    assert presets_out_of_place(presets.RANDOMISER_EVIDENCE, presets.NONCOMMERCIAL) == {}
    for name in presets.PRESETS:
        entries = presets.RANDOMISER_EVIDENCE[name]
        if name in presets.NONCOMMERCIAL:
            assert entries == presets_noncommercial.RANDOMISER_EVIDENCE
            assert list(entries) == ["motion_shape", "background_sd", "black_shift_sd"]
            assert all(named(entry) for entry in entries.values())
        else:
            assert list(entries) == list(BROUGHT_BY_AN_OTHER.get(name, {})), name
            assert not any(named(entry) for entry in entries.values())
    # and the randomiser keeps the words of the two entries without the statistic,
    # which stands in the entries that the presets bring
    for place in ("background_sd", "black_shift_sd"):
        kept = randomise.EVIDENCE[place]
        moved = presets_noncommercial.RANDOMISER_EVIDENCE[place]
        assert kept.startswith("A: assumed") and moved.startswith(kept.rstrip("."))
        assert not re.search(r"\d", kept) and re.search(r"0\.55 and 0\.60", moved)
        assert not named(kept)


def test_a_real_set_is_cited_in_one_way_by_the_presets_of_both_modules() -> None:
    """The module under the notice imports nothing, so it names the real sets behind
    its numbers by itself, as the module of the other presets does. Wherever an
    entry of evidence, a line of what a preset does not claim or an entry of the
    randomiser cites a set, the citation is the one of every other place."""
    entries = [
        entry
        for held in (presets.EVIDENCE, presets.RANDOMISER_EVIDENCE)
        for places in held.values()
        for entry in places.values()
    ]
    entries += [line for line, _ in presets.NOT_CLAIMED]
    entries += list(randomise.EVIDENCE.values())
    sets = (
        "ROSE-1",
        "AROMA",
        "OCTAGON",
        "UT-FSOCTA",
        "the Edmond controls",
        "a raw OCT volume of one research system",
        "the pictures of Sacconi et al. 2020, Singer et al. 2020, Terheyden et al. 2020, "
        "Kawai et al. 2021 and Zheng et al. 2026",
    )
    cited: dict[str, set[str]] = {name: set() for name in sets}
    for entry in entries:
        for name, citation in re.findall(
            rf"({'|'.join(sets)}) (\([^()]*doi:[^()]*\))", entry
        ):
            cited[name].add(citation)

    assert sum("doi:" in entry for entry in entries) > 200
    assert {name: len(citations) for name, citations in cited.items()} == dict.fromkeys(
        sets, 1
    )
    # the three presets of the module name five of them, the others five as well
    for names, of_the_sets in (
        (
            UNDER_THE_NOTICE,
            ["ROSE-1", "OCTAGON", "UT-FSOCTA", "the Edmond controls", sets[5]],
        ),
        (THE_OTHERS, ["ROSE-1", "AROMA", "the Edmond controls", *sets[5:]]),
    ):
        text = " ".join(entry for name in names for entry in presets.EVIDENCE[name].values())
        assert [name for name in sets if f"{name} (" in text] == of_the_sets


# ----------------------------------------------------------------------------
# where a number of the three presets stands
# ----------------------------------------------------------------------------
# A number as a text writes it: 0.37, .37, 3.7e-1, 37 % or 37th; no part of a name, of a
# longer number or of a version.
A_NUMBER = re.compile(
    r"(?<![A-Za-z0-9_.])(\d+\.\d+|\.\d+|\d+)(?:[eE]([-+]?\d+))?"
    r"(?:(?=(?:st|nd|rd|th)\b)|(?![A-Za-z0-9_]|\.\d))"
)
# How far from a number the words of its field may stand in a sentence, in characters.
NEAR = 200
# The documents of the repository: what is read by sentences as well as by lines.
DOCUMENTS = (".md", ".rst")
# The places of a preset that are its scan pattern, which the papers on the devices and
# the makers' documents give: a document shows them for every preset.
SCAN_PATTERN = (
    "field_mm",
    "a_scans",
    "b_scans",
    "export_pixels",
    "volumes",
    "repeats",
    "interscan_ms",
    "beam_fwhm_um",
)


@dataclasses.dataclass(frozen=True)
class Held:
    """A number that the module under the notice holds on the evidence of one of the
    two sets: the preset, the place in it, the number without its sign, whether it is
    the number as it stands or a rounding of it, whether one of the other presets
    holds the same number at the same place, and whether the rest of the instrument
    holds it anywhere (the other presets, the randomiser, the label policies)."""

    name: str
    place: str
    number: float
    rounding: bool
    of_another_at_its_place: bool
    of_another: bool


def numbers_in(value: object) -> list[float]:
    """The numbers that a value of a preset holds, without their signs: of a number,
    of a pair, of the bound of a slab, of a record. A word and a truth value hold
    none."""
    if value is None or isinstance(value, (bool, str)):
        return []
    if isinstance(value, (int, float)):
        return [abs(float(value))]
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return numbers_in(dataclasses.asdict(value))
    if isinstance(value, Mapping):
        return [number for part in value.values() for number in numbers_in(part)]
    if isinstance(value, (tuple, list)):
        return [number for part in value for number in numbers_in(part)]
    return []


def at(record: object, place: str) -> object:
    """What a preset holds at a place, None where it has no such place."""
    value = record
    for step in place.split("."):
        if isinstance(value, Mapping):
            value = value.get(step)
        elif isinstance(value, (tuple, list)):
            value = value[int(step)]
        else:
            value = getattr(value, step, None)
        if value is None:
            return None
    return value


def digits_of(number: float) -> int:
    """The significant digits of a number: 3 of 0.0381, 2 of 99, 1 of 0.3."""
    return len(Decimal(repr(number)).normalize().as_tuple().digits)


def roundings(number: float) -> list[float]:
    """A number of three digits or more rounded to fewer, down to two, by either rule
    for a five."""
    digits = Decimal(repr(number)).normalize()
    found = set()
    for kept in range(2, digits_of(number)):
        step = Decimal(1).scaleb(digits.adjusted() - kept + 1)
        for rule in (ROUND_HALF_EVEN, ROUND_HALF_UP):
            found.add(float(digits.quantize(step, rounding=rule)))
    return sorted(found - {number})


def same(value: float, number: float) -> bool:
    return abs(value - number) <= 1e-9 * max(1.0, number)


@functools.lru_cache(maxsize=None)
def numbers_of_the_sets() -> tuple[Held, ...]:
    """Every number of the module whose entry of evidence names one of the two sets,
    read from the module: those of the three presets, each under its preset and its
    place, and the number that they bring to the randomiser, under each of the three.
    A nought and a one are no numbers that a search can hold, and stand in every
    file."""
    module = presets_noncommercial
    found = []
    for name in module.NAMES:
        for place, value in module.VALUES[name].items():
            if sets_named(module.EVIDENCE[name][place]):
                found += [(name, place, number) for number in numbers_in(value)]
    for place, value in module.RANDOMISER.items():
        if sets_named(module.RANDOMISER_EVIDENCE[place]):
            found += [(name, place, float(value)) for name in module.NAMES]

    others = [presets.PRESETS[name] for name in THE_OTHERS]
    elsewhere = numbers_in([*others, dict(randomise.PARAMS), dict(labels.POLICIES)])

    def at_its_place(place: str, number: float) -> bool:
        if place in randomise.PARAMS:
            return same(float(randomise.PARAMS[place]), number)
        # the two zones of the noise have the same fields, and a search reads the name
        # of a field, not the zone before it
        inner, outer = (re.sub(r"^noise\.[01]\.", f"noise.{of}.", place) for of in (0, 1))
        return any(
            same(held, number)
            for other in others
            for one in {inner, outer}
            for held in numbers_in(at(other, one))
        )

    held = []
    for name, place, number in found:
        for form in (number, *roundings(number)):
            if form in (0.0, 1.0):
                continue
            held.append(
                Held(
                    name,
                    place,
                    form,
                    form != number,
                    at_its_place(place, form) or at_its_place(place, number),
                    any(same(other, form) for other in elsewhere)
                    or any(same(other, number) for other in elsewhere),
                )
            )
    return tuple(dict.fromkeys(held))


def numbers_written(text: str) -> list[tuple[float, int, int]]:
    """The numbers that a text writes: each with where it stands and how many
    significant digits it is written with, and a number in per cent also as the share
    that it is."""
    found = []
    for match in A_NUMBER.finditer(text):
        value = float(match.group(1) + "e" + (match.group(2) or "0"))
        digits = len(match.group(1).replace(".", "").lstrip("0")) or 1
        found.append((value, match.start(), digits))
        if re.match(r"\s?%", text[match.end() :]):
            found.append((value / 100.0, match.start(), digits))
    return found


def names(name: str, text: str) -> bool:
    """Whether a text names a preset under the notice: by its name, and a preset of
    the Triton also by the word for its device, in any case."""
    return name in text or (name.startswith("triton") and "triton" in text.lower())


def says_the_field(place: str, text: str, where: int, in_words: bool) -> bool:
    """Whether a text says the field of a place beside a number of it: by its name as
    the code writes it, in small letters or in capitals, alone or as a part of a longer
    name whose parts underscores join (``_TRITON_SMOOTH_PX``); or, where that is asked,
    by all the words of that name near the number (the raise of a share, the shape of
    the motion)."""
    field = place.split(".")[-1]
    if re.search(rf"(?<![A-Za-z0-9]){re.escape(field)}(?![A-Za-z0-9])", text, re.I):
        return True
    words = field.split("_")
    if not in_words or len(words) < 2:
        return False
    near = text[max(where - NEAR, 0) : where + NEAR]
    return all(
        re.search(rf"(?<![A-Za-z0-9_]){re.escape(word)}s?(?![A-Za-z0-9_])", near, re.I)
        for word in words
    )


def copies_in(text: str) -> list[str]:
    """The numbers of the sets that a line or a sentence holds as a copy, each with its
    preset and its place.

    A number is a copy where it stands with the name of its field, as the code writes
    it, in any case and also inside a longer name, or in its words; and, where it is
    told from every other number of the instrument by its digits (it is not whole, has
    two digits or more, and nothing else of the instrument holds it), also where it
    stands with the name of its preset alone. A
    whole number stands in many places as another thing: the words of its field count
    for it only beside the name of its preset. A number that one of the other presets
    holds at the same place, or at the same field of the other zone of its noise, is
    that preset's as well: it is a copy where the name of a preset under the notice and
    the name of the field both stand with it. So is a rounding, unless it is still told
    apart by its digits."""
    of_the_sets = numbers_of_the_sets()
    looked_for = {round(held.number, 9) for held in of_the_sets}
    written = [one for one in numbers_written(text) if round(one[0], 9) in looked_for]
    found = []
    for held in of_the_sets if written else ():
        for value, where, digits in written:
            if not same(value, held.number) or (held.rounding and digits < 2):
                continue
            whole = held.number == int(held.number)
            named = names(held.name, text)
            worded = says_the_field(held.place, text, where, named or not whole)
            told_apart = not (whole or held.of_another) and digits_of(held.number) >= 2
            if held.of_another_at_its_place or (held.rounding and not told_apart):
                copy = named and worded
            else:
                copy = worded or (named and told_apart)
            if copy:
                found.append(f"{held.number:g} ({held.place} of {held.name})")
    return sorted(set(found))


def sentences_of_a_document(text: str) -> list[tuple[int, str]]:
    """The sentences of a document, each as one line with the number of the line on
    which it begins: a sentence that runs over several lines is read as one, and so is
    a row of a table."""
    found = []
    block: list[tuple[int, str]] = []
    for number, line in enumerate([*text.split("\n"), ""], start=1):
        if line.strip() and not line.lstrip().startswith("|"):
            block.append((number, line.strip()))
            continue
        if line.strip():
            found.append((number, line.strip()))
        starts, joined = [], ""
        for first, part in block:
            starts.append((len(joined), first))
            joined += part + " "
        begin = 0
        for match in [*re.finditer(r"(?<=[.?!])\s+(?=[A-Z`*\[(])", joined), None]:
            end = len(joined) if match is None else match.start()
            if joined[begin:end].strip():
                first = max(line for offset, line in starts if offset <= begin)
                found.append((first, joined[begin:end].strip()))
            begin = end if match is None else match.end()
        block = []
    return found


def presets_named(node: ast.AST, known: Mapping[str, str]) -> str | None:
    """The preset under the notice that an expression of a test is a part of: an entry
    of ``PRESETS`` by its name, what a call makes that is given such a name or such a
    preset first, a name that was bound to one, and any field or entry of these."""
    while True:
        if isinstance(node, ast.Name):
            return known.get(node.id)
        if isinstance(node, ast.Constant):
            return node.value if node.value in UNDER_THE_NOTICE else None
        if isinstance(node, ast.Subscript):
            base = getattr(node.value, "id", getattr(node.value, "attr", None))
            if base == "PRESETS" and isinstance(node.slice, ast.Constant):
                return node.slice.value if node.slice.value in UNDER_THE_NOTICE else None
            node = node.value
        elif isinstance(node, ast.Attribute):
            node = node.value
        elif isinstance(node, ast.Call) and (node.args or node.keywords):
            by_word = [keyword.value for keyword in node.keywords if keyword.arg == "name"]
            node = node.args[0] if node.args else (by_word[0] if by_word else ast.Pass())
        else:
            return None


def literals_of(node: ast.AST) -> list[float]:
    """The numbers that an expression writes out, without their signs."""
    return [
        abs(float(part.value))
        for part in ast.walk(node)
        if isinstance(part, ast.Constant)
        and isinstance(part.value, (int, float))
        and not isinstance(part.value, bool)
    ]


def pinned_in(source: str) -> list[tuple[int, str]]:
    """Where a Python source holds a preset under the notice to a number of the sets
    that it writes out, by its syntax tree: an entry of a dict under the name of the
    preset, and a comparison of a field of the preset with the number. The line on
    which each begins, and the number with its preset."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    of_a_preset: dict[str, list[float]] = {name: [] for name in UNDER_THE_NOTICE}
    for held in numbers_of_the_sets():
        if not held.rounding:
            of_a_preset[held.name].append(held.number)

    def bound(scope: ast.AST, known: dict[str, str]) -> dict[str, str]:
        known = dict(known)
        for _ in range(2):
            for node in ast.walk(scope):
                if not isinstance(node, ast.Assign):
                    continue
                for target in node.targets:
                    pairs = [(target, node.value)]
                    if isinstance(target, ast.Tuple) and isinstance(node.value, ast.Tuple):
                        pairs = list(zip(target.elts, node.value.elts))
                    for one, value in pairs:
                        of = presets_named(value, known)
                        if (
                            isinstance(one, ast.Name)
                            and of
                            and not isinstance(value, ast.Constant)
                        ):
                            known[one.id] = of
        return known

    def copies(of: str, node: ast.AST) -> list[str]:
        return [
            f"{number:g} (of {of})"
            for number in literals_of(node)
            if any(same(number, held) for held in of_a_preset[of])
        ]

    found = []
    at_the_top = bound(
        ast.Module(body=[n for n in tree.body if isinstance(n, ast.Assign)], type_ignores=[]),
        {},
    )
    scopes = [tree, *(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef))]
    for scope in scopes:
        known = at_the_top if scope is tree else bound(scope, at_the_top)
        for node in ast.walk(scope):
            if isinstance(node, ast.Dict):
                for key, value in zip(node.keys, node.values):
                    if isinstance(key, ast.Constant) and key.value in UNDER_THE_NOTICE:
                        found += [(key.lineno, copy) for copy in copies(key.value, value)]
            elif isinstance(node, ast.Compare):
                operands = [node.left, *node.comparators]
                parts = [
                    part
                    for operand in operands
                    for part in (
                        operand.elts if isinstance(operand, ast.Tuple) else [operand]
                    )
                ]
                fields = {
                    presets_named(part, known)
                    for part in parts
                    if isinstance(part, (ast.Attribute, ast.Subscript))
                }
                for of in sorted(fields - {None}):
                    found += [(node.lineno, copy) for copy in copies(of, node)]
    return sorted(set(found))


def texts_of_the_repository() -> tuple[dict[str, str], bool]:
    """Every file of the repository that is read as text, by its place, but for the
    four that stand under the notice: the module and its text file, and the two files
    of the tests of the notice. And whether git answers for the tree: a tree that was
    unpacked from an archive may have left some of its documents out."""
    under = [f"src/vivarium_eye_vessels/{place}" for place in (MODULE, NOTICE_FILE)]
    under += [f"tests/{name}" for name in TESTS_OF_THE_NOTICE]
    files, by_git = files_of_the_repository()
    texts = {path.relative_to(REPOSITORY).as_posix(): path for path in files}
    return {
        place: as_text(path) for place, path in texts.items() if place not in under
    }, by_git


def numbers_out_of_place(texts: Mapping[str, str]) -> list[str]:
    """Where texts hold a number of the sets as a copy: the file, the line, the number
    with its preset and its place, and the line. A file is read by its lines, a
    document by its sentences as well, and a Python source by its syntax tree as
    well."""
    found = []
    for place, text in texts.items():
        units = list(enumerate(text.split("\n"), start=1))
        if place.endswith(DOCUMENTS):
            units += sentences_of_a_document(text)
        for number, unit in units:
            for copy in copies_in(unit):
                found.append(f"{place}:{number}: {copy}: {unit.strip()[:120]}")
        if place.endswith(".py"):
            lines = text.split("\n")
            for number, copy in pinned_in(text):
                found.append(f"{place}:{number}: {copy}: {lines[number - 1].strip()[:120]}")
    return sorted(set(found))


def test_no_number_of_the_two_sets_stands_outside_the_files_under_the_notice() -> None:
    """The rule of the names, for the numbers. The numbers of the three presets whose
    evidence names one of the two sets, and the number that the presets bring to the
    randomiser, are read from the module. None of them stands in a source of the
    package outside the module, in a file of the tests outside the two of the notice
    or in a document of the repository, written in any way (0.37, .37, 3.7e-1, 37 %,
    with or without its sign), together with the name of its field or, where its digits
    tell it from every other number of the instrument, with the name of its preset; and
    no test holds one of the three presets to such a number that it writes out, in a
    table by the names of the presets or in a comparison. A test that needs such a
    number takes it from the file beside this one, or reads the preset.

    Beyond this reading, and held by review: a bare number that stands far from the
    name of its preset and of its field; a nought and a one; a number in words; a
    number that follows from one of these (a sum, a product, a power, the unit V of a
    preset, what a planted number gives in a plan); a rounding to one digit; a number
    of one digit, a whole number or a number that one of the other presets holds at
    the same place (of the noise, in either zone), where it stands beside the name of
    its preset and its field is
    said in other words than those of its name (so many per cent of the events with a
    bright line, the speckle of a preset); a field whose name is written as the code
    does not write it, without its underscores or shortened; a number whose preset and
    whose field are named in another line or sentence than it stands in, as on the
    line before it in a source or in the head of a table; a preset that reaches a
    test through a helper that names it, where the test compares no field of it; a
    preset that is named otherwise than its name is written (``angiovue_3mm`` in
    capitals, or said by its device and its field; a Triton is read by its word in any
    case); a number with its unit or a letter written against it; and a number with a
    decimal comma. The
    numbers of the three presets that rest on no data set, or on ROSE-1 alone, are not
    numbers of the two sets, and this reading does not look for them: that none is
    written out as a value of its preset is held by review. What the tests and the
    documents do write out of the three presets is their scan pattern, which the
    papers on the devices give, with what follows from it, the rules of their slabs,
    which a preset without a notice has as well, noughts, how many entries of evidence
    they have of a kind, and what was measured on pictures that were rendered with
    them."""
    held = numbers_of_the_sets()
    # the numbers are those of the module: of every preset of it, on both sets
    assert {one.name for one in held} == set(UNDER_THE_NOTICE)
    assert len({(one.place, one.number) for one in held if not one.rounding}) > 40
    assert not [one for one in held if one.place in SCAN_PATTERN]
    named = {
        of_set
        for name in UNDER_THE_NOTICE
        for one in held
        if one.name == name and one.place in presets_noncommercial.EVIDENCE[name]
        for of_set in sets_named(presets_noncommercial.EVIDENCE[name][one.place])
    }
    assert named == set(MARKS)
    shape = presets_noncommercial.RANDOMISER["motion_shape"]
    assert [one.number for one in held if one.place == "motion_shape"] == [shape] * 3

    texts, by_git = texts_of_the_repository()
    assert {"README.rst", "src/vivarium_eye_vessels/octa/presets.py"} <= set(texts)
    assert "tests/test_octa_presets.py" in texts and len(texts) > 60
    if by_git:
        # a checkout has its documents: those under docs/, and those at its top, a
        # Markdown file among them
        assert {"CHANGELOG.rst", "docs/model.md", "docs/validation.md"} <= set(texts)
        assert [place for place in texts if "/" not in place and place.endswith(".md")]
    assert not [place for place in texts if place.endswith((MODULE, NOTICE_FILE))]
    assert not [place for place in texts if place.split("/")[-1] in TESTS_OF_THE_NOTICE]

    out_of_place = numbers_out_of_place(texts)

    assert not out_of_place, (
        "Numbers that rest on a data set under the notice of three presets stand outside "
        f"{MODULE} and the two files of the tests of the notice:\n" + "\n".join(out_of_place)
    )
    # the module itself holds every one of them beside the name of its field
    module = as_text(SOURCE / MODULE)
    assert len(copies_in(" ".join(module.split()))) > 40


# Copies that are planted, one at a time, at the end of a file of the repository: a
# table of a test by the names of the presets, a comparison of a test through a name
# that was bound to a preset, a row of the table of the presets and a sentence of the
# description of the instrument, the shape of the motion in the Markdown file at the top
# of the repository and in the list of changes, a constant and a comment of a source, a
# number in per cent and one with an exponent, two rounded forms, and two constants in
# capitals whose names hold the name of the field. Each is found, on the lines on which
# it is planted.
AT_THE_TOP = "the Markdown file at the top"
PLANTED_NUMBERS = [
    ("tests/test_octa_motion.py", 'EVENT_RATE = {"triton_3mm": 1.0, "triton_6mm": 1.4}'),
    ("tests/test_octa_randomise.py", 'SHAPES = {\n    "angiovue_3mm": 1.5,\n}'),
    (
        "tests/test_octa_presets.py",
        'T3 = PRESETS["triton_3mm"]\nassert T3.speckle_cv == 0.30',
    ),
    ("tests/test_octa_acquire.py", "assert (of.raise_share, of.raise_mean) == (0.3, 0.02)"),
    ("docs/model.md", "| `overlap_b` | 0.32 | 0.41 | 0.50 | 0.52 | 0.55 | 0.33 |"),
    (
        "docs/model.md",
        "The Triton presets raise a share of all B-scans a little (0.3 and 0.8 of them, by"
        "\nan exponential number of mean 0.02), which the other presets do not.",
    ),
    (
        "docs/model.md",
        "The Triton presets set their white for every picture: the 99th percentile of the"
        "\nsuperficial picture is shown at grey 240.",
    ),
    (AT_THE_TOP, "the fitted shape of the motion (`motion_shape` 1.5, which they bring)"),
    ("CHANGELOG.rst", "     and the three presets bring the motion shape 1.5 with which"),
    ("src/vivarium_eye_vessels/octa/motion.py", "_RAISED = 0.8  # raise_share at 6 mm"),
    (
        "src/vivarium_eye_vessels/octa/compose.py",
        "# the inner zone of angiovue_3mm has 1.91 cells at the least",
    ),
    ("src/vivarium_eye_vessels/octa/acquire.py", "# on a Triton 68 % of a cell: 6.8e-1"),
    ("docs/validation.md", "The inner noise of `triton_6mm` has a scale of about 0.060 V."),
    ("README.rst", "``angiovue_3mm`` has about 1.9 cells in the pit and 5.9 below it."),
    ("src/vivarium_eye_vessels/octa/acquire.py", "_TRITON_SMOOTH_PX = 0.55"),
    ("tests/test_octa_motion.py", "RAISE_SHARE_OF_TRITON_6MM = 0.8"),
]


def test_a_number_that_is_planted_in_a_copy_of_a_file_is_found() -> None:
    texts, _ = texts_of_the_repository()
    at_the_top = sorted(name for name in texts if "/" not in name and name.endswith(".md"))
    for place, planted in PLANTED_NUMBERS:
        if place == AT_THE_TOP:
            place = at_the_top[0] if at_the_top else "notes.md"
        # a document that an archive of the sources left out is read as an empty one
        text = texts.get(place, "")
        first = len(text.split("\n")) + 1

        found = numbers_out_of_place({place: f"{text}\n{planted}\n"})

        assert found, (place, planted)
        lines = {int(entry.split(":")[1]) for entry in found}
        assert lines <= set(range(first, first + len(planted.split("\n")))), (place, found)
    # what the reading does not take for a copy: a number of one of the other presets
    # beside its field, a number of the three beside another field or another
    # preset, a part of a longer number, a number without the name of its preset and
    # of its field, which is beyond it, and a number beside a word that only holds the
    # letters of the name of its field
    for no_copy in (
        "speckle_cv=0.30,  # the speckle of plex_3mm",
        '"plex_6mm": 0.9, "angiovue_6mm_hd": 0.45,',
        "draw(PRESETS['triton_3mm'], 7, amount=0.5)",
        "raise_share=0.4, raise_mean=0.015",
        "the 99th percentile of the grey of a picture is its white",
        "0.0621 and 10.68 are numbers, and triton_3mm is a name",
        "law([(laplace, 1.91)])[2]",
        "a picture that is upscaled by 0.062",
        "the Topcon software cuts 9 um above, unlike triton_3mm",
    ):
        assert copies_in(no_copy) == [], no_copy
        assert pinned_in(no_copy) == [], no_copy


# ----------------------------------------------------------------------------
# which presets carry the notice, the notice, and the file that is shipped
# ----------------------------------------------------------------------------
def test_three_presets_carry_the_notice_and_the_package_says_which() -> None:
    assert presets.NONCOMMERCIAL == UNDER_THE_NOTICE and type(presets.NONCOMMERCIAL) is tuple
    # in the order of the presets, and the three of the module
    in_order = [name for name in presets.PRESETS if name in presets.NONCOMMERCIAL]
    assert in_order == list(presets.NONCOMMERCIAL) == list(presets_noncommercial.NAMES)
    assert [name for name in presets.PRESETS if name not in in_order] == list(THE_OTHERS)

    # the notice is one constant, which the presets hand on
    notice = presets.NOTICE
    assert notice is presets_noncommercial.NOTICE and type(notice) is str
    assert notice == " ".join(notice.split()) and notice.endswith(".")
    assert " ".join(sentences_of(notice)) == notice and len(sentences_of(notice)) >= 4
    # it names the presets that carry it and no other preset
    assert [name for name in presets.PRESETS if name in notice] == list(UNDER_THE_NOTICE)
    # and both sets, each record as the evidence of those presets cites it
    assert {of_set for _, of_set, _ in named(notice)} == set(MARKS)
    records = re.findall(r"doi:[^\s;,)]+", notice)
    evidence = " ".join(
        entry for name in UNDER_THE_NOTICE for entry in presets.EVIDENCE[name].values()
    )
    assert len(records) == len(set(records)) == 4
    assert all(record in evidence for record in records)


def test_terms_gives_the_notice_of_a_preset_and_none_for_a_preset_without() -> None:
    for name in UNDER_THE_NOTICE:
        assert presets.terms(name) is presets.NOTICE
    for name in THE_OTHERS:
        assert presets.terms(name) is None
    # a preset that was made of one has its name, and with the name its notice
    assert presets.terms(presets.preset("triton_3mm", field_mm=2.0).name) is presets.NOTICE
    assert presets.terms(presets.preset("plex_3mm", field_mm=2.0).name) is None
    # a name that the presets do not have is refused as `preset` refuses it
    unknown: list[object] = ["triton", "TRITON_3MM", "", "plex_3mm ", None, 3]
    unknown += [("triton_3mm",), ["triton_3mm"], presets.PRESETS["triton_3mm"]]
    for name in unknown:
        said = "Unknown preset" if isinstance(name, str) else "A preset is named by a text"
        with pytest.raises(ValueError, match=said) as of_terms:
            presets.terms(name)  # type: ignore[arg-type]
        with pytest.raises(ValueError, match=said) as of_preset:
            presets.preset(name)  # type: ignore[arg-type]
        assert str(of_terms.value) == str(of_preset.value)
        assert all(repr(known) in str(of_terms.value) for known in presets.PRESETS)
        # a record in the place of its name is named by its kind, not written out
        assert len(str(of_terms.value)) < 260


def test_the_notice_stands_at_the_head_of_its_module_and_in_the_file_beside_it() -> None:
    module = Path(presets_noncommercial.__file__)
    shipped = module.with_name(Path(NOTICE_FILE).name)
    assert module.name == Path(MODULE).name and shipped.is_file()

    # the file that is shipped holds the words of the constant, and nothing else
    text = shipped.read_text(encoding="utf-8")
    assert " ".join(text.split()) == presets.NOTICE
    assert text.endswith(".\n") and max(len(line) for line in text.splitlines()) <= 88

    # the first lines of the module are the notice: its first statement is the
    # constant, and the text of the module begins with it
    source = module.read_text(encoding="utf-8")
    first = ast.parse(source).body[0]
    assert isinstance(first, ast.Assign) and first.lineno == 1
    assert [getattr(target, "id", None) for target in first.targets] == ["NOTICE"]
    assert ast.literal_eval(first.value) == presets.NOTICE
    told = presets_noncommercial.__doc__ or ""
    assert told.startswith(presets.NOTICE + "\n\n")
    # beyond it the head says what the module holds, and neither it nor a comment of
    # the module adds a word on terms: every such word is a word of the constant
    beyond = re.sub(r":mod:`[^`]*`|``[^`]*``", "", told[len(presets.NOTICE) :])
    comments = [line.strip() for line in source.splitlines() if line.strip().startswith("#")]
    assert len(beyond.split()) > 80 and len(comments) > 10
    on_terms = rf"{OF_SUCH_TERMS}|licen[cs]|\bterms\b|\bBSD\b|permi[st]|copyright"
    assert re.search(on_terms, presets.NOTICE, re.IGNORECASE)
    assert not re.search(on_terms, beyond, re.IGNORECASE)
    assert not [line for line in comments if re.search(on_terms, line, re.IGNORECASE)]
    # the module is numbers and text: it imports nothing of the package and reads no file
    imported = [node for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Import)]
    imported_from = [
        node.module
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.ImportFrom)
    ]
    assert not imported and imported_from == ["typing"]
    assert "open(" not in source and "read_text" not in source


def files_of_the_repository() -> tuple[list[Path], bool]:
    """The files of the checkout that are read as text, and whether git answers for the
    tree: what git tracks or would take up, or, in a tree that was unpacked from an
    archive, the files at its top and what lies under its sources, its tests and its
    documents."""
    listing = ["git", "-C", str(REPOSITORY), "ls-files", "-z", "--cached", "--others"]
    try:
        listed = subprocess.run(
            [*listing, "--exclude-standard"], capture_output=True, check=True, timeout=120
        ).stdout.decode()
        paths, by_git = [REPOSITORY / name for name in listed.split("\0") if name], True
    except (OSError, subprocess.SubprocessError):
        paths, by_git = [path for path in REPOSITORY.iterdir() if path.is_file()], False
        for folder in ("src", "tests", "docs"):
            paths += list((REPOSITORY / folder).rglob("*"))
    texts = [path for path in paths if path.is_file() and path.suffix not in NO_TEXT]
    return sorted(texts), by_git


def test_no_other_file_says_the_words_of_the_notice_again() -> None:
    """The notice is one constant, and the text file beside its module holds the same
    words. No other file of the package says a sentence of it again, and what it says
    of the licence of the file stands in no other source, test or document of the
    repository: a change of the notice is a change of the constant and of the text
    file."""
    sentences = sentences_of(presets.NOTICE)
    its_own = (SOURCE / MODULE, SOURCE / NOTICE_FILE)
    # each of the two holds every sentence once
    for path in its_own:
        held = squeezed(as_text(path))
        assert [held.count(squeezed(sentence)) for sentence in sentences] == [1] * len(
            sentences
        ), path.name

    of_the_package = {
        path.relative_to(SOURCE).as_posix(): squeezed(as_text(path))
        for path in sorted(SOURCE.rglob("*"))
        if path.is_file() and path.suffix not in NO_TEXT and path not in its_own
    }
    assert len(of_the_package) > 30
    again = [
        f"{place}: {sentence}"
        for place, held in of_the_package.items()
        for sentence in sentences
        if squeezed(sentence) in held
    ]
    assert not again, f"Files of the package say words of the notice again: {again}."

    on_the_licence = [s for s in sentences if re.search(r"licen[cs]e", s, re.IGNORECASE)]
    files, by_git = files_of_the_repository()
    of_the_repository = {
        path.relative_to(REPOSITORY).as_posix(): squeezed(as_text(path))
        for path in files
        if path not in its_own
    }
    assert {"README.rst", "setup.py", "tests/test_packaging.py"} <= set(of_the_repository)
    if by_git:
        # a checkout has its documents, of which a source distribution leaves some out:
        # those at its top, a Markdown file among them, and those under docs/
        at_the_top = [place for place in of_the_repository if "/" not in place]
        assert "CHANGELOG.rst" in at_the_top
        assert [place for place in at_the_top if place.endswith(".md")]
        assert sum(place.startswith("docs/") for place in of_the_repository) >= 2
    assert len(of_the_repository) > 60
    again = [
        f"{place}: {sentence}"
        for place, held in of_the_repository.items()
        for sentence in on_the_licence
        if squeezed(sentence) in held
    ]
    assert not again, (
        "What the notice says of the licence of its file stands in the constant "
        f"presets.NOTICE and in its text file alone; it is said again in {again}."
    )
    # the reading finds a sentence however a file holds it
    wrapped = "> *" + "*\n> *".join(sentences[0].split()) + '*"\n'
    assert squeezed(sentences[0]) in squeezed(wrapped)


# ----------------------------------------------------------------------------
# what a data set says of the notice
# ----------------------------------------------------------------------------
# The data sets of these tests, each of one eye on the small pattern: the presets of
# each, and its scans of a scene.
DATA_SETS = {
    "under": (("triton_3mm", "triton_6mm"), 2),
    "both": (("angiovue_3mm", "plex_6mm"), 1),
    "without": (THE_OTHERS, 1),
}


def a_data_set(
    out: Path, given: Path, names: Sequence[str], scans: int, **more: dict
) -> Path:
    """A data set of one eye in ``out``, made of the network of a directory with some
    presets on the small pattern."""
    params = {"presets": {name: dict(PATTERN) for name in names}, **more}
    with np.errstate(all="raise"):
        dataset.write_dataset(
            out,
            [3],
            list(names),
            ["fovea"],
            scans_per_scene=scans,
            networks=given,
            params=params,
        )
    return out


@pytest.fixture(scope="module")
def networks(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A directory with the network of one eye, a tree, in the field about its fovea."""
    directory = tmp_path_factory.mktemp("networks")
    interchange.save(directory / "e00003_ffovea", *as_format(forked_tree()))
    return directory


@pytest.fixture(scope="module")
def data_sets(tmp_path_factory: pytest.TempPathFactory, networks: Path) -> dict[str, Path]:
    """Three data sets: one made with two presets that carry the notice, one with a
    preset of each kind, and one with four of the presets that carry none."""
    root = tmp_path_factory.mktemp("data_sets")
    return {
        key: a_data_set(root / key, networks, names, scans)
        for key, (names, scans) in DATA_SETS.items()
    }


def section(readme: str, heading: str) -> str:
    """The text of one section of a README, without its heading; empty where the README
    has no such section."""
    found = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
    return found.group(1) if found else ""


def as_one_line(text: str) -> str:
    return " ".join(text.split())


def quoted(text: str) -> str:
    """What a document quotes, as one line: its lines that begin with the mark of a
    quotation, without the mark."""
    return " ".join(line[2:] for line in text.splitlines() if line.startswith("> "))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "key, said",
    [
        (
            "under",
            "Every scan of this data set (4) was rendered with a preset that carries a "
            "notice of its own: `triton_3mm` (2 scans) and `triton_6mm` (2 scans).",
        ),
        (
            "both",
            "1 of the 2 scans of this data set was rendered with a preset that carries a "
            "notice of its own: `angiovue_3mm` (1 scan).",
        ),
    ],
)
def test_a_data_set_of_a_preset_under_the_notice_holds_the_notice(
    data_sets: dict[str, Path], key: str, said: str
) -> None:
    """The README holds the notice, names the presets that carry it and counts the
    scans that each rendered; ``dataset.json`` holds their names and the notice."""
    out = data_sets[key]
    under = [name for name in DATA_SETS[key][0] if name in UNDER_THE_NOTICE]
    readme = (out / "README.md").read_text(encoding="utf-8")

    # the section stands first, before what the pictures are
    headings = re.findall(r"^## (.*)$", readme, re.M)
    assert headings[:2] == ["Notice", "What the pictures are"]
    of_the_notice = section(readme, "Notice")
    assert as_one_line(of_the_notice).startswith(said)
    # the notice in its words, once, and no word of it elsewhere in the README
    assert quoted(of_the_notice) == presets.NOTICE == quoted(readme)
    for sentence in sentences_of(presets.NOTICE):
        assert squeezed(readme).count(squeezed(sentence)) == 1, sentence
    # the count is that of the rows, and the table says which scan is of which preset
    scans = pd.read_parquet(out / "scans.parquet")
    for name in DATA_SETS[key][0]:
        count = int((scans["preset"] == name).sum())
        assert count == DATA_SETS[key][1]
        assert (f"`{name}` ({count} scan" in as_one_line(of_the_notice)) == (name in under)
    assert "The column `preset` of `scans.parquet` says which preset rendered a scan." in (
        as_one_line(of_the_notice)
    )
    assert "`dataset.json` holds it (`notice`) with the names of the presets" in (
        as_one_line(of_the_notice)
    )

    told = read_json(out / "dataset.json")
    assert told["noncommercial_presets"] == under and told["notice"] == presets.NOTICE
    # the data set is one that its dictionary describes
    dataset.check_dictionary(out)


def test_a_data_set_of_the_other_presets_holds_neither_the_notice_nor_its_terms(
    data_sets: dict[str, Path],
) -> None:
    """Its README has no section on a notice and no word of terms that do not allow
    every use, beyond what the list of the real sets says of the sets that its numbers
    rest on; ``dataset.json`` has an empty list and no notice; and no file of the data
    set names one of the two sets."""
    out = data_sets["without"]
    readme = (out / "README.md").read_text(encoding="utf-8")

    assert "Notice" not in re.findall(r"^## (.*)$", readme, re.M)
    assert not quoted(readme) and not re.search(r"\bnotice\b", readme, re.IGNORECASE)
    for sentence in sentences_of(presets.NOTICE):
        assert squeezed(sentence) not in squeezed(readme), sentence
    real = section(readme, "The real data behind the numbers")
    assert real and "ROSE-1" in real
    elsewhere = readme.replace(real, "")
    assert len(elsewhere) < len(readme)
    assert not re.search(OF_SUCH_TERMS, elsewhere, re.IGNORECASE)
    # the list says of terms what it says of the set that the numbers of every data set
    # rest on, and of no other
    assert re.findall(OF_SUCH_TERMS, real, re.IGNORECASE) == ["commercial"]
    assert "commercial use of what rests on it needs the permission of its authors" in (
        as_one_line(real)
    )

    told = read_json(out / "dataset.json")
    assert told["noncommercial_presets"] == [] and told["notice"] is None
    assert set(told["real_data"]) & set(MARKS) == set()
    as_written = (out / "dataset.json").read_text(encoding="utf-8")
    assert told["noncommercial_scenes"] == {}
    without_the_key = as_written.replace('"noncommercial_presets"', "")
    without_the_key = without_the_key.replace('"noncommercial_scenes"', "")
    assert re.findall(OF_SUCH_TERMS, without_the_key, re.IGNORECASE) == ["commercial"]

    # no file of the data set names one of the two sets, and none but the two says a
    # word of such terms
    texts = [path for path in sorted(out.rglob("*")) if path.suffix in (".md", ".json")]
    assert len(texts) >= 5 + 2 * len(THE_OTHERS)
    for path in texts:
        assert not named(as_text(path)), path.name
        if path.name not in ("README.md", "dataset.json"):
            assert not re.search(OF_SUCH_TERMS, as_text(path), re.IGNORECASE), path.name
    dataset.check_dictionary(out)


def test_a_data_set_says_which_number_of_the_randomiser_its_presets_bring(
    data_sets: dict[str, Path],
) -> None:
    """``run.json`` and ``dataset.json`` hold for every preset the number of the
    randomiser that it brings, and the evidence of a data set is that of the numbers
    with which its scans were drawn. A preset without the notice that brings a number has
    an entry for it that names neither of the two sets behind the notice."""
    for key, (names, _) in DATA_SETS.items():
        out = data_sets[key]
        settings = read_json(out / "run.json")["settings"]
        told = read_json(out / "dataset.json")
        forms = as_one_line(
            section((out / "README.md").read_text("utf-8"), "The forms of the presets")
        )
        table = settings["randomise"]
        assert table == told["randomise"]["parameters"]
        assert table["motion_shape"] == SHAPE_OF_THE_RANDOMISER
        assert told["randomise"]["evidence"] == randomise.EVIDENCE
        places = [
            place for of_set in told["real_data"].values() for place in of_set["places"]
        ]
        for name in names:
            brought = settings["presets"][name]["randomise"]
            under = name in UNDER_THE_NOTICE
            of_an_other = BROUGHT_BY_AN_OTHER.get(name, {})
            shape = {"motion_shape": SHAPE_OF_THE_PRESETS}
            assert brought == (shape if under else of_an_other)
            assert told["presets"][name]["randomise"] == {
                "parameters": brought,
                "evidence": presets.RANDOMISER_EVIDENCE[name],
            }
            says = (
                f"`motion_shape` = {SHAPE_OF_THE_PRESETS} "
                f"(`presets.{name}.randomise` in `dataset.json`)"
            )
            assert (says in forms) == under, name
            for place in ("motion_shape", "background_sd", "black_shift_sd"):
                of_published_pictures = place in of_an_other
                expected = under or of_published_pictures
                assert (f"{name}.randomise.{place}" in places) == expected, (name, place)
        # the entry of the randomiser holds where a preset of the data set is drawn
        # with the number of the randomiser
        of_the_randomiser = any(name in THE_OTHERS for name in names)
        assert ("randomise.motion_shape" in places) == of_the_randomiser, key
        assert ("OCTAGON" in told["real_data"]) == (key != "without")


def uniform_of_the_motion(seed: int) -> float:
    """The uniform number behind the motion of the scan of a seed: the generator of the
    seed on the stream of the randomiser gives five normal numbers, ten uniform ones,
    and then this one."""
    rng = randomise.generator(seed, "randomise")
    for _ in range(5):
        rng.standard_normal()
    for count in (3, 3, 2):
        rng.random(count)
    rng.random()
    rng.random()
    return float(rng.random())


def motion_by_the_rule(seed: int, shape: float, amount: float = 1.0) -> float:
    """The motion of the scan of a seed: a gamma number of mean 1 with a shape, read
    off the uniform number of the seed, times the amount."""
    with np.errstate(all="ignore"):
        return amount * float(
            stats.gamma.ppf(uniform_of_the_motion(seed), shape, scale=1 / shape)
        )


def test_the_scans_of_a_data_set_are_drawn_with_the_shape_of_their_preset(
    data_sets: dict[str, Path],
) -> None:
    shapes = set()
    for key, (names, _) in DATA_SETS.items():
        scans = pd.read_parquet(data_sets[key] / "scans.parquet")
        assert set(scans["preset"]) == set(names)
        for _, row in scans.iterrows():
            under = row["preset"] in UNDER_THE_NOTICE
            of_an_other = BROUGHT_BY_AN_OTHER.get(row["preset"], {})
            shape = of_an_other.get("motion_shape", SHAPE_OF_THE_RANDOMISER)
            shape = SHAPE_OF_THE_PRESETS if under else shape
            other = SHAPE_OF_THE_RANDOMISER if under else SHAPE_OF_THE_PRESETS
            seed = int(row["seed"])
            assert row["motion"] == pytest.approx(motion_by_the_rule(seed, shape), rel=1e-12)
            assert row["motion"] != pytest.approx(motion_by_the_rule(seed, other), rel=1e-6)
            shapes.add(shape)
    assert {SHAPE_OF_THE_PRESETS, SHAPE_OF_THE_RANDOMISER} <= shapes


def test_a_shape_of_the_params_stands_in_the_place_of_that_of_a_preset(
    networks: Path, tmp_path: Path
) -> None:
    """The params of a run replace a number of the randomiser for every preset, also
    the one that a preset brings. The data set then says that the preset brings none,
    and has no evidence for the number; the preset carries its notice all the same."""
    out = a_data_set(
        tmp_path / "out",
        networks,
        ["triton_3mm", "plex_3mm"],
        1,
        randomise={"motion_shape": 4.0},
    )

    scans = pd.read_parquet(out / "scans.parquet")
    assert list(scans["preset"]) == ["triton_3mm", "plex_3mm"]
    for _, row in scans.iterrows():
        by_the_rule = motion_by_the_rule(int(row["seed"]), 4.0)
        assert row["motion"] == pytest.approx(by_the_rule, rel=1e-12)
    settings = read_json(out / "run.json")["settings"]
    assert settings["randomise"]["motion_shape"] == 4.0
    assert [of_device["randomise"] for of_device in settings["presets"].values()] == [{}, {}]
    told = read_json(out / "dataset.json")
    assert told["randomise"]["replaced_by_the_params"] == ["motion_shape"]
    places = [place for of_set in told["real_data"].values() for place in of_set["places"]]
    assert not [place for place in places if place.endswith("motion_shape")]
    # the two other entries that the preset brings hold as before
    assert "triton_3mm.randomise.background_sd" in places
    assert "triton_3mm.randomise.black_shift_sd" in places
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert "With the preset goes a number of the randomiser" not in as_one_line(readme)
    assert (
        told["noncommercial_presets"] == ["triton_3mm"] and told["notice"] == presets.NOTICE
    )
    assert quoted(section(readme, "Notice")) == presets.NOTICE


# ----------------------------------------------------------------------------
# the scan of a seed with a preset that brings its shape, and with one that does not
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", [*UNDER_THE_NOTICE, *THE_OTHERS])
def test_a_scan_is_drawn_with_the_shape_of_its_preset_or_with_the_randomisers(
    name: str,
) -> None:
    """A scan of a preset under the notice is drawn with the shape that the preset
    brings, and a scan of another preset with the shape of the randomiser or with one that
    it brings itself, which are other numbers."""
    device = presets.PRESETS[name]
    under = name in UNDER_THE_NOTICE
    assert presets_noncommercial.RANDOMISER == {"motion_shape": SHAPE_OF_THE_PRESETS}
    assert randomise.PARAMS["motion_shape"] == SHAPE_OF_THE_RANDOMISER != SHAPE_OF_THE_PRESETS
    assert presets.RANDOMISER[name] == (
        presets_noncommercial.RANDOMISER if under else BROUGHT_BY_AN_OTHER.get(name, {})
    )
    of_an_other = BROUGHT_BY_AN_OTHER.get(name, {}).get(
        "motion_shape", SHAPE_OF_THE_RANDOMISER
    )
    own = SHAPE_OF_THE_PRESETS if under else of_an_other
    other = SHAPE_OF_THE_RANDOMISER if under else SHAPE_OF_THE_PRESETS
    assert randomise.parameters(None, device)["motion_shape"] == own != other

    for seed in (*range(30), 779, 2**64 + 5):
        for population, amount in (("healthy", 1.0), ("clinic", 1.0), ("clinic", 0.5)):
            scan = randomise.draw(device, seed, amount, population)
            assert scan.motion == pytest.approx(
                motion_by_the_rule(seed, own, amount), rel=1e-12
            ), seed
            # the scan is the one of a call that gives the shape, and another than the
            # one with the other shape, in its motion alone
            given = randomise.draw(
                device, seed, amount, population, params={"motion_shape": own}
            )
            assert scan == given
            another = randomise.draw(
                device, seed, amount, population, params={"motion_shape": other}
            )
            assert another.motion != scan.motion
            assert dataclasses.replace(another, motion=scan.motion) == scan


def test_the_scans_of_the_presets_under_the_notice_are_the_scans_that_they_were() -> None:
    """Until a preset brought its shape, every scan was drawn with the shape that the
    three presets now bring. Their scans have the motion that they had, and the scans
    of the others have another."""
    for seed, motion in THE_MOTION_AS_IT_WAS.items():
        for name in UNDER_THE_NOTICE:
            scan = randomise.draw(presets.PRESETS[name], seed, 1.0, "clinic")
            assert scan.motion == pytest.approx(motion, rel=1e-12), (name, seed)
        for name in THE_OTHERS:
            scan = randomise.draw(presets.PRESETS[name], seed, 1.0, "clinic")
            assert scan.motion != pytest.approx(motion, rel=1e-6), (name, seed)
