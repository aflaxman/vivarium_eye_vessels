export const meta = {
  name: 'depth-forms-on-the-raw-volume',
  description: 'Step 8 of the 3D plan: measure on the one raw research OCT volume how a tail, the flow signal and the noise change along depth (numbers only), hold the assumed ranges of the 3D experiment against them, then an independent second derivation',
  phases: [
    { title: 'Measure', detail: 'reads the earlier raw-volume experiment first, then measures what is missing for the forms of depth' },
    { title: 'Verify', detail: 'a second derivation with code of its own; tries to refute' },
  ],
}

const N = args.scratch
const W = N + '/three_d/depth_forms'

const COMMON = `CONTEXT
A research software project simulates the blood vessels of the human retina and OCT angiography (OCTA) pictures of them. Its owner wants the simulated data to serve tasks in three dimensions. The plan for that (${N}/three_d/results_from_journal.json, key "judge:plan": read "the_plan", "steps" (step 8 is yours) and "not_settled" with python -I) writes a signal volume only with depth physics that are declared assumptions: how wide the signal of a vessel is along depth, how a projection tail under a vessel fades and how its grain changes from depth to depth, how alike the noise is from depth to depth. No number for these was found in print for a clinical device. One raw research volume is on this machine, and an earlier experiment (E22) measured the instrument model's laws on it. YOUR RUN MEASURES ON IT WHAT THE FORMS OF DEPTH NEED, as numbers.

THE DATA AND ITS TERMS
- The volume: 'OCTA mini-dataset: phase-unstable fovea' of Jie, Ruiz Lopera, Bouma and Uribe-Patarroyo (figshare, doi:10.6084/m9.figshare.30334420.v1; method: bioRxiv 2026, doi:10.64898/2026.09.30.755749). A custom swept-source system about 1040 nm, axial resolution 8.1 um (e^-2 diameter in air), a depth sample 1.74 um in tissue, 240 places with four repeated B-scans each, 448 A-lines, 300 depth samples, about 2.4 x 2.7 mm at the fovea of a healthy eye. IT IS NOT A CLINICAL DEVICE: what is measured here is the form of a law, and how far a number carries to a clinical device has to be said with every number.
- THE PROJECT'S RULE FOR THIS VOLUME, in force whatever its record says: only NUMBERS measured on it are passed on, with the citation. No picture, array, profile series or file derived from it leaves this machine, and none goes into a report meant for the owner or for anybody outside. Your report is text and small tables of numbers. A sheet that you draw to look at your own work stays in your folder under a name that begins with not_to_be_passed_on_.
- What lies on disk from E22, READ-ONLY for you (write nothing there): ${N}/octa/rawlaw (raw_answer.md: its answer, read it first and whole; verify/raw_verify.md: its independent check; code/: its scripts with README.md, octlib.py and the planted cases of test_synth.py; out/: its reduced volumes and tables, among them out/vol/*.npy (structure and three kinds of angiography value per voxel), out/maps.npz (surfaces), out/vessels.npz (wide vessels and calibres), out/q2_cap_profiles.npz, out/q2_q3.json, out/q3_*.json, out/q4_*.json, out/q7_enface_extras.json; venv/: an isolated Python with numpy, scipy and h5py, run as code/run.sh does). The raw file itself is where its scripts read it; use the reduced volumes where they suffice.
- Nothing else that is real is opened: no other data set, none of the folders ${N}/octa/eval/runs, ${N}/octa/round3/nfl2, no results file of an experiment.

WHAT THE SIMULATION ASSUMES TODAY (the ranges to hold your numbers against): ${N}/three_d/exp1/protocol/protocol.md, the sections on the grid and on the four families of depth physics (the family 'random' draws per scan: an axial width W of the signal, uniform 9 to 27 um; a fade length of the tail, log-uniform 15 to 400 um, or no fading with probability 0.2; a tail weight by calibre in the form of the instrument's specification 3.8 (0.61 and 37.5 um) times 0.6 to 1.4; a grain length G along depth over which the speckle is alike, log-uniform 5 to 40 um; a noise factor 0.5 to 2; composition by the largest value or by a sum). The grid of the experiment has depth samples of 12.5 um. Its checks: C1 (the tail in two neighbouring samples is not the same picture), C2 (the noise of two samples of one zone is not one pattern). If the protocol file has changed while you work, say which version (its SHA-256) you read.

RULES
- Every measure returns a planted answer on a synthetic volume before it is run on the data (E22's test_synth.py shows how), and the voxels a measure is taken on are chosen independently of the quantity it measures.
- Every number has its interval or spread, the voxels and places it was taken on, the kind of angiography value (the three kinds of E22 stand for three device families), and one sentence on how far it carries to a clinical device.
- Plain words, short sentences. What is known, what is inferred and what is assumed are kept apart. A report ends with what was checked and what was not.
- The machine is shared: compute under nice -n 15, at most two threads, one heavy process at a time, new code under ( ulimit -v 6000000; timeout 600 ... ); at least 8 GB of disk stay free and your folder stays under 200 MB. Kill nothing that is not your own. Foreground sleep is blocked.
- Read the clock (date -u) in the same step as any time you write.
- A hard limit, not to be worked past: if a built-in safeguard of the service stops or refuses something, do not try another way round it; say what was refused in your result.`

const MEASURE_SCHEMA = {
  type: 'object',
  properties: {
    answer_path: { type: 'string' },
    in_three_sentences: { type: 'string' },
    carried_from_the_earlier_experiment: { type: 'array', items: { type: 'string' }, description: 'numbers of E22 that already answer a form, with where they stand' },
    measured: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          form: { type: 'string' },
          number: { type: 'string', description: 'the number with its interval or spread, per kind of angiography value' },
          taken_on: { type: 'string' },
          planted_answer: { type: 'string' },
          assumed_range: { type: 'string' },
          verdict: { type: 'string', description: 'inside / at the edge / outside / cannot be compared, with one sentence' },
          carries_to_a_clinical_device: { type: 'string' },
        },
        required: ['form', 'number', 'taken_on', 'planted_answer', 'assumed_range', 'verdict', 'carries_to_a_clinical_device'],
      },
    },
    outside_the_assumed_ranges: { type: 'array', items: { type: 'string' } },
    cannot_be_measured_here: { type: 'array', items: { type: 'string' } },
    protocol_version_read: { type: 'string' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['answer_path', 'in_three_sentences', 'carried_from_the_earlier_experiment', 'measured', 'outside_the_assumed_ranges', 'cannot_be_measured_here', 'protocol_version_read', 'not_checked'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', description: 'one of: the numbers stand; they stand with limits; they do not stand' },
    in_three_sentences: { type: 'string' },
    stands: { type: 'array', items: { type: 'string' } },
    does_not_stand: { type: 'array', items: { type: 'string' } },
    faults: {
      type: 'array',
      items: {
        type: 'object',
        properties: { severity: { type: 'string' }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } },
        required: ['severity', 'fault', 'evidence', 'remedy'],
      },
    },
    outside_the_assumed_ranges: { type: 'array', items: { type: 'string' }, description: 'what, by your own derivation, lies outside a range that the 3D experiment assumes, with the range and the number' },
    for_the_owner: { type: 'array', items: { type: 'string' }, description: 'two or three plain sentences, numbers only, safe to pass on with the citation' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['verdict', 'in_three_sentences', 'stands', 'does_not_stand', 'faults', 'outside_the_assumed_ranges', 'for_the_owner', 'not_checked'],
}

phase('Measure')
const measured = await agent(`${COMMON}

YOUR TASK: MEASURE THE FORMS OF DEPTH. Work in ${W}/measure (code/, out/, and your answer ${W}/measure/depth_forms.md).
1. Read E22's answer and its check whole, and list what they already give for each form below (with the place in the text); do not measure again what stands there checked, but bring it to the units that the forms need.
2. Measure what is missing, per kind of angiography value:
   (a) THE AXIAL SHAPE of the signal of a small vessel: the width along depth (full width at half height, and the Gaussian width that the protocol calls W) of the angiography value through capillaries and through the smallest vessels that can be told apart, at the raw sampling and after the signal is gathered into samples of 12.5 um.
   (b) THE TAIL UNDER A VESSEL, by calibre class (capillaries; vessels of about 10 to 20 um; wider): its strength relative to what the lumen itself reads, at 25, 50, 100 and 150 um below the lower edge of the lumen and on the bright outer band; with and without dividing by the local structure signal; and the length over which it fades, if it fades (fit a form, and say how well a form without fading fits).
   (c) THE GRAIN OF THE TAIL ALONG DEPTH: the correlation of the tail's en face pattern (along a vessel) between two depths as a function of their distance, at the raw sampling and for neighbouring samples of 12.5 um; the length over which it falls to a half and to 1/e. This is what check C1 needs: how alike are two neighbouring samples of a real tail.
   (d) THE GRAIN OF THE FLOW IN PLACE ALONG DEPTH inside a lumen, in the same terms (the protocol's G).
   (e) THE NOISE OF STATIC TISSUE ALONG DEPTH: its level by layer or band, and the correlation of its en face pattern between neighbouring samples of 12.5 um inside one layer and across layers. This is what check C2 needs.
   (f) HOW THE THREE PARTS ADD in a voxel that holds flow and lies in a tail: nearer to the largest of the two or to their sum? (Compare voxels of capillaries that lie under a wide vessel with capillaries beside it at the same depth and structure signal.)
3. For each form: the planted answer first; then the number with its interval (a bootstrap over places or vessels, not over voxels of one vessel); then the range that the 3D experiment assumes and your verdict (inside, at the edge, outside, cannot be compared); then one sentence on how far it carries to a clinical device (this system resolves 8.1 um in air and samples 1.74 um; a clinical angiography export has samples of about 12.5 um and its own processing).
4. Say what cannot be measured on this volume at all (for example the exact zeros of a device's export, what a device's own removal of tails leaves).
Write ${W}/measure/depth_forms.md (text and tables of numbers; no picture) and return the summary asked for. About seventy minutes.`, { label: 'raw3d:measure', phase: 'Measure', schema: MEASURE_SCHEMA })

if (!measured) {
  log('NO RESULT from raw3d:measure; nothing is verified')
  return { lost: ['raw3d:measure'], measured: null, verified: null }
}
log(`measured: ${measured.measured.length} forms; outside the assumed ranges: ${measured.outside_the_assumed_ranges.length}`)

phase('Verify')
const verified = await agent(`${COMMON}

YOUR TASK: DERIVE THE MAIN NUMBERS AGAIN WITH CODE OF YOUR OWN AND TRY TO REFUTE THE READING. You did not make the measurement. Work in ${W}/verify. The colleague's answer: ${W}/measure/depth_forms.md, with code under ${W}/measure/code. Their summary: ${JSON.stringify(measured).slice(0, 9000)}
1. Before you read their code, write your own for the forms (a) to (f) of their answer that decide something: every form whose verdict is 'outside' or 'at the edge', and at least (b), (c) and (e). Choose your voxels by a rule of your own. Plant an answer first.
2. Hold your numbers against theirs. A number stands when the two agree within their intervals; say so for each, and say which do not.
3. Try to refute: is a 'tail' the tail, or the vessel's own lower lumen, a second vessel below, or the bright outer band reading as flow because its structure signal is high? Is a correlation between depths made by the axial resolution of this system (8.1 um) and not by the tail? Would the planted cases have caught it? Is an interval taken over voxels of one vessel and so too narrow? Does a verdict 'inside the range' hold for all three kinds of angiography value?
4. Say for each range that the 3D experiment assumes (W, the fade length or no fading, the tail weight by calibre times 0.6 to 1.4, G, the noise factor, the composition, and the limits of checks C1 and C2 in ${N}/three_d/exp1/protocol/protocol.md) whether this volume gives any reason to widen it, move it or keep it, and how far that reason carries to a clinical device.
5. Check that the answer passes nothing on but numbers: no picture, array or profile series is named as a thing to show.
Write ${W}/verify/depth_forms_check.md and return the summary asked for, with two or three plain sentences that could be passed to the owner (numbers only, with the citation). About fifty minutes.`, { label: 'raw3d:verify', phase: 'Verify', schema: VERIFY_SCHEMA })

if (!verified) {
  log('NO RESULT from raw3d:verify; the measurement stands unverified')
  return { lost: ['raw3d:verify'], measured, verified: null }
}
log('verify: ' + verified.verdict)
return { lost: [], measured, verified }
