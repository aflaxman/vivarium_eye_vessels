export const meta = {
  name: 'laws-of-a-look-on-raw-data',
  description: 'Hold the instrument model\'s laws (statistics of one look, looks of a lumen by its height, tails, static noise) against a raw complex OCT volume with repeated B-scans, then verify independently',
  phases: [
    { title: 'Measure', detail: 'read the raw volume, compute OCTA with the estimators the presets stand for, measure the laws with tested code' },
    { title: 'Verify', detail: 'an independent agent re-derives the main numbers with its own code and tries to refute the reading' },
  ],
}

const N = args.scratch
const O = `${N}/octa/rawlaw`
const NOTES = args.notes ? `\nNOTES FROM THE COORDINATOR AT LAUNCH:\n${args.notes}\n` : ''

const CONTEXT = `You work on a research code base that simulates OCT angiography (OCTA) pictures of the healthy human macula from simulated vessel networks, to pre-train image-analysis networks. Its instrument model turns a network of lumens into a picture. Several of the model's laws were taken from the literature or fitted to pictures; none was ever held against raw data. On disk lies one raw complex OCT volume of a healthy fovea with repeated B-scans. This experiment holds the laws against it.

WHERE THINGS ARE (N = ${N}):
- The raw volume: ${N}/octa/data/mgh_fc_octa_fovea/unpacked/tomRaw.mat (1.9 GB; \`tomRaw\` of shape (2, 960, 448, 300) in file order: two channels x 960 B-scans x 448 A-lines x 300 depth samples, cropped from 2048; the inventory says 240 places, so four repeats per place: verify that on the data) and tomDark.mat (the background measurement). Record: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA mini-dataset: phase-unstable fovea. figshare 2026, https://doi.org/10.6084/m9.figshare.30334420.v1 (MIT licence; keep the notice) [so written at the launch, and wrong: the record states no licence; corrected 3 December]. Preprint https://doi.org/10.64898/2026.09.30.755749. A custom swept-source system (MEMS-VCSEL, 100 kHz), 9.2 x 9.2 degrees at the fovea. What the inventory knows: ${N}/octa/data/inventory.md, section 1.16, and inventory_checked.md.
- The authors' processing code, cloned: ${N}/octa/data/_repos/cindy-jth__FC-OCTA (MIT). READ it as text to learn the axes, the scan protocol, the dispersion and background handling and their two metrics (A1C, A1CSNR); do NOT run it or import from it: write what you need yourself.
- The instrument specification: ${N}/octa/design/instrument_spec.md. Section 0 lists the decisions (D1 depth cells of 5 um; D3 the overlap law s = m / (B (1 - o) + o); D4 speckle per cell and A-scan, multiplying the flow signal before the maximum over the cells of a slab, log-normal; D5 beam 8.6 um FWHM; D17 a lumen has one look and one more per 5 um of its height, an A-scan sees the first looks_max = 8 looks); section 3 is the chain (3.9 the static noise, the tails under vessels, motion); section 4 the presets (AngioVue: split-spectrum amplitude decorrelation, 2 repeats; Triton: a ratio method, 4 repeats; PLEX Elite: complex optical microangiography, 4 repeats).
- Changes proposed by an experiment on why real capillary beds look open (${N}/octa/continuity/model/model_answer.md, section 7; reference code ${N}/octa/continuity/model/code/chainm.py, LookLaw and project_law): I1, a lumen of height h has max(1, h / 5 um) looks, not 1 + h / 5; I2, one look is distributed as the mean of P Weibull variates at a CV c (P = 1, c = 0.60 for one pair of repeats with a split spectrum; P = 3, c = 0.35 for four repeats), with many more low values than a log-normal variate of the same CV; I3, red cells in single file make trains along a capillary; I4, the static noise between capillaries.
- Its independent verification: ${N}/octa/continuity/verify/verify_answer.md (sections 4 to 6) and its Monte Carlo ${N}/octa/continuity/verify/code/mc_check.py: one pair, four independent bands, static power twice the moving gives CV 0.60; pure blood 0.52; eleven bands 0.31 to 0.36; four scans as three pairs that share scans 0.42 with four bands; one band and four scans 0.70 to 0.85. Its finding: 0.60 is defensible for an AngioVue, 0.35 for the other two devices follows from nothing those devices do; all are fitted numbers.
- A renderer update found that the scale of the static noise has to grow with the thickness of the tissue projected, a number the specification does not have (${N}/octa/round2/judging/render/update/update_draft.md, section 4, \`scale_per_um\`).

RULES:
- Your folder is ${O}/ (code/, out/, sheets/, log.md). Keep a running log in log.md: for every experiment the question, the run, the result in numbers, your reading. Stamp entries with the real time (\`date -u +%H:%M\`).
- The data files are downloaded, so untrusted: run Python that reads them with \`-I\`, keep your scripts in ${O}/code and never in the data folder, pass paths as arguments. Do not write into ${N}/octa/data.
- Python: /opt/vev/bin/python (numpy, scipy; check for h5py). If a library is missing, make a virtual environment of your own under ${O}/venv with \`uv\` and install there; do not change /opt/vev.
- The machine has four processors and is shared with six other jobs. One process at a time, every computation with \`nice -n 15\`, at most 6 GB of memory: read the file in pieces (it is probably MATLAB 7.3, that is HDF5) and keep reduced arrays. Write at most 1 GB under your folder and delete intermediates you no longer need (the disk has about 9 GB free).
- No number here may be fitted to a test part of the project's main test; this experiment reads none of the clinical data sets, so the rule costs nothing: do not open ROSE, OCTA-500 or Giarratano files.
- A measure is worth nothing until it has returned a planted answer: before you read a number off the raw volume, run the same code on a synthetic complex volume in which you planted the thing it measures (speckle of known statistics, a lumen of known height with flow, static tissue at a known signal-to-noise ratio, a known bulk shift) and show that it returns it.
- Beware of choosing voxels by the estimate you then describe: a voxel picked because its decorrelation is high has a distribution cut from below. Choose classes of voxels (wide vessel, capillary, static tissue, noise) from data that are independent of the look you study (other pairs of repeats, other bands, the structure image, neighbouring B-scan places), and say how.
- If you need the preprint or another paper, you may look it up; list every source you opened (citation, DOI or address, what it gave) in what you return: the project keeps a literature log.
- Look for a file ${O}/NOTE_FROM_THE_COORDINATOR_<time>.md when you start and before you write your answer.
- Plain words. Say what you did not do. A reading you could not test is a hypothesis; call it one.
${NOTES}`

const QUESTIONS = `THE QUESTIONS, in order of weight. The system is a custom one, so this tests the FORM of each law, not a preset's number; say for every finding how it carries over to a clinical device and where it does not.

Q0. What the volume is. Axes and their spacing in micrometres (lateral from the angle and an eye of average length; depth from the source's bandwidth or the code; say what you assumed), which channel is what, whether B-scans are repeated at each place and how many times, the time between repeats, the axial and lateral size of a speckle in samples (autocorrelation of the complex signal in static tissue), the signal-to-noise ratio by layer. Make the structure picture and an en face angiogram of the inner retina by a plain estimator, so that a reader sees what tissue this is (sheets/).

Q1. The law of ONE look (I2 against D4). A "look" in the model is one independent estimate of the flow signal at a resolution element. Compute, per voxel and per pair of repeats, the estimates the three presets stand for, written by yourself: an amplitude decorrelation with the spectrum split into M bands (M = 1, 4, and eleven overlapping bands of a quarter of the spectrum as the published split-spectrum method; the complex tomogram can be taken back to wavenumber along depth, windowed and transformed again), a ratio or difference of intensities, and a complex difference (which needs the bulk phase between repeats removed; the system is phase-unstable, so say how well that can be done here). Then, in voxels of each class chosen independently of the look: its distribution. Mean, CV, skewness, the share of values under half the mean and under a quarter, and which of these describes it: a log-normal variate of the same CV (D4), the mean of P Weibull variates (I2; which P, which shape), a gamma variate. How does the CV fall with the number of bands, with the number of pairs averaged (one, two, three pairs of four repeats, which share scans), and with voxels averaged along depth and across (translate to the model's cell: 5 um of depth at one A-scan under a beam of 8.6 um)? Hold the numbers against the verification's Monte Carlo (0.60, 0.52, 0.42, 0.31 to 0.36, 0.70 to 0.85). Is the look of a capillary voxel distributed as that of a wide vessel scaled down, or otherwise (static tissue in the same resolution element)?

Q2. The looks of a lumen by its height (I1 against D17). For vessels of different calibre (take the lumen's height from its width en face, assuming a round lumen, and say how good that is), along the A-scans through the vessel's axis: over how many micrometres of depth the flow signal extends, how many independent values that stretch holds (its length over the axial speckle size, and directly: the variance of the mean along depth against that of one value), and how both grow with the calibre. Which fits: one look plus one per 5 um (D17), max(1, h / 5 um) (I1), or another rule? What does a capillary of 5 to 8 um hold?

Q3. Under a vessel. How the flow signal goes on below a lumen (the tail, or projection): its size against the signal in the lumen as a function of depth below it and of the calibre, and whether it is the lumen's own fluctuation seen again (correlated with it from pair to pair) or new. From which calibre does a vessel hide what lies under it? The model lets an A-scan see the first 8 looks and draws tails by section 3.9: say what the data say of both.

Q4. Static tissue and noise (I4). The estimate in static tissue as a function of the local signal-to-noise ratio, for each estimator and with the authors' correction if you can write it; and what the largest and the mean of the estimate over a slab do as the slab gets thicker (20 to 200 um of static tissue): does the floor of an en face picture between capillaries rise in level only, or in grain as well, and by how much per micrometre? This is the renderer update's \`scale_per_um\`.

Q5. From repeat to repeat. The variation of the estimate between the pairs of one place, for capillary voxels against wide-vessel voxels (a paper gives a ratio of 2.1 for frame-to-frame variation; the model produced 1.5 to 1.6), and the bulk motion between repeats: axial and lateral shift per B-scan, and how much of an en face line's breaks follow the B-scan (a break that runs along a whole scan line is motion or sampling; one that does not is speckle or blood).

Q6. Red cells in single file (I3), only if the data allow: along a capillary that lies within one B-scan plane or across neighbouring places, does the estimate vary along its length more than speckle alone gives, on a scale of 10 to 40 um, and anew at every repeat?`

phase('Measure')
const measured = await agent(
  `${CONTEXT}

YOUR TASK: measure the laws on the raw volume.

${QUESTIONS}

HOW TO WORK. Start with Q0 and the synthetic volumes and tests; then Q1 and Q2, which carry the most; then Q3 and Q4; Q5 and Q6 as time allows. About three hours. After every question write the entry in log.md before you go on, so that nothing is lost if you are cut off. If you are restarted, read log.md and go on from it.

DELIVER in ${O}/:
- code/ (every script, with the tests on synthetic volumes; a README line per script), out/ (results as JSON or small tables), sheets/ (PNG: the structure and the angiogram of Q0; the distributions of Q1 beside the three candidate laws; the looks against the calibre of Q2; the tail of Q3; the floor against the slab's thickness of Q4). A picture of this volume may be shown; it is MIT licensed. [so written at the launch, and wrong: the record states no licence and no picture of the volume is passed on; corrected 3 December]
- raw_answer.md (not named report.md), with this at its head: a table of one row per assumption of the instrument model that you could test (D4, D17, I1, I2, I3, I4, the tails, looks_max, the three CVs 0.60 / 0.35 / 0.35, scale_per_um, anything else you met): what the model assumes, what the raw data say (numbers), what follows for the specification (keep; change the form to ...; a number to be fitted per device, with the range the data allow), and how sure that is. Then the sections by question, the limits (one volume, one eye, a custom system, what the cropping to 300 samples cost), and the list of what was not done.
Return the summary, the table as verdicts, the scan protocol as you found it, the files, what was not done and the sources you opened.`,
  {
    label: 'raw:measure', phase: 'Measure',
    schema: {
      type: 'object',
      properties: {
        summary: { type: 'string' },
        protocol: { type: 'string' },
        verdicts: { type: 'array', items: { type: 'object', properties: {
          assumption: { type: 'string' }, data_say: { type: 'string' }, consequence: { type: 'string' }, how_sure: { type: 'string' } },
          required: ['assumption', 'data_say', 'consequence', 'how_sure'] } },
        files: { type: 'array', items: { type: 'string' } },
        not_done: { type: 'array', items: { type: 'string' } },
        sources_opened: { type: 'array', items: { type: 'object', properties: {
          citation: { type: 'string' }, doi_or_url: { type: 'string' }, what_it_gave: { type: 'string' } },
          required: ['citation', 'doi_or_url', 'what_it_gave'] } },
      },
      required: ['summary', 'protocol', 'verdicts', 'files', 'not_done', 'sources_opened'],
    },
  })

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: verify, independently, what a colleague measured on the raw volume. The colleague's work is in ${O}/ (raw_answer.md, log.md, code/, out/, sheets/). The colleague's summary, for orientation only and not to be trusted: ${JSON.stringify(measured)}

The questions the colleague had:
${QUESTIONS}

WHAT TO DO. Work in ${O}/verify/ (code/, out/, sheets/, log.md); do not change the colleague's files.
1. Read raw_answer.md and the code. For the three findings that would change the instrument specification most, derive the number again with code of your own that imports nothing of the colleague's: read the volume yourself, choose the voxels yourself by a rule of your own, compute the estimate yourself. Your code has to return planted answers on a synthetic volume of your own before you trust it.
2. Try to refute each consequence the answer draws. In particular: (a) were the voxels of a class chosen by the estimate that is then described (a cut distribution)? Choose them another way and see whether the law changes. (b) Is "one look" in the data what the model calls a look: how many independent speckles of the data make one model cell, and does the translation from voxels to cells hold when you vary it? (c) Does a finding hang on the bulk-phase or bulk-motion correction, on the dispersion or background handling, on the cropping to 300 samples, on one channel? Change each and see. (d) Is the calibre of a vessel, taken from its width en face, good enough for what is concluded about looks against height? (e) Would the same statistics come out of a synthetic volume built by the instrument model's own laws (D4 and D17, then I1 and I2)? Build both and run the colleague's measures on them: a measure that cannot tell the two models apart on synthetic data decides nothing on real data.
3. Say for each row of the answer's table: stands, stands with a narrower wording (give it), or does not stand, each with the evidence.
About ninety minutes. DELIVER ${O}/verify/raw_verify.md (not named report.md): the verdict in brief, what stands, what does not, a table of faults (severity A the conclusion does not follow, B wrong number, C weak evidence, D minor; evidence; remedy), what has to be done before the specification is changed on the strength of this, and the limits of your own verification. Return the same in short.`,
  {
    label: 'raw:verify', phase: 'Verify',
    schema: {
      type: 'object',
      properties: {
        summary: { type: 'string' },
        stands: { type: 'array', items: { type: 'string' } },
        does_not_stand: { type: 'array', items: { type: 'string' } },
        faults: { type: 'array', items: { type: 'object', properties: {
          severity: { type: 'string' }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } },
          required: ['severity', 'fault', 'evidence', 'remedy'] } },
        before_the_specification_changes: { type: 'array', items: { type: 'string' } },
        limits: { type: 'array', items: { type: 'string' } },
      },
      required: ['summary', 'stands', 'does_not_stand', 'faults', 'before_the_specification_changes', 'limits'],
    },
  })

return { measured, verified }
