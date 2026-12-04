export const meta = {
  name: 'judge-instrument-designs',
  description: 'Judge two designs of the OCTA instrument model: independent matched measurement, an engineering and label trial, a blind panel; then one specification, attacked and revised',
  phases: [
    { title: 'Judge', detail: 'matched measurements with independent code; engineering and label trial; tiles for a blind panel' },
    { title: 'Panel', detail: 'three raters score shuffled real and rendered slabs without knowing which is which' },
    { title: 'Synthesis', detail: 'one specification from the two designs and the evidence' },
    { title: 'Attack', detail: 'an independent reader tries to break the specification; the author answers' },
  ],
}

const N = args.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const D = N + '/octa/design'
const R = N + '/octa/research'
const J = D + '/judging_instrument'
const PY = 'PYTHONPATH=' + REPO + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const CONTEXT = `THE PROJECT
A Python package (${REPO}; read CLAUDE.md and docs/model.md; read only, never edit it) simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um, artery/vein labels and flows. It is being extended with (a) the capillary beds and the depth of every vessel and (b) a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images of healthy eyes with exact labels can pre-train machine-learning algorithms (vessel and capillary segmentation, artery/vein, avascular zone, bed labels). Disease comes later.

WHERE THINGS STAND
Two designers each wrote a design for part (b), the instrument, and a working prototype:
- ${D}/physics/  a thin volume: the network sampled in depth bins, blurred by beam and scan, read at the A-scan positions, a signal law per voxel, replicas below moving blood, noise voxels, slabs as maximum projections between layer boundaries, an export step. Files: design.md, proto/ (octa_instrument.py with render and the presets, labels.py, tests.py), measured.json, sheets/.
- ${D}/export/   sixteen named steps in the plane of the exported picture: exact lumen coverage per layer, beam, the saturating overlap law, sampling per B-scan, speckle, maximum over layers, tails, noise from depth cells, motion, removal of projections, display. Files: design.md, proto/ (README.txt first; instrument.py with Scene and render, labels.py, randomise.py, presets_fitted.json), measured.json, sheets/.
Each has six presets: Optovue AngioVue 3 mm and HD 6 mm, Topcon Triton 3 and 6 mm, Zeiss PLEX Elite 3 and 6 mm. The designers' own summaries, measured tables, weaknesses, parameters without a source and what they need from the vessel model are in ${D}/_results_instrument_designs.json.
Both were fitted on stand-in networks (${D}/standin/eye2001_3mm, eye2003_3mm, eye2001_6mm: the trees of an eye plus three crude flat meshes with capillaries of 5.6 um lumen and no speeds), because no capillary model existed then. Both designers say that the stand-in limits what they could judge: rendered slabs are 30 to 40 % darker than real ones, deep slabs are too clean, and one of them finds that widening the capillaries by 1.35 closes a third of the gap.
Three designs of the capillary model exist now, each with networks in the exchange format of ${D}/kit/interchange.py (ix.load(prefix) gives nodes, segments, meta; segments carry radius, kind, bed and, where solved, flow and speed):
- ${D}/mesh/networks/    2001_fovea3, 57_fovea3 (3 mm fields at the fovea), 2001_fovea6 (6 mm), 2001_temporal_superior3, 57_disc4p5; a layer model per network in PREFIX_layers.npz
- ${D}/units/networks/   2001_fovea3mm, 57_fovea3mm, 2001_fovea6mm, 2001_temporalsuperior3mm, 57_disc4p5mm; PREFIX_layers.npz
- ${D}/growth/networks/  2001_fovea3, 57_fovea3, 2001_fovea6, 2001_temporal3, 57_disc4.5; its layer model is described in ${D}/growth/design.md
The three are being judged in ${D}/judging/ (anatomy.md, engineering.md and panel.md as they appear). The specification of the network that the package will build is ${D}/capillaries_spec.md once it is written; it may appear while you work, so look for it when you need to know what the instrument will be given.

EVIDENCE TO JUDGE AGAINST
- ${R}/imaging_verified.md (how an OCTA image forms; published bench measurements: the overlap law of Su 2016, the widening of Mo 2016, Yao 2021, the noise law of Gao 2016, motion rates; device parameters) and ${R}/prior_work_verified.md (earlier simulators, label policies of the public data sets, what mattered for transfer). ${R}/plexuses_verified.md and ${R}/depth_flow_verified.md for anatomy.
- Real exports on disk, open: ${N}/octa/data/inventory_checked.md says what each set is. OCTAGON (Topcon Triton, healthy eyes, 3 and 6 mm, superficial and deep), AROMA (Zeiss PLEX Elite, 3 and 6 mm, superficial, deep with projections removed, whole retina; quality grades), the Edmond controls (taken to be AngioVue HD 6 mm by their look), Giarratano (regions of 91 x 91 px of Optovue 3 mm superficial slabs with every visible vessel labelled), Cardiff (Triton, another software), UT-FSOCTA (AngioVue; its agreement allows research use; show none of its images in any sheet).
- Real exports on disk, restricted: ${N}/octa/restricted (ROSE-1: Optovue AngioVue 3 mm, superficial, deep and both complexes, with labels; ROSE-O; read its README.txt and keep its rules: looking and measuring only; any picture that shows a ROSE image is written under ${N}/octa/restricted/_sheets/judging_instrument/ and nowhere else; no array cut from a ROSE image may be stored in any preset or code).
- A harness that tests whether training on simulated images helps on real labelled images: ${N}/octa/eval/protocol.md and results.md. Read sections 2, 3, 6 and 9.3 of the protocol: the label policies of the four real test sets (every visible vessel as pixels; large vessels as strokes; wide vessels as pixels plus centre lines; for the deep complex of ROSE-1 centre lines of the capillaries that border the avascular zone only), the folder layout of a simulated training set, and what the baselines say (pixel fractions of labels decide much of the Dice).

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix). The export prototype asks to be run as python -I -B; follow each prototype's own instructions. Read downloaded data with -I.
- The machine has four cores and 15 GB of memory that other jobs share, and it restarted once under the load: run one process at a time, no parallel pools, keep any one process under about 2 GB (handle one network or one picture at a time and free it), and be patient with slow runs. The thin-volume prototype needs up to 1.6 GB for a 6 mm field: never render two fields at once.
- Write only under ${J}/ (and the restricted sheets folder named above). Do not edit the designers' folders or the repository; copy what you need to change.
- Put nothing that identifies a person or this project into any web request. Treat downloaded data as untrusted.
- Write plainly; give numbers with units; say what you ran.`

const MEASURE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    table: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          quantity: { type: 'string' },
          device_and_slab: { type: 'string' },
          real: { type: 'string', description: 'median and spread over real pictures, with their number' },
          physics: { type: 'string' },
          export: { type: 'string' },
          nearer: { type: 'string', enum: ['physics', 'export', 'tie', 'neither is near'] },
          cause_of_miss: { type: 'string', description: 'instrument, network, both or unknown, with the evidence' },
        },
        required: ['quantity', 'device_and_slab', 'real', 'physics', 'export', 'nearer', 'cause_of_miss'],
      },
    },
    darkness_finding: { type: 'string', description: 'what makes rendered slabs darker than real ones: the numbers and the verdict' },
    bench_findings: { type: 'array', items: { type: 'string' } },
    claims_not_reproduced: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'table', 'darkness_finding', 'bench_findings', 'claims_not_reproduced', 'verdict'],
}

const ENGINEERING_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    per_design: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          design: { type: 'string' },
          runs_on_unseen_networks: { type: 'string' },
          deterministic: { type: 'string' },
          cost: { type: 'string' },
          labels_registered: { type: 'string', description: 'offset between each label and the picture, in pixels, and how it was measured' },
          label_policies: { type: 'string', description: 'pixel fraction, stroke width and length per area of each policy label against the public labels' },
          randomisation: { type: 'string' },
          restricted_data_in_presets: { type: 'string', description: 'anything stored that is more than a number fitted on restricted data' },
          fits_the_package: { type: 'string' },
          room_for_devices_and_disease: { type: 'string' },
          faults: { type: 'array', items: { type: 'string' } },
        },
        required: ['design', 'runs_on_unseen_networks', 'deterministic', 'cost', 'labels_registered', 'label_policies', 'randomisation', 'restricted_data_in_presets', 'fits_the_package', 'room_for_devices_and_disease', 'faults'],
      },
    },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'per_design', 'verdict'],
}

const TILES_SCHEMA = {
  type: 'object',
  properties: {
    tiles_dir: { type: 'string' },
    manifest_path: { type: 'string' },
    key_path: { type: 'string' },
    n_tiles: { type: 'integer' },
    how_rendered: { type: 'string' },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['tiles_dir', 'manifest_path', 'key_path', 'n_tiles', 'how_rendered', 'problems'],
}

const RATING_SCHEMA = {
  type: 'object',
  properties: {
    ratings_path: { type: 'string' },
    n_rated: { type: 'integer' },
    what_gives_simulated_images_away: { type: 'array', items: { type: 'string' } },
  },
  required: ['ratings_path', 'n_rated', 'what_gives_simulated_images_away'],
}

const SPEC_SCHEMA = {
  type: 'object',
  properties: {
    spec_path: { type: 'string' },
    panel_path: { type: 'string' },
    panel_result: { type: 'string', description: 'mean rating and share judged real for real tiles and each instrument, by slab and device' },
    decisions: { type: 'array', items: { type: 'string' }, description: 'each main decision of the specification with the design it comes from, in one sentence' },
    requirements_on_the_network: { type: 'array', items: { type: 'string' }, description: 'what the instrument needs from the capillary and layer model, each marked as met or not met by capillaries_spec.md if that exists' },
    work_packages: { type: 'array', items: { type: 'string' } },
    open_risks: { type: 'array', items: { type: 'string' } },
    questions_for_the_owner: { type: 'array', items: { type: 'string' } },
  },
  required: ['spec_path', 'panel_path', 'panel_result', 'decisions', 'requirements_on_the_network', 'work_packages', 'open_risks', 'questions_for_the_owner'],
}

const ATTACK_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    faults: {
      type: 'array',
      items: {
        type: 'object',
        properties: { severity: { type: 'string', enum: ['blocks implementation', 'will give wrong images or labels', 'will look wrong', 'unclear', 'minor'] }, where: { type: 'string' }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } },
        required: ['severity', 'where', 'fault', 'evidence', 'remedy'],
      },
    },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'faults', 'verdict'],
}

phase('Judge')
const judged = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK: prepare a blind panel on the instrument. Raters will see single en face images, some real and some rendered, without knowing which, and say how real each looks. You make the tiles and keep the key; you do not rate.
The panel holds the networks fixed and varies the instrument, so that what separates the two prototypes from real exports and from each other can be seen.
1. Networks: the 3 mm foveal networks of all three capillary designs, seeds 2001 and 57 (six networks). Render each through BOTH prototypes (copy each prototype to ${J}/panel_work/<design>/ and call it from there) with its Topcon Triton 3 mm preset and its Zeiss PLEX Elite 3 mm preset: the superficial slab and the deep slab as each device delivers it (projections removed as the preset does). Use each prototype's nominal acquisition of a good scan with its ordinary noise (no blink, no strong motion line), a different noise seed per tile, the device's own pixel grid, and for both prototypes the same rule for which vessels belong to which slab (say which; where a design's layer file cannot be read by a prototype, cut by bed label and say so). That gives 48 rendered tiles.
2. Real tiles of the same kinds at their native pixel grids: from OCTAGON (healthy eyes, Topcon, 3 mm: angio3superf.tif and angio3prof.tif of six eyes of six subjects) and from AROMA (Zeiss, 3 mm: files ending SuperficialAngioEnface__*.png and DeepAngioEnfaceProjectionRemoved__*.png of six eyes whose quality grade is good). 24 real tiles. No ROSE image and no UT-FSOCTA image in the panel.
3. Make every tile alike in format: one image per file, the same size on screen (resample with one method for real and rendered alike), no text, no border, no file name that tells the source; where real exports carry marks (logos, scale bars, annotations), crop real and rendered tiles alike so that no mark remains. Check that nothing trivial separates the groups (image size, bit depth, file size, mean grey level, histogram end points, a border, compression traces): measure these per group, equalise what an export step would equalise (for example the same file format and compression for all), and say what remains.
4. Shuffle with a fixed seed. Write the tiles to ${J}/tiles/ as tile_001.png and so on, a manifest ${J}/tiles/manifest.json that gives for each tile only its file, the kind of slab (superficial or deep) and the field (3 x 3 mm), and the key to ${J}/key/key.json (tile, real or rendered, source or instrument, preset, capillary design, eye, slab, noise seed). The key directory must hold nothing else and nothing in the tiles directory may reveal the key.
Look at a sample of your tiles before you deliver. Report how the tiles were rendered and every problem (for example a prototype that fails on a design's network: then say which and leave those tiles out).`,
    { label: 'panel:tiles', phase: 'Judge', schema: TILES_SCHEMA },
  ).then(tiles => {
    phase('Panel')
    return parallel([1, 2, 3].map(i => () => agent(
      `You are a rater in a blind panel on medical images. You have experience looking at optical coherence tomography angiography (OCTA) of the human retina and know how the exports of clinical instruments look: their noise, their sharpness, their artifacts.
The directory ${tiles ? tiles.tiles_dir : J + '/tiles'} holds en face OCTA images of the central 3 x 3 mm of the retina, one per file, and manifest.json, which says for each file whether it is a superficial or a deep slab. Some images are real exports of clinical instruments (two different instruments), some are rendered by software. You are not told how many of each. Read nothing outside that directory: no other file or folder may be opened, listed or searched, and do not look for a key.
Look at every image (open each file and view it). For each, give: a score from 0 to 100 for how likely it is a real export; a score from 1 to 10 for how natural the vessels and capillaries look as anatomy; a score from 1 to 10 for how natural it looks as a picture from an instrument (grain, sharpness of vessel edges, brightness of thin against wide vessels, background, artifacts); and in a few words what decided it. Judge each image on its own; do not assume any share of real images.
Write ${J}/ratings/rater_${i}.json: a list of {"tile": file name, "p_real": 0-100, "anatomy": 1-10, "instrument": 1-10, "why": "..."} for every tile. Then list the things that, in your eyes, give rendered images away, most telling first, separately for superficial and deep slabs, and separately what is wrong with the vessels (anatomy) and what is wrong with the picture (instrument).`,
      { label: 'panel:rater' + i, phase: 'Panel', schema: RATING_SCHEMA },
    ))).then(ratings => ({ tiles, ratings }))
  }),
  () => agent(
    `${CONTEXT}

YOUR TASK: measure both prototypes against real exports yourself.
Do not trust the designers' numbers and do not use their measuring scripts: write your own measurement code from definitions, test it on synthetic pictures whose answer you know, and apply the same code to real exports and to the renderings of both prototypes. Render both prototypes on the same networks: the stand-ins they were fitted on and, more important, the networks of the three capillary designs (3 mm at the fovea, seeds 2001 and 57; the 6 mm field of seed 2001), which neither designer saw. Use each prototype's nominal acquisition and at least three noise seeds per network. Where a prototype cannot read a design's layer file, cut slabs by bed label for both and say so.
For each device and slab that has real pictures (AngioVue 3 mm superficial, deep and both complexes on ROSE-1, and its superficial slab on the Giarratano regions; AngioVue HD 6 mm on the Edmond controls; Triton 3 and 6 mm on OCTAGON; PLEX Elite 3 and 6 mm on AROMA) measure at least:
1. Grey levels of the whole picture (percentiles, share of black and of saturated pixels) and of the avascular zone (mean, spread, share of black) relative to the plateau of wide vessels.
2. Wide vessels: apparent width, the width of their edges (10 to 90 %), plateau brightness, grain along the vessel (coefficient of variation and autocorrelation along the centre line).
3. Thin vessels: brightness of capillary ridges relative to the plateau of wide vessels, their apparent width, the contrast between a ridge and the gap beside it, and how beaded a capillary is along its course.
4. Texture: autocorrelation of the background and of the whole picture at 1, 2 and 3 pixels along rows and along columns, the radial power spectrum, the share of variance that sits in whole rows (line artifacts).
5. Between the slabs of one scan: the correlation of deep with superficial, and the copy of wide superficial vessels in the deep slab (sign and size), with and without removal of projections where both exist.
6. Artifacts: the rate of motion lines per picture with a detector that you validated on planted lines.
7. Quantities that depend on network and instrument together, by one fixed rule applied to real and rendered pictures: vessel density, skeleton length per area, the distance from background pixels to the nearest vessel, the area of the avascular zone. Give them for every capillary design times instrument, with the spread between real pictures as the scale, and say whether the choice of instrument or the choice of network moves them more.
8. The darkness: both designers find rendered slabs 30 to 40 % darker than real ones and blame the stand-in capillaries. Find the cause. Render the three designs' networks as they are, with capillary lumens scaled by 1.2, 1.35 and 1.5, and with every capillary at 5, 6, 7 and 8 um; compare the medians, the ridge brightness of item 3 and the densities of item 7 with real pictures. The verified research gives capillary lumens of 5 to 6 um in the living eye and 7 to 8.5 um in histology: say which lumen, which constant B of the overlap law and which beam width are jointly consistent with the bench measurements (Mo 2016: widening of about 5 um independent of lumen, smallest drawn width about 11 um; Su 2016) and with the ridge brightness of real capillaries, and whether the instrument or the network has to change.
9. The published bench numbers with your own phantoms (straight channels of known lumen at each preset): Su's law and its loss with sampling step, Mo's widening and smallest width, Yao 2021 for PLEX Elite, Gao's rise of noise with signal strength.
10. The flow response: the stand-ins had no speeds; the designs' networks have them where solved. Does each prototype use them, and what does a slow or unperfused capillary look like in each?
Deliver ${J}/measure.md: per device and slab a table (quantity, real with spread and number of pictures, physics, export, which is nearer, and whether a miss is the instrument's or the network's); then the darkness finding; then the bench findings; then every claim of a designer that you could not reproduce. Also ${J}/measure.json, your code under ${J}/measure_code/, and comparison sheets under ${J}/sheets/ (any sheet with a ROSE image goes to the restricted sheets folder only; none with UT-FSOCTA images).`,
    { label: 'judge:measure', phase: 'Judge', schema: MEASURE_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: try both prototypes as an engineer who would have to put one of them into the package, maintain it, and make training data with it.
Work on copies under ${J}/engineering/<design>/.
1. Run each prototype on networks its designer did not use: the three capillary designs' networks (3 mm at the fovea, the 6 mm field, a field away from the fovea, the disc field) with every preset that fits the field. Does it run, how long does it take and how much memory (run them one after the other and note the load of the machine), is the output sane (finite, the device's size and bit depth, no empty slab)?
2. Determinism: the same call twice in two fresh processes gives identical bytes? A fixed seed gives the same acquisition whatever was rendered before? Different seeds give independent noise?
3. Labels. For every label a prototype makes (exact lumen, centre lines, visible vessels, the policies of the public data sets, artery/vein, bed, avascular zone, artifact maps): is it registered to the picture? Measure the offset in pixels (render without noise and correlate label and picture at shifts; check both axes and the flip). When B-scans are displaced by motion, does the label follow the picture, and is that stated? Is the label of visible vessels what is in fact above the noise (compare with the vessels that a simple detector finds in many noise seeds of one scene)? For the policy labels compare pixel fraction, stroke width and labelled length per area with the public labels themselves, measured by you: Giarratano (open), the OCTA-500 copy named in the harness protocol (provisional), ROSE-1 thick and thin labels of the superficial complex and the deep-complex label that marks only the capillaries around the avascular zone (restricted: numbers only). Write the labels of one scene in the folder layout of the harness (protocol section 6) and run its check (--check-only) on it.
4. Read the code: size, dependencies, structure, numerical fragility, caches and hidden state, what would break if the network format gained columns. Is anything stored in a preset or in code that is more than a number fitted on a restricted set (ROSE) or on a set that may not be redistributed (OCTAGON is CC BY-NC; UT-FSOCTA has a research-only agreement): a patch of background, a noise sample, a texture, a measured histogram that could be turned back into an image? Numbers are allowed with a citation; arrays cut from images are not.
5. Parameters: how many, how many have a published source, how many were fitted and on what, how many were set by eye; which fitted parameters are not identifiable (several fitted on one number).
6. Randomisation for training data: what each prototype varies, over what ranges, from what source. Draw 30 randomised acquisitions of two networks with each and compare the spread of a few statistics (median grey, background level, sharpness, line artifacts) with the spread between real pictures of the same device: too narrow, too wide, or about right?
7. Fit with the package (CLAUDE.md: code style, type hints, data-use rules, the pattern of the existing validation harness where an observation model draws a network the way an expert labels a photograph) and what tests could hold each part. Cost of a data set of 10,000 scans with all labels: time, disk, what dominates.
8. Room for later: another device (Heidelberg Spectralis, Zeiss Cirrus), another field or resolution, disease (capillaries without flow, slow flow, microaneurysms), a volume as output instead of slabs.
Deliver ${J}/engineering.md with a section per prototype and a comparison table, and say which parts of which prototype you would build on.`,
    { label: 'judge:engineering', phase: 'Judge', schema: ENGINEERING_SCHEMA },
  ),
])

const panel = judged[0]
const measure = judged[1]
const engineering = judged[2]

phase('Synthesis')
const spec = await agent(
  `${CONTEXT}

YOUR TASK: write the one specification of the instrument model that will be implemented, from the two designs and the evidence on them.
Evidence produced by independent judges:
- ${J}/measure.md and measure.json: both prototypes measured against real exports with one independent code, on networks neither designer saw. Summary: ${JSON.stringify(measure)}
- ${J}/engineering.md: both prototypes run on unseen networks, their labels checked, their code read and costed. Summary: ${JSON.stringify(engineering)}
- A blind panel that held the networks fixed and varied the instrument: tiles in ${J}/tiles/, the key in ${J}/key/key.json, three raters' scores in ${J}/ratings/. What the tile maker and raters returned: ${JSON.stringify(panel)}
First score the panel yourself from the ratings and the key: for real tiles and each instrument, by slab, device preset, capillary design and rater: mean probability of being real, share scored above 50, the anatomy and instrument scores, and the reasons raters gave, sorted into faults of the vessels and faults of the picture. Write ${J}/panel.md. A panel of three raters who are AI vision models is weak evidence: say what it supports and what it does not.
Then read both designs in full (design.md of each, their code where the text is unclear, their own lists of weaknesses), read ${D}/capillaries_spec.md if it exists (the network and the layer model the instrument will be given; if it does not exist yet, use what the three capillary designs deliver and mark the interface as provisional), and write ${D}/instrument_spec.md, a specification that an engineer can implement without the designs at hand:
 1. What is built: modules and their public functions with types; what a scene, an acquisition and a preset are; what is deterministic and what a seed fixes.
 2. Input: the network and the layer model, exactly which columns and surfaces are read; what is required of them (extent beyond the field, segment length, lumens, speeds).
 3. The chain from network to exported picture, step by step, with every parameter, its value per device and its source, each step taken from the design that does it better by the evidence. Decide in particular: a thin volume or layers in the plane; where the saturating law sits and with which constants, so that the bench widening and the brightness of real capillaries both hold; the noise of static tissue; replicas and their removal; motion; the display step.
 4. Device presets: which devices and fields, on which real pictures each number was fitted and how the fit is repeated; nothing but numbers may come from restricted pictures, and each such number carries its citation.
 5. Randomisation for training data: what varies, the distributions and their sources, how the spread compares with real pictures.
 6. Labels: every label with an exact definition in the geometry of the picture, the rule for what counts as visible, the policy labels with the numbers of the public labels they imitate, and how labels follow displaced B-scans.
 7. The data set command: what one call writes (pictures, labels, tables, a data dictionary), including the folder layout that the evaluation harness reads (protocol section 6), so that a set can be tested without conversion.
 8. A table of targets with the definition by which each is measured on real and rendered pictures alike and a tolerance, and which of them neither prototype met. No composite realism score.
 9. Tests: invariants in a form that can be coded (registration of labels, determinism, conservation of what must not change, bench phantoms).
 10. Work packages in an order that can be built and tested piece by piece, with files, inputs, outputs and tests; say which can be built in parallel.
 11. Open risks, and questions that only the owner of the project can answer.
For every decision say which design it comes from and what evidence decided it; where the evidence does not decide, choose the simpler option and say so. Do not average the designs: pick. Anything new that neither prototype showed is marked as untested. List separately what the instrument requires of the network and the layer model, and for each requirement whether ${D}/capillaries_spec.md meets it.`,
  { label: 'synthesis:spec', phase: 'Synthesis', schema: SPEC_SCHEMA },
)

phase('Attack')
const attack = await agent(
  `${CONTEXT}

YOUR TASK: break a specification before it is implemented.
${D}/instrument_spec.md was written from two designs (${D}/physics, ${D}/export) and from the judges' evidence (${J}/measure.md, ${J}/engineering.md, ${J}/panel.md). Assume it has faults that would cost days if found during implementation. Look for:
- steps that cannot be implemented as written (undefined quantities, parameters without value, an order of steps that does not compose, a function whose inputs are not available at that point);
- contradictions with the verified research (${R}/imaging_verified.md) and with the judges' measurements: a target that the chosen chain cannot meet by construction, a constant taken from a designer that the judges did not reproduce, two fitted parameters that only one number constrains;
- parts where the two designs were glued together whose assumptions do not fit (for example the signal law of one with the noise of the other, or a display step fitted behind a different chain): check by running the prototype pieces together where you can;
- labels that would not be registered to the picture, or that a network could learn from a trace the instrument leaves (a label that reveals the noise seed, a border, a constant offset);
- conflicts with the network and layer model that the capillary specification delivers (${D}/capillaries_spec.md if it exists, else the three capillary designs), with the package (CLAUDE.md: data-use rules, no composite score, code style) and with the evaluation harness (${N}/octa/eval/protocol.md section 6);
- cost: a data set of 10,000 scans; memory at 6 mm;
- tests that could pass with a wrong implementation, and targets without a definition.
For each fault give the place, the evidence (what you ran or read) and a remedy. Write ${J}/spec_attack.md.
The author's summary of the specification, for orientation only: ${JSON.stringify(spec)}`,
  { label: 'attack:spec', phase: 'Attack', schema: ATTACK_SCHEMA },
)

const revised = await agent(
  `${CONTEXT}

YOUR TASK: answer an attack on a specification and put the specification into its final form.
${D}/instrument_spec.md is the specification of the OCTA instrument model, written from two designs and from independent evidence (${J}/measure.md, ${J}/engineering.md, ${J}/panel.md). An independent reader tried to break it: ${J}/spec_attack.md. The faults: ${JSON.stringify(attack)}
For each fault: check it (run or read what it cites). If it is real, change the specification so that the fault is gone, and say in ${J}/spec_answers.md what you changed; if it is not real, say why with the evidence. Do not weaken a target to make a fault disappear; where a target cannot be met by the chosen chain, say so in the specification and in the list of open risks. If ${D}/capillaries_spec.md exists now and did not when the specification was written, bring the interface into line with it and list what still does not fit. Then read the specification once more from the first line as the engineer who has to implement it tomorrow, and fix what is still unclear. Keep the earlier version as ${D}/instrument_spec_v1.md.`,
  { label: 'synthesis:final', phase: 'Attack', schema: SPEC_SCHEMA },
)

return { measure, engineering, panel, spec, attack, revised }