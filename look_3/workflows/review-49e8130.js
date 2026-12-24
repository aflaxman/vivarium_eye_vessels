export const meta = {
  name: "review-of-a-commit",
  description: "Four readers each read one part of a large commit for faults, and a second reader tries to refute what each found",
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
The repository is /home/user/vivarium_eye_vessels, a Python package, at commit 49e81307. CLAUDE.md at its root says what is where and what a change must not break; docs/model.md describes the model, section by section. The commit to read is \`git -C /home/user/vivarium_eye_vessels diff 87426e1b 49e81307 -- PATHS\`.
Rules: change nothing in the repository and write nothing there; no git command that writes. Your own scripts and what they write go into a folder of yours, FOLDER (make it). Python is \`PYTHONPATH=/home/user/vivarium_eye_vessels/src nice -n 12 /opt/vev/bin/python -B SCRIPT\`; never the bare word python3, never pip. One process at a time, at most 2 GB, none longer than five minutes: the machine is shared. Of eyes only the seeds 6001, 11, 12 and 2001 to 2008 may be grown; an eye takes about 10 s and a field of 1 to 1.5 mm a minute or more. Set none of the variables MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS. Open no other folder of the scratchpad and not ~/.cache/vivarium_eye_vessels. No download. If a call fails because the machine stopped and started again, make it once more. If a built-in safeguard refuses something, do not try another way round it. Remove your folder at the end.
`
const PARTS = [
  { key: "lines", paths: "src/vivarium_eye_vessels/retina/lines.py src/vivarium_eye_vessels/retina/crowns.py src/vivarium_eye_vessels/retina/tissue.py src/vivarium_eye_vessels/retina/fields.py src/vivarium_eye_vessels/retina/layers.py tests/test_retina_lines.py tests/test_retina_crowns.py", about: "the beds laid in lines, whose strands share their lumens, and the venule trees of the deep bed (docs/model.md, 12.15). Two boxes that overlap must hold the same pieces where they overlap; every random choice is a hash of the tissue; numpy raises for the whole process, underflow included." },
  { key: "fields", paths: "src/vivarium_eye_vessels/retina/capillaries.py src/vivarium_eye_vessels/retina/places.py src/vivarium_eye_vessels/retina/wiring.py src/vivarium_eye_vessels/retina/side_trees.py src/vivarium_eye_vessels/retina/interchange.py src/vivarium_eye_vessels/retina/doors.py tests/test_retina_capillaries_side_trees.py tests/test_retina_capillaries_corners.py tests/test_retina_drawn_table.py tests/test_retina_side_trees.py", about: "one field with side trees: the plan of an eye, vessels turned by eddies, corners at branches, the join of three beds in lines, the outline of the avascular zone, the removal of dead branches (docs/model.md, 12.9, 12.11, 12.15)." },
  { key: "camera", paths: "src/vivarium_eye_vessels/octa tests/test_octa_acquire.py tests/test_octa_compose.py tests/test_octa_dataset.py tests/test_octa_forms.py tests/test_octa_labels.py tests/test_octa_scene.py tests/test_octa_surfaces.py tests/test_octa_presets.py", about: "the instrument: slabs with two bounds of their own, noise zones whose scale grows with the tissue, labels, the README of a data set (docs/model.md, section 13)." },
  { key: "documents", paths: "docs CHANGELOG.rst README.rst CLAUDE.md src/vivarium_eye_vessels/retina/__init__.py src/vivarium_eye_vessels/octa/__init__.py src/vivarium_eye_vessels/retina/bed_params.py", about: "the documents: whether each changed sentence is so in the code as it stands, whether two places contradict each other, whether a command, a parameter, a default, a count or a number is another in the code; run the short lines of Python that README.rst shows for a field and a picture on a small field." },
]
const results = await pipeline(
  PARTS,
  (p) => agent(`Read one part of a large commit for faults that matter to somebody who uses the package: a wrong result, a crash, a refusal that is missing or wrong, time or memory without bound, a document that says what is not so. Not style, not naming, not what could be nicer. Part: ${p.about}\nPATHS: ${p.paths}\nFOLDER: /dev/shm/review_49/${p.key}\n${RULES}\nRead the diff of your part whole, and the code around it as far as you need. Think of inputs that the tests do not have. Try what you suspect in a short script before you report it, where that can be done within the rules; say what you ran and what came out. Report at most ten findings, the worst first; none is a good answer too.`, { label: `read:${p.key}`, phase: "Read", schema: FINDINGS }),
  (r, p) => !r || !r.findings.length ? { part: p.key, findings: [], verdicts: null, read: r && r.read_whole, not_read: r && r.not_read } :
    agent(`Another reader reports these faults in a commit. Try to refute each: read the code, run what shows it, look whether a rule, a door or a test already deals with it, whether the input can come about at all, and whether the mend would break something. Take none for true because it is written well. A finding that you can neither show nor refute is "in part", and you say what is missing.\nFINDINGS (numbered from 0): ${JSON.stringify(r.findings)}\nPATHS: ${p.paths}\nFOLDER: /dev/shm/review_49/${p.key}_2\n${RULES}`, { label: `refute:${p.key}`, phase: "Refute", schema: VERDICTS }).then((v) => ({ part: p.key, findings: r.findings, verdicts: v, read: r.read_whole, not_read: r.not_read }))
)
return results
