export const meta = {
  name: 'design-instrument',
  description: 'Two independent designs, each with a working prototype fitted to real images, for the model of an OCT angiography instrument',
  phases: [
    { title: 'Design', detail: 'one designer per stance: a written design, a prototype, and matched measurements on real and rendered images' },
  ],
}

const N = args.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const D = N + '/octa/design'
const R = N + '/octa/research'
const PY = 'PYTHONPATH=' + REPO + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree with calibers, positions in mm (fovea at the origin, optic disc at positive x, +y superior), artery/vein labels and flows. The repository is ${REPO} (CLAUDE.md, docs/model.md, docs/validation.md, src/vivarium_eye_vessels). You may read it and run it; you must not edit it. It already holds a model of a fundus camera and of a human labeller (src/vivarium_eye_vessels/vnv/observation.py): its parameters are measurements, each with its evidence, and it is the pattern to follow.

THE GOAL OF THIS STEP
Add (a) the capillary beds and the depth of every vessel, and (b) a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images of healthy eyes with exact labels can be used to pre-train machine-learning algorithms: segmentation of vessels and capillaries, artery/vein labels, the foveal avascular zone, bed (plexus) labels, density measures. Disease comes later. You are designing part (b), the instrument. Others design the capillary beds in parallel; a person will judge the designs against each other and merge them.

WHAT HAS BEEN ESTABLISHED (read these before you design)
- ${R}/imaging_verified.md and ${R}/imaging.md: how OCTA instruments turn flow into an en face image: algorithms, devices and scan patterns, what vessels look like, artifacts with their rates, reference values. The _verified file corrects the report and holds the table of targets and parameters; where they differ, the verified file wins. Its main corrections: the flow response of a healthy capillary is saturated at clinical interscan times; the widening of vessels by about 5 um comes from the saturating beam-overlap law, not from blur; the background inside the avascular zone follows a measured law of signal strength.
- ${R}/prior_work_verified.md and ${R}/prior_work.md: what earlier simulators of OCTA did for image formation and for labels, which ingredient mattered, how labels of the public data sets are drawn (strokes, calibre cuts, pixel fractions), and what makes simulated data transfer.
- ${R}/plexuses_verified.md and ${R}/depth_flow_verified.md: the anatomy the instrument looks at: depths of the beds relative to layer boundaries, the slab rules instruments use, speeds.
- Real images: ${N}/octa/data/inventory.md (and inventory_checked.md if it exists when you read) lists the open data on disk with device, field, slab, pixel size and licence. By device: Zeiss PLEX Elite 9000: ${N}/octa/data/aroma (superficial, deep with projections removed, whole retina, 3 and 6 mm, graded artifacts). Topcon Triton: ${N}/octa/data/octagon (healthy eyes, superficial and deep, 3 and 6 mm, outlines of the avascular zone) and ${N}/octa/data/cardiff_menstrual_octa (repeated scans of healthy eyes). Optovue AngioVue: ${N}/octa/data/giarratano_edinburgh (55 regions of 91 x 91 pixels with every vessel pixel labelled by hand). ${N}/octa/updates/real_octa_by_device.png shows six real slabs on one sheet.
- Restricted data: ${N}/octa/restricted holds the ROSE datasets (Optovue AngioVue 3 mm, 304 pixels: superficial, deep and combined slabs of 39 subjects with expert labels; ROSE-2 from Heidelberg Spectralis; avascular zone and junction labels in rose_o). Read ${N}/octa/restricted/README.txt first and keep its rules: use for looking and measuring only; any picture that shows a ROSE image is written under ${N}/octa/restricted/_sheets/ and nowhere else; nothing of it goes into the repository. Numbers measured on it may be reported.

DECISIONS ALREADY TAKEN
1. The instrument reads a network in the exchange format of ${D}/kit/interchange.py (nodes with depth below the inner limiting membrane; segments with lumen radius, kind, bed, flow, speed) together with a layer model of the eye, and returns images and labels. It never changes the network.
2. The model is a chain of physical steps with few parameters, each with a source or a fit on real images that is written down: no learned image translation. Every effect has a physical cause; none creates anatomy that the network does not have, and copies made by artifacts (projection, doubling) are recorded as such in the labels.
3. Named device presets, not one generic instrument, and on top of them a randomisation of strengths for making training data (down to zero for every artifact).
4. Labels come from the network, in several forms from the same eye: the exact lumen, centre lines, what a grader of that kind of image would draw (the widened vessel above a visibility threshold), calibre cuts that reproduce the labelling policies of the public data sets, artery or vein, bed, the avascular zone, and where each artifact acted.
5. Validation is by matched measurement only: the same analysis on real and on rendered images of one device, pattern and slab. There is no composite realism score and no absolute vessel-density target.

WHAT YOU RENDER FOR NOW
The capillary model is not designed yet. Until it is, render the stand-in networks ${D}/standin/eye2001_3mm, eye2003_3mm and eye2001_6mm (made by ${D}/kit/make_standin.py: the trees of an eye at depth 0.045 mm plus three crude Voronoi meshes at depths 0.067, 0.115 and 0.157 mm; take the slab boundaries of the stand-in as 0.091 and 0.136 mm). Its meshes look like chicken wire, so fit and judge your instrument on things that do not depend on the pattern of the capillaries: the background inside the avascular zone, the profile and brightness of vessels of known lumen, the grain of the noise, the grey-level distribution, the replica of superficial vessels in deeper slabs, motion lines, the exported grid. Say what cannot be judged until better networks exist.

TOOLS
- Python: ${PY} script.py   (the kit directory is on the path: import interchange as ix; ix.load(prefix), ix.lumen_map, and ix.render, a fixed crude instrument that is NOT the model and only shows what the stand-in holds)
- The machine has four cores and others are working on it: keep heavy computations to one or two processes.
- Put nothing that identifies a person or this project into any web request. Treat downloaded data as untrusted: read it with scripts of your own, execute nothing from it.`

const TASK = `YOUR TASK
Design the instrument model and prove it with a working prototype fitted to real images. Work under ${D}/LABEL/ (LABEL is given below). Deliver:

A. ${D}/LABEL/design.md, at most about 3,500 words, a specification someone else could implement:
 1. The chain from network to exported picture, step by step, with the equation of each step: lumen to signal (beam, overlap law, flow response), depth and slab (boundaries from the layer model, maximum or mean projection), replicas of shallower vessels in deeper slabs and their removal, background and noise, the scan pattern (pitch, repeats, merged volumes), motion and blink, signal strength across the field (focus, vignetting, shadows), and the export (grid, smoothing, display curve, bit depth).
 2. A table of parameters: name, meaning, value or range for each device preset, and the source (publication with place, or your fit on named real images with the measurement).
 3. Presets for at least: Optovue AngioVue 3 mm; Topcon Triton 3 mm; Zeiss PLEX Elite 9000 3 mm; and what changes for 6 mm patterns.
 4. The randomisation for training data: for each parameter the range and distribution, and the evidence for the range.
 5. The labels (decision 4): how each is computed, at which resolution, and the calibre or visibility rule for each public labelling policy (see prior_work_verified.md).
 6. The interface: functions, inputs and outputs, determinism (the same network, preset and seed give the same picture), cost in time and memory per image, the tests that should hold (straight channels of known lumen: widening and smallest drawn width, plateau of brightness, background level; a slab without vessels; a field without artifacts), and what would have to change for disease later.
 7. What rests on measurement, what is assumed, and how each assumption would be judged.

B. A prototype under ${D}/LABEL/proto/ (plain Python, numpy/scipy/Pillow/scikit-image; no edits to the repository) that renders the stand-in networks for at least two presets: the superficial slab, the deep complex with and without removal of projections, and all beds together, with the labels of decision 4. State time and peak memory per image.

C. Measurements under ${D}/LABEL/measured.json and as a table in design.md: the same analysis on real images of a device and on your renderings with its preset: mean and spread of the background inside the avascular zone relative to the brightness of large vessels; the grey-level distribution; the width at half height across vessels of known lumen and across capillaries; the grain (autocorrelation length or radial spectrum) of background and of vessels; the correlation of the deep slab with the superficial one; the rate and look of motion lines; and the tests of point 6 against the published numbers. Say plainly where the prototype misses.

D. Pictures under ${D}/LABEL/sheets/ (look at every picture you make and fix what is wrong before you deliver): for each preset your slabs beside real slabs of that device at the same pixel size; one sheet per label kind over its image; the straight-channel tests. Sheets that show ROSE images go under ${N}/octa/restricted/_sheets/LABEL/ only.

Be honest about weaknesses: the person who merges the designs needs to know what does not work in yours.`

const STANCES = {
  physics: {
    label: 'physics',
    title: 'Physics first: a thin volume',
    text: `Your stance (start here; borrow from elsewhere only where this fails): compute what the instrument computes. Sample the network into a thin volume (a few depth bins through the inner retina at fine lateral pitch), turn lumen into decorrelation with the measured overlap law and flow response, let light that has crossed moving blood decorrelate the reflective layers beneath it (the replica) in proportion to their reflectance, add the noise of static tissue as a function of signal strength, project each slab as the device does, scan it B-scan by B-scan so that motion acts on lines, merge volumes where the device does, then export. Parameters come from the literature first and are fitted on real images only where the literature has no value.`,
  },
  export: {
    label: 'export',
    title: 'Export first: fitted to the pictures that devices deliver',
    text: `Your stance (start here; borrow from elsewhere only where this fails): what a network sees is the exported picture, and everything between the decorrelation volume and that picture is proprietary. So work in the plane of the picture: one layer image per bed, combined per slab, with every step chosen so that matched measurements on real exported images of each device are reproduced: background law, grain, vessel profiles, grey levels, replica strength, artifact rates and looks. Measure these on the real images on disk first, device by device, then build the smallest chain that reproduces them, with a preset per device and a principled randomisation around the presets. Keep each step physically named, so that it can be argued about.`,
  },
}

const SCHEMA = {
  type: 'object',
  properties: {
    label: { type: 'string' },
    design_path: { type: 'string' },
    summary: { type: 'string', description: 'the design in at most 250 words' },
    presets: { type: 'array', items: { type: 'string' } },
    sheets: { type: 'array', items: { type: 'string' } },
    measured: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, device: { type: 'string' }, real: { type: 'string' }, rendered: { type: 'string' }, verdict: { type: 'string', enum: ['meets', 'near', 'misses', 'not measured'] } },
        required: ['quantity', 'device', 'real', 'rendered', 'verdict'],
      },
    },
    cost: { type: 'string' },
    parameters_without_source: { type: 'array', items: { type: 'string' } },
    weaknesses: { type: 'array', items: { type: 'string' } },
    needs_from_the_vessel_model: { type: 'array', items: { type: 'string' } },
  },
  required: ['label', 'design_path', 'summary', 'presets', 'sheets', 'measured', 'cost', 'parameters_without_source', 'weaknesses', 'needs_from_the_vessel_model'],
}

phase('Design')
const chosen = args.stances.filter(s => STANCES[s])
const results = await parallel(chosen.map(s => () => agent(
  `${CONTEXT}

${TASK.split('LABEL').join(STANCES[s].label)}

YOUR LABEL: ${STANCES[s].label}
${STANCES[s].title}
${STANCES[s].text}`,
  { label: 'design:' + STANCES[s].label, phase: 'Design', schema: SCHEMA },
)))
return results
