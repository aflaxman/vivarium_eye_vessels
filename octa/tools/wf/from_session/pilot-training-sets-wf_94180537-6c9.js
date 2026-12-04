export const meta = {
  name: 'pilot-training-sets',
  description: 'Make simulated OCTA training sets from the prototypes (three capillary designs x two instruments, plus ablations) in the layout of the evaluation harness, then check them independently',
  phases: [
    { title: 'Build', detail: 'eyes, capillary networks, renderings and policy labels for every combination' },
    { title: 'Check', detail: 'registration of labels, label policies against the real labels, format, leakage' },
  ],
}

const N = args.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const D = N + '/octa/design'
const E = N + '/octa/eval'
const P = N + '/octa/pilot'
const PY = 'PYTHONPATH=' + REPO + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const CONTEXT = `THE PROJECT
A Python package (${REPO}; read CLAUDE.md; read only, never edit it) simulates the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree, with calibers down to about 8 um. It is being extended with capillary beds, depth and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. Nothing of that is in the package yet. What exists are prototypes:
- three designs of the capillary beds, each with a prototype that builds the network of a field of view of any eye: ${D}/mesh, ${D}/units, ${D}/growth (design.md, proto/). An engineer has already run all three on eyes their designers never saw; the copies and runner scripts that did it are under ${D}/judging/engineering/ and the report is ${D}/judging/engineering.md (read its sections on how each prototype is called, what it costs, and its faults).
- two designs of the instrument, each with a prototype that renders a network as the en face slabs a device exports and writes labels: ${D}/physics (design.md; proto/octa_instrument.py, labels.py) and ${D}/export (design.md; proto/README.txt, instrument.py, labels.py, randomise.py). Both have a preset for the Optovue AngioVue 3 mm scan (304 x 304 pixels, 9.87 um per pixel) and a sampler that randomises an acquisition for training data. The designers' summaries: ${D}/_results_instrument_designs.json.
- a harness that tests whether training on simulated images helps on real, hand-labelled OCTA: ${E}/protocol.md (read it whole: section 2 and 3 for what each real label marks, section 5 for how the earlier simulator's labels were cut, section 6 for the folder layout of a simulated set and the command, section 9.3 for what the baselines say) and ${E}/results.md. Its four real test sets are all Optovue 3 mm at 9.87 um per pixel: Giarratano (every visible vessel of the superficial slab, as pixels), ROSE-1 superficial (wide vessels as pixels plus centre lines), ROSE-1 deep (centre lines of the capillaries that border the avascular zone only) and OCTA-500 3 mm (large vessels as strokes; projection from the inner limiting membrane to the outer plexiform layer). The harness is being checked by someone else right now: do not change anything under ${E}/ and do not write run records there.

THE QUESTION THIS PILOT ANSWERS
Before one design of each kind is built into the package: does a network trained only on images from these prototypes do better on real labels than classical filters and than the earlier public simulator, which combination of capillary design and instrument does best, and how much do the capillaries matter at all? You make the training sets; the training runs come afterwards.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix; from vivarium_eye_vessels.retina import plexus, network; state = plexus.run(seed) takes about 6 s; nodes = network.vessel_network(state, seed)). The export prototype asks to be run as python -I -B; follow each prototype's own instructions. The harness has its own environment: ${E}/venv/bin/python.
- The machine has four cores and 15 GB of memory that other jobs share, and it restarted once under the load: run one process at a time, no parallel pools, keep any one process under about 2 GB, write results to disk as you go so that a restart loses little, and make every script resumable (skip what exists).
- Disk is limited (about 15 GB free): PNG images only, no intermediate volumes kept, delete networks you no longer need; say how much the sets take.
- The ROSE data under ${N}/octa/restricted are restricted (read its README.txt): looking and measuring only; any picture that shows a ROSE image is written under ${N}/octa/restricted/_sheets/pilot/ and nowhere else; no ROSE image or label is copied into ${P}/.
- Write only under ${P}/ (and the restricted sheets folder). Work on copies of the prototypes; do not edit the designers' folders, the harness or the repository.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    sets: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          name: { type: 'string' },
          path: { type: 'string' },
          capillaries: { type: 'string' },
          instrument: { type: 'string' },
          slab: { type: 'string' },
          n_images: { type: 'integer' },
          n_eyes: { type: 'integer' },
          label_fractions: { type: 'string', description: 'pixel fraction of each policy label, beside the labelled fraction of the real set it imitates' },
          check_only: { type: 'string', description: 'what the harness said about the folder' },
        },
        required: ['name', 'path', 'capillaries', 'instrument', 'slab', 'n_images', 'n_eyes', 'label_fractions', 'check_only'],
      },
    },
    how_made: { type: 'string' },
    sheets: { type: 'array', items: { type: 'string' } },
    disk_gb: { type: 'string' },
    compute: { type: 'string' },
    choices_made: { type: 'array', items: { type: 'string' } },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['sets', 'how_made', 'sheets', 'disk_gb', 'compute', 'choices_made', 'problems'],
}

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    registration: { type: 'array', items: { type: 'string' }, description: 'per set: offset of each label against its image in pixels and how measured' },
    policies: { type: 'array', items: { type: 'string' }, description: 'per policy and set: pixel fraction, stroke width, labelled length per area against the real labels' },
    leakage: { type: 'array', items: { type: 'string' } },
    format: { type: 'array', items: { type: 'string' } },
    look: { type: 'array', items: { type: 'string' }, description: 'what differs from real images at a glance, per instrument and design' },
    corrections_made: { type: 'array', items: { type: 'string' } },
    sets_fit_for_training: { type: 'array', items: { type: 'string' } },
    sets_not_fit: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'registration', 'policies', 'leakage', 'format', 'look', 'corrections_made', 'sets_fit_for_training', 'sets_not_fit', 'verdict'],
}

phase('Build')
const built = await agent(
  `${CONTEXT}

YOUR TASK: make the training sets.
1. Eyes: seeds 6001 to 6032 (32 eyes nobody has used). For each eye a 3 x 3 mm field at the fovea, with the margin each prototype needs.
2. Capillaries: for each eye the network of each of the three designs, built by the design's own prototype with its default parameters (reuse the engineer's runner scripts where they help). Besides these, two ablations: (a) trees only: the drawn arterioles and venules of the eye without any capillary; (b) one design of your choice built from a node table without the twigs thinner than 12 um (the engineering report says each prototype can do this), to see what the thinnest drawn twigs do.
3. Images: render every network with BOTH instrument prototypes, AngioVue 3 mm preset, four randomised acquisitions per eye drawn with the prototype's own sampler for training data (seeded; the same seeds for every design), as the superficial slab and as the deep slab that this device shows. 304 x 304 pixels at 9.87 um per pixel, 8-bit PNG. Real sets hold right and left eyes: mirror every second eye. For ablation (b) one instrument is enough (the thin-volume one).
4. Labels in the folder layout of the harness (protocol section 6), from each instrument prototype's own label code where it has the policy, in the geometry of the picture: labels/all (every vessel a grader would see in this slab, as pixels: the policy of Giarratano), labels/large (large vessels as strokes: OCTA-500), labels/thick and labels/thin (ROSE-1 superficial: wide vessels as pixels, and one-pixel centre lines of every labelled vessel, the wide ones included). For the deep slab only labels/thin: one-pixel centre lines of what a grader of ROSE-1 traced there, which the protocol found to be the capillaries that border the avascular zone and nothing else. Where a prototype's policy label does not match what the protocol says the real label marks (read section 2 and 3, and measure the real labels with the harness's loaders if you need a number), write your own rule from the network, say exactly what it is, and use the same rule for both instruments. A label must come from the network and the acquisition, never from the rendered picture by thresholding.
5. One folder per combination and slab, named so that it tells capillaries, instrument and slab (for example mesh_physics_svc), each with meta.json as the protocol requires ("device": "optovue_rtvue_xr"; "slab": "svc" or "dvc"). Name the images so that sorting by name keeps an eye together and the last tenth of the names are eyes of their own (the harness takes the last tenth as validation images).
6. Run the harness's check of a folder on every set without training (the --check-only option of ${E}/code/evaluate_simulated.py, run with the harness's environment; if that option would write under ${E}/, copy the checking code instead and run the copy).
7. For every set give the pixel fraction of each policy label beside the labelled fraction of the real set it imitates (protocol and results.md give them: about 0.39 for Giarratano, 0.185 for ROSE-1 superficial, 0.068 for OCTA-500, 0.033 for the grown centre lines of ROSE-1 deep). Do not tune a label rule until its fraction matches: report the fraction that the rule gives and why it differs.
8. Sheets under ${P}/sheets/: for each instrument one sheet with a row per capillary design (and trees only) and columns superficial image, its labels overlaid, deep image, its label overlaid, all for the same eye and acquisition; and one sheet that puts six simulated superficial regions of 91 x 91 pixels beside six real Giarratano regions (open data: ${N}/octa/data/giarratano_edinburgh) at the same magnification. No ROSE image in these sheets.
Deliver ${P}/sets/<name>/..., ${P}/code/ (resumable scripts and a README that says how to make everything again), ${P}/sets.md (what each set is, how it was made, the label rules, the fractions, the time and disk it took, every choice you made and every problem).`,
  { label: 'build:sets', phase: 'Build', schema: BUILD_SCHEMA },
)

phase('Check')
const checked = await agent(
  `${CONTEXT}

YOUR TASK: check training sets that a colleague made, before hours of training are spent on them.
The sets are under ${P}/sets/, the code that made them under ${P}/code/, the description in ${P}/sets.md. The colleague's summary, for orientation only: ${JSON.stringify(built)}
Assume there are faults. Write your own scripts under ${P}/check/. You may fix a fault you have demonstrated in the colleague's code and regenerate the sets it touches (say exactly what you changed and why); do not tune anything on real test images.
1. Registration: for every set and label, measure the offset between label and image in pixels along both axes, and check mirroring: correlate the label with the image at shifts, and for mirrored eyes make sure image and label were mirrored together. Check that labels of the deep slab belong to the deep image of the same acquisition.
2. Label policies: for each policy and set measure the pixel fraction, the width of strokes and the labelled length per area, and compare with the real labels measured by the same code through the harness's loaders (Giarratano; ROSE-1 superficial thick and thin; ROSE-1 deep; the OCTA-500 copy). Where does a simulated label mark vessels that the image does not show, or leave out vessels that it shows plainly? Look at overlays, at least six per set.
3. Leakage and fairness: is anything in the sets derived from real test images? The AngioVue presets of both instruments were fitted on ROSE-1 images by their designers: find out from their code and design.md on which images (training folder, test folder or both) and whether only unlabelled image statistics were used. Are the label rules the same for both instruments where the colleague wrote them? Were all sets made from the same eyes and acquisition seeds, so that a difference between sets is a difference of design or instrument?
4. Format: every folder passes the harness's check; images and labels have the stated size, bit depth and pixel size; names sort as the harness expects, and the last tenth are eyes that the first nine tenths do not contain.
5. Look: put simulated images of each instrument and design beside real ones at the same magnification (Giarratano regions in ${P}/check/sheets/; ROSE-1 images only in the restricted sheets folder) and say plainly what differs at a glance: brightness of capillaries, density, width of vessels, grain, background, the avascular zone, line artifacts. Say which of these a network could use to tell simulated from real, and which would teach it something wrong.
6. Variety: do the 32 eyes and four acquisitions differ as real images of different people and scans differ (spread of mean grey, of vessel density, of zone size), or are they near copies?
Deliver ${P}/check.md with a verdict per set: fit for training, or not and why.`,
  { label: 'check:sets', phase: 'Check', schema: CHECK_SCHEMA },
)

return { built, checked }