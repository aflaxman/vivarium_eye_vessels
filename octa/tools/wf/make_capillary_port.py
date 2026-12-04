"""Write capillary-port.js: the package-building workflow with the waves of the port written in.

Usage: make_capillary_port.py BASE_COMMIT [FIRST_WAVE LAST_WAVE]
BASE_COMMIT is the commit of the development branch that the port starts from. The script that is
written takes its arguments from the object PORT; what the launch passes as `args` is laid over it
(resume_notes, only_waves, first_wave), so a later launch needs no edit of the file.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = str(HERE.parents[2])
REPO = "/home/user/vivarium_eye_vessels"
SPEC = f"{N}/octa/design/v3/capillaries_spec_v3.md"
BASE_WORKTREE = f"{N}/wt/port_base"
BASE_BRANCH = "wip/capillary-port"
base_commit = sys.argv[1]


def worktree(key: str) -> str:
    return f"{N}/wt/port_{key.lower()}"


def branch(key: str) -> str:
    return f"wip/port-{key.lower()}"


def prepare(keys: list[str]) -> str:
    commands = " ; ".join(
        f"git -C {REPO} worktree add {worktree(key)} -b {branch(key)} {BASE_BRANCH}" for key in keys)
    return ("Then prepare the next wave: from the integrated branch create its worktrees with branches of their own, "
            f"with exactly these commands: {commands} . Check that each holds the merged modules.")


ENTRY = ("Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported "
         "from which file of the prototype, the public functions with their signatures, the tests, what you need "
         "and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), "
         "9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the "
         "sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public "
         "names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it.")


def package(key: str, title: str, extra: str = "") -> dict[str, str]:
    return {"key": key.lower(), "worktree": worktree(key), "branch": branch(key),
            "task": f"Work package {key} of section 9.2 of the specification: {title}. {ENTRY}" + (" " + extra if extra else "")}


WAVES = [
    {"key": "1a", "packages": [
        package("A0", "the first commit of A, on which every other package builds",
                "Build ONLY what 9.0 calls the first commit of wave 1: retina/bed_params.py with the whole second "
                "table of the appendix (PARAMS and parameters, with tests/test_retina_bed_params.py), and in "
                "retina/tissue.py the hash functions with a name as key, rehash, normal_of, cell_names and the stream "
                "table of 6.1 (with their tests in the built test file of tissue). Nothing else of A: the rest of A "
                "is built by a colleague in the next wave on top of your commit. The keys and hashes of seven seeds "
                "that tests/test_retina_tissue.py holds exactly must stay as they are, and the five streams that are "
                "read keep their numbers."),
    ], "integrate": "3. This wave is one package; hold it against 9.0 ('The first commit of wave 1') and against the "
                    "appendix: every name of the second table is in bed_params.PARAMS with its default. "
                    + prepare(["A", "B", "C", "D"])},
    {"key": "1b", "packages": [
        package("A", "the base amended, and the parameters (the rest of A)",
                "The first commit of A is on your branch already (bed_params.py and the hashes of tissue.py): build "
                "the rest of the entry. Of its files docs/model.md is not yours here: report what its section 12 "
                "will have to say (streams, roles, the defaults that change)."),
        package("B", "the grower"),
        package("C", "the reference harness, first part",
                "This wave: the copies with their checksums, the converter as_format, compare, the stage records and "
                "the substitution runner, as far as they need nothing but the roles of A (your entry says what needs "
                "A, D and G: that is the next wave). The reference networks and cached eyes go into the data "
                "directory (~/.cache/vivarium_eye_vessels/capillary_reference/, or VEV_DATA_DIR), never into the "
                "repository; a test that needs them is skipped where they are absent."),
        package("D", "the plan of an eye"),
    ], "integrate": "3. The wave is merged when (9.0, the table of waves): tests 1 to 20, 24, 28, 29, the plan halves "
                    "of 30 and 34, 35 (the dictionary) and 62 pass, and the substitution run of B gives the "
                    "reference network of the eye (Q2 to Q5 of 8.1). Run them and say plainly for each whether it "
                    "holds; a test that cannot hold yet because it needs a later wave is named with the wave. "
                    + prepare(["E", "F", "G", "L", "C2"])},
    {"key": "2", "packages": [
        package("E", "one bed from fields"),
        package("F", "what the beds read of an eye"),
        package("G", "the bed of the nerve fibre layer, the rule that is carried",
                "The rule of 3.6 in sheets is NOT built here: it plugs in later behind NerveFibreRequest (9.3)."),
        package("L", "the measuring functions of the pattern"),
        {**package("C", "the reference harness, second part",
                   "The first part is on your branch. This wave: reference_layers (needs A), ReferencePlan (needs D) "
                   "and reference_nerve_fibre_bed (needs G: if G is not merged when you come to it, write it against "
                   "the interface NerveFibreRequest / NerveFibreBed of 3.6 and say so), and the tests of the entry up "
                   "to Q1; the substitution run of D (the plan is merged). The substitution run of E is run by "
                   "whoever merges this wave, when E is there: leave the runner ready for it and say how it is "
                   "called."),
         "key": "c2", "worktree": worktree("C2"), "branch": branch("C2")},
    ], "integrate": "3. The wave is merged when: tests 21, 23, 25, 26, 36 to 40, 63 and 75 pass and the substitution "
                    "runs of D and E give the reference network. Run them and say plainly for each whether it holds. "
                    + prepare(["H1", "H2"])},
    {"key": "3", "packages": [
        package("H1", "the places of a field"),
        package("H2", "one field",
                "H1 is built beside you: its module places.py lies below fields.py (1.1); agree on names through the "
                "public names of 1.1 and say in your report what you assumed of it."),
    ], "integrate": "3. THE CHECKPOINT OF THE PORT. The wave is merged when the reference test Q1 to Q6 of 8.1 passes "
                    "on the three eyes 6001, 6002 and 6003, with tests 22, 27, 30 to 34, 35 (the import order), 41 to "
                    "46, 48 to 61 and 66, and the substitution of wire._no_blood. Run the reference test and say "
                    "plainly, with the numbers of pieces compared and the first piece that differs if one does, "
                    "whether it passes. If it does not: find with the stage records and the substitution runs which "
                    "package departs, mend it there with a test, and say what was wrong. Nothing later rests on a "
                    "reference test that fails. " + prepare(["K", "M", "I"])},
    {"key": "4", "packages": [
        package("K", "the solve"),
        package("M", "the drawn table of section 4",
                "The growth engine does not change and the eyes are the eyes of the package as they are: the rule "
                "reads the node table as it comes (octa/design/v3/NOTE_FROM_THE_COORDINATOR_2306.md)."),
        package("I", "calibration check and report"),
    ], "integrate": "3. The wave is merged when tests 47 and 67 to 74 pass and the report runs. The reference test of "
                    "wave 3 must still pass with `stems` = 0. Say plainly for each whether it holds, and give the "
                    "tables of the report as they come out. " + prepare(["J"])},
    {"key": "5", "packages": [
        package("J", "into the simulation, documentation",
                "The shipped model specification asks for no field, so no output of `simulate run`, of "
                "network.generate or of vessel_dataset changes: hold that with a test."),
    ], "integrate": "3. The wave is merged when tests 64 and 65 pass, the reference test still passes, and the whole "
                    "suite passes once: run it at nice 15 and give the count."},
]

CONTEXT = f"""WHAT IS BUILT NOW, AND WHAT IS NOT
The port of the capillary pattern into the package, by section 9 of the capillary specification, version 3 ({SPEC};
its head says where every piece of evidence lies, and design/v3/findings.md what two reviews found and what became of
it). Three rounds of prototypes arrived at a bed that is grown; the prototype that stands is
{N}/octa/round3/combined/proto (the ten files of the pattern that 9.0 names, 4,303 lines, with the tools that ran and
measured it beside them; README.txt) and was measured by two independent measurers. The port puts its rules into
typed, checked and tested modules of the package, on top of the base that the development branch holds
(retina/tissue.py, layers.py, hemo.py, interchange.py, vnv/capillary_anatomy.py). It starts from commit {base_commit}
of the development branch: the base of the specification (6acab4b) with one commit of small fixes on top (a band
about the zone, and the plateau of ring_speed, are refused where a part of them lies outside field and margin; three
tests). It does NOT improve the pattern: the reference test of section 8.1 (the package builds the prototype's
networks of three eyes piece for piece) is the judge, and it can only judge a port that changes nothing. Not in the
port (9.3): the nerve fibre bed in sheets (3.6), a flow that is even, another rule for what is drawn, the instrument
model.

- The prototype runs on the growth engine as it was at commit c632059 (worktree {N}/wt/engine_pin, src on the path)
  with {N}/octa/design/kit; design/v3/checks/ shows that the engine of the base grows the same eyes.
- The growth engine does not change: the eyes that a field is built on are the eyes of the package as they are.
- The exchange format's roles and keys change with package A (the base says they may, until a generator has written
  its first network); the format version stays 1.
- From wave to wave a file changes hands (9.0): vnv/capillary_anatomy.py with its tests goes from A to L, beds.py
  from B to E, wiring.py from D to M, capillaries.py from H2 to K. No two packages of a wave write one file.
- Networks, cached eyes and reference files are data: they go into the data directory
  (~/.cache/vivarium_eye_vessels/, or VEV_DATA_DIR), never into the repository; tests that need them are skipped where
  they are absent, and the suite must pass with VEV_DATA_DIR set to an empty directory.
- The machine is shared with other experiments, and a queue of network trainings has priority: prefix every command
  that runs longer than a few seconds with `nice -n 15`, run one process at a time and load no PyTorch. Four
  processes of other work were killed by the memory limit tonight; a field of 6 mm needs 0.7 GB (9.3), and nothing
  of the port needs more than 2 GB.
- Read the clock (date -u) in the same step as any time you write down."""

PORT = {
    "scratch": N,
    "what": "capillary_port",
    "spec": SPEC,
    "base_worktree": BASE_WORKTREE,
    "base_branch": BASE_BRANCH,
    "against": base_commit,
    "context": CONTEXT,
    "waves": WAVES,
    "documents": ("The capillary beds exist in the package now. CLAUDE.md, docs/model.md (section 12 and what follows "
                  "from it), docs/validation.md, README.rst and CHANGELOG.rst say what the package can do (build the "
                  "network of a field of an eye, save it in the exchange format, measure it), with which rule of the "
                  "drawn table, and what is not there (the nerve fibre bed in sheets, an even flow, the instrument). "
                  "The sentences of CLAUDE.md that say no capillary bed is built yet are brought up to date, and so "
                  "are the counts (tests, parameters, streams, roles, targets). Numbers that were measured on the "
                  "prototype are named as such, with the eyes; the declared misses of section 4 stand in the "
                  "documents as known differences from real eyes."),
    "review_specification": ("- The reference test of 8.1: run it yourself on the three eyes, and build one further "
                             "eye of the eight with the package and with the prototype and compare piece for piece. "
                             "- Every parameter of bed_params.PARAMS against the appendix; every stream against the "
                             "table of 6.1. - The same tissue in two fields that overlap (test 50), on an eye that "
                             "no builder used. - The seven tests that the builder's review said cannot hold as "
                             "stated (5, 21, 22, 30, 44, 47, R6): what became of each."),
    "review_maintainer": ("- The suite with VEV_DATA_DIR set to an empty directory and with the reference data "
                          "present. - Time and peak memory of a 3 mm and a 6 mm field against 9.3. - That no output "
                          "of simulate run, network.generate and vessel_dataset changed (one eye and one dataset "
                          "from the development branch and from this branch, byte for byte). - That nothing new "
                          "draws from the growth engine's generator and no module of retina/ makes a generator."),
}

source = (HERE / "build-packages.js").read_text()
head_end = source.index("// args:")
body = source[head_end:]
meta = """export const meta = {
  name: 'capillary-port',
  description: 'Port the capillary pattern into the package by specification v3: work packages in waves on side branches, each wave integrated, the reference test as checkpoint; then documents, two independent reviews, fixes and a last check',
  phases: [
    { title: 'Build', detail: 'work packages in waves: side by side on branches of their own, then integrated' },
    { title: 'Document', detail: 'documents, packaging, whole suite' },
    { title: 'Review', detail: 'two independent reviewers: against the specification, and as a maintainer' },
    { title: 'Fix', detail: 'findings fixed and checked' },
  ],
}

"""
body = body.replace("args.", "PORT.")
port = ("// The waves of the port are written into this file; what a launch passes as args is laid over them\n"
        "// (only_waves: stop after the waves; first_wave, last_wave: keys of the first and last wave to build;\n"
        "// resume_notes; history: what earlier launches built).\n"
        "const PORT = Object.assign(" + json.dumps(PORT, indent=1) + ", args || {})\n")
body = port + body
old = "const history = []\nphase('Build')\nfor (const wave of PORT.waves) {\n"
assert body.count(old) == 1, body.count(old)
body = body.replace(old, "const history = PORT.history || []\nphase('Build')\n"
                    "const KEYS = PORT.waves.map(w => w.key)\n"
                    "const FIRST = PORT.first_wave ? KEYS.indexOf(PORT.first_wave) : 0\n"
                    "const LAST = PORT.last_wave ? KEYS.indexOf(PORT.last_wave) : KEYS.length - 1\n"
                    "if (FIRST < 0 || LAST < FIRST) throw new Error('first_wave and last_wave are keys of waves, "
                    "in their order: ' + KEYS.join(', '))\n"
                    "for (const wave of PORT.waves.slice(FIRST, LAST + 1)) {\n")
old = "phase('Document')\n"
assert body.count(old) == 1, body.count(old)
body = body.replace(old, "if (PORT.only_waves) return { history }\n\nphase('Document')\n")
(HERE / "capillary-port.js").write_text(meta + body)
print("written:", HERE / "capillary-port.js", len((meta + body).splitlines()), "lines")
