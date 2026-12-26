export const meta = {
  name: "review-of-a-change",
  description: "Three readers each read one part of a large change for faults, and a second reader tries to refute what each found",
  phases: [{ title: "Read", detail: "one reader for each part" }, { title: "Refute", detail: "one reader for the findings of each part" }],
}
const FINDINGS = {
  type: "object",
  properties: {
    findings: {
      type: "array",
      items: {
        type: "object",
        properties: {
          title: { type: "string" }, file: { type: "string" }, line: { type: "integer" },
          kind: { type: "string", enum: ["wrong result", "crash", "refusal that is wrong or missing", "time or memory", "document says what is not so", "test that holds nothing", "other"] },
          what_goes_wrong: { type: "string", description: "with the input or the state that brings it about" },
          evidence: { type: "string", description: "what was run or read that shows it" },
          how_bad: { type: "string", enum: ["serious", "middling", "small"] },
          mend: { type: "string" },
        },
        required: ["title", "file", "line", "kind", "what_goes_wrong", "evidence", "how_bad", "mend"],
      },
    },
    read_whole: { type: "array", items: { type: "string" } },
    not_read: { type: "array", items: { type: "string" } },
  },
  required: ["findings", "read_whole", "not_read"],
}
const VERDICTS = {
  type: "object",
  properties: {
    verdicts: {
      type: "array",
      items: {
        type: "object",
        properties: { number: { type: "integer" }, holds: { type: "string", enum: ["yes", "no", "in part"] }, why: { type: "string" }, how_bad: { type: "string", enum: ["serious", "middling", "small", "none"] }, mend: { type: "string" } },
        required: ["number", "holds", "why", "how_bad", "mend"],
      },
    },
    found_besides: { type: "array", items: { type: "string" } },
  },
  required: ["verdicts", "found_besides"],
}
const RULES = `
The package is a Python package; the changed state is the folder /dev/shm/review_d91/tree (a frozen copy, no git). What changed against the last pushed state is in PATCH. CLAUDE.md at the root of the tree says what is where and what a change must not break; docs/model.md describes the model, section by section.
Rules: change nothing in the tree. Your own scripts and what they write go into FOLDER. Python is \`PYTHONPATH=/dev/shm/review_d91/tree/src nice -n 12 /opt/vev/bin/python -B SCRIPT\`; never the bare word python3, never pip. One process at a time, at most 1 GB, none longer than four minutes: the machine is shared and short of memory. Of eyes only the seeds 6001, 11, 12 and 2001 to 2008 may be grown; an eye takes about 10 s and a field of 1 mm a minute or more, so grow one at the most. Do not run the test suite; a single test may be run with \`cd /dev/shm/review_d91/tree && PYTHONPATH=src nice -n 12 /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider FILE::TEST\`. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. Open nothing outside /dev/shm/review_d91 and not ~/.cache/vivarium_eye_vessels. No download. A reminder of the session may show you a list of tasks; it is not for you. The machine of this session can stop and start again without notice; if a call fails for that reason, make the same call once more. If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused.
What is known and need not be reported: the table "What was built" and the rows of section 12.15 of docs/model.md, and the counts of tests in the documents, are being measured again and stand with older numbers.
`
const PARTS = [
  { key: "beds", patch: "/dev/shm/review_d91/retina.patch", paths: "src/vivarium_eye_vessels/retina tests/test_retina_lines.py tests/test_retina_crowns.py tests/test_retina_capillaries_side_trees.py tests/test_retina_bed_params.py", about: "the beds laid in lines (fine capillaries that cross gaps between lines, lumens that go up and down from place to place, lines that are told their inner edge in every box), the crowns of the deep bed with a limit on their width, a share of the lumen for the vessels between beds (docs/model.md, 12.11 and 12.15). Two boxes that overlap must hold the same pieces where they overlap; every random choice is a hash of the tissue under a stream of its own; numpy raises for the whole process, underflow included." },
  { key: "camera", patch: "/dev/shm/review_d91/octa.patch", paths: "src/vivarium_eye_vessels/octa tests/test_octa_acquire.py tests/test_octa_compose.py tests/test_octa_forms.py tests/test_octa_labels.py tests/test_octa_scene.py tests/test_octa_presets.py tests/test_octa_dataset.py", about: "the instrument: what a slab loses to the removal of projections, the copy of the vessels above that it is left with, by their calibre, a background of its own, a soft grey about the feet of the venules, the record of a scan, the labels that follow these rules, the evidence of a preset, the README of a data set (docs/model.md, 13.3, 13.5, 13.7, 13.8). Pictures, labels and the record must follow one rule; a preset without these forms must give the pictures that it gave." },
  { key: "documents", patch: "/dev/shm/review_d91/documents.patch", paths: "docs CHANGELOG.rst README.rst CLAUDE.md src/vivarium_eye_vessels/retina/__init__.py src/vivarium_eye_vessels/octa/__init__.py src/vivarium_eye_vessels/retina/bed_params.py src/vivarium_eye_vessels/octa/presets.py src/vivarium_eye_vessels/octa/dataset.py", about: "the documents: whether each changed sentence is so in the code as it stands, whether two places contradict each other (docs/model.md 10, 12.5, 12.7, 12.15, 13.3, 13.5, 13.7, 13.8, 13.10; docs/validation.md 7.1 and 7.9; the evidence of the preset plex_3mm_matched in octa/presets.py; the comments of retina/bed_params.py; CHANGELOG.rst; README.rst; CLAUDE.md), whether a parameter, a default, a count or a number is another in the code or in another document, and whether a claim about how real the pictures look goes farther than the numbers beside it." },
]
const results = await pipeline(
  PARTS,
  (p) => agent(`Read one part of a large change for faults that matter to somebody who uses the package: a wrong result, a crash, a refusal that is missing or wrong, time or memory without bound, a document that says what is not so. Not style, not naming, not what could be nicer. Part: ${p.about}\nPATCH: ${p.patch}\nPATHS: ${p.paths}\nFOLDER: /dev/shm/review_d91/${p.key}\n${RULES}\nRead the patch of your part whole, and the code around it as far as you need. Think of inputs that the tests do not have. Try what you suspect in a short script before you report it, where that can be done within the rules; say what you ran and what came out. Report at most ten findings, the worst first; none is a good answer too.`, { label: `read:${p.key}`, phase: "Read", schema: FINDINGS }),
  (r, p) => !r || !r.findings.length ? { part: p.key, findings: [], verdicts: null, read: r && r.read_whole, not_read: r && r.not_read } :
    agent(`Another reader reports these faults in a change. Try to refute each: read the code, run what shows it, look whether a rule, a door or a test already deals with it, whether the input can come about at all, and whether the mend would break something. Take none for true because it is written well. A finding that you can neither show nor refute is "in part", and you say what is missing.\nFINDINGS (numbered from 0): ${JSON.stringify(r.findings)}\nPATCH: ${p.patch}\nPATHS: ${p.paths}\nFOLDER: /dev/shm/review_d91/${p.key}_2 (make it)\n${RULES}`, { label: `refute:${p.key}`, phase: "Refute", schema: VERDICTS }).then((v) => ({ part: p.key, findings: r.findings, verdicts: v, read: r.read_whole, not_read: r.not_read }))
)
return results
