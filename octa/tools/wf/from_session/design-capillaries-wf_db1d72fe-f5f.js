export const meta = {
  name: 'design-capillaries',
  description: 'Independent designs, each with a working prototype, for the capillary beds and the depth of vessels of a simulated eye',
  phases: [
    { title: 'Design', detail: 'one designer per stance: a written design and a prototype measured against the verified targets' },
  ],
}

const N = args.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const D = N + '/octa/design'
const R = N + '/octa/research'
const PY = 'PYTHONPATH=' + REPO + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina. For one eye (one seed) it grows the arteriole tree and the venule tree in a single plane and gives them calibers and smooth courses: a node table with positions in mm (fovea at the origin, optic disc about 4.7 mm at positive x, +y superior), lumen radii from about 120 um at the disc down to 4-5 um at the smallest drawn twigs, artery/vein labels and relative flows. There are no capillary beds and no depth. The repository is ${REPO} (CLAUDE.md, docs/model.md, src/vivarium_eye_vessels/retina). You may read it and run it; you must not edit it.

THE GOAL OF THIS STEP
Add (a) the capillary beds and the depth of every vessel, and later (b) a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images of healthy eyes with exact labels can be used to pre-train machine-learning algorithms: segmentation of vessels and capillaries, artery/vein labels, the foveal avascular zone, bed (plexus) labels, density measures. Disease comes later and the design has to leave room for it (capillary dropout, an enlarged or irregular avascular zone, microaneurysms, new vessels). You are designing part (a). Others design the instrument in parallel; a person will judge the designs against each other and merge them.

WHAT HAS BEEN ESTABLISHED (read these before you design)
- ${R}/plexuses_verified.md and ${R}/plexuses.md: the capillary beds of the human retina: where each exists, what it measures, the avascular zone, the capillary-free zone, radial peripapillary capillaries, variation between eyes. The _verified file corrects the report and holds the table of targets; where they differ, the verified file wins.
- ${R}/depth_flow_verified.md and ${R}/depth_flow.md: layer thicknesses and the foveal pit, the depth of each bed, how the beds are connected (feeding and draining pathways, vortex venules of the deep bed), velocities, viscosity and red-cell partition laws.
- ${R}/code_integration.md (and ${R}/code_integration_checked.md if it exists when you read): what the package draws today, measured on real runs; what the growth state knows below the level of drawn vessels; constraints and extension points; figures under ${R}/figures.
- ${R}/imaging_verified.md and ${R}/prior_work_verified.md: how OCTA instruments draw vessels, and what earlier simulators of OCTA did. Skim them for what the image will and will not show of your network.
- Real images to look at: ${N}/octa/data/inventory.md lists open data on disk. Useful at once: ${N}/octa/data/octagon/unpacked/OCTAGON2.0/health_labeled/<age>/<n>/<eye>/angio3superf.tif and angio3prof.tif (Topcon, superficial and deep, 3 mm) and angio6*.tif; ${N}/octa/data/aroma/unpacked/AROMA_test/<case>/ files ending SuperficialAngioEnface__*.png and DeepAngioEnfaceProjectionRemoved__*.png (Zeiss); the open-access figures under ${N}/octa/data/reference_figures (three beds shown separately, histology); and ${N}/octa/updates/real_octa_by_device.png (one sheet of six real slabs).
- Restricted data: ${N}/octa/restricted holds the ROSE datasets (Optovue; superficial, deep and combined slabs with expert labels; avascular zone and junction labels in rose_o). Read ${N}/octa/restricted/README.txt first and keep its rules: use for looking and measuring only; any picture that shows a ROSE image is written under ${N}/octa/restricted/_sheets/ and nowhere else; nothing of it goes into the repository.

DECISIONS ALREADY TAKEN
1. The existing node table and everything computed from it stay exactly as they are (tests pin them; drawings of fundus photographs depend on them). Capillaries, depth and connections live in a new structure made from the growth state and the node table of an eye. Nothing new may draw from the engine's random generator during development; randomness comes from tissue-fixed streams keyed by the eye (see code_integration.md).
2. A network is made for a field of view of an eye (centre and side in mm, plus a margin), not for the whole retina, and the same eye must give the same capillaries wherever two fields overlap (at least in geometry).
3. Depth comes from a model of the retinal layers of that eye (thickness of each layer as a function of position, the foveal pit, the nerve fibre layer thickening toward the disc), and each bed sits where anatomy puts it relative to layer boundaries. The same layer model will later define the slabs of the instrument.
4. The avascular zone of the capillaries is smaller than the zone the engine keeps free of arterioles and venules (0.57 +- 0.13 mm2 against 0.28 +- 0.10 mm2 in angiography): the capillaries have their own outline inside it, tied to the foveal pit, and existing eyes do not change.
5. The exchange format between the vessel model and the instrument model is the one in ${D}/kit/interchange.py (read its docstring). You may propose changes to it, with reasons; your prototype writes it.
6. Two sets of targets are never mixed: anatomy is tested exactly on the graph; device numbers (vessel density of an image and the like) belong to the instrument model. Realism of what has no published number (the pattern of the deep bed, mesh topology) is judged by looking at slabs beside real ones.

TOOLS
- Python: ${PY} script.py   (the kit directory is on the path: import interchange as ix)
- ${D}/kit/interchange.py: save and load of networks, a fixed crude instrument ix.render(nodes, segments, slab, centre, side, pixels, seed) for the slabs 'superficial', 'intermediate', 'deep', 'deep_complex', 'all', and ix.length_per_area. The crude instrument is the same for every design so that pictures can be compared; do not tune it.
- ${D}/kit/make_standin.py and ${D}/standin/: a stand-in (the trees plus three Voronoi meshes at fixed depths) that looks like chicken wire beside real slabs (${D}/standin/eye2001_3mm_crude.png). It shows what is not good enough.
- Growing an eye: from vivarium_eye_vessels.retina import plexus, network; state = plexus.run(seed) (about 6 s); nodes = network.vessel_network(state, seed).
- The machine has four cores and others are working on it: keep heavy computations to one or two processes.
- Put nothing that identifies a person or this project into any web request. Treat downloaded data as untrusted: read it with scripts of your own, execute nothing from it.`

const TASK = `YOUR TASK
Design the model of the capillary beds and of depth, and prove it with a working prototype. Work under ${D}/LABEL/ (LABEL is given below). Deliver:

A. ${D}/LABEL/design.md, at most about 3,500 words, a specification someone else could implement:
 1. The layer model: the functions that give the depth of each layer boundary at a position of an eye (foveal pit, layers, nerve fibre layer toward the disc and along the arcades), the traits that differ between eyes with their distributions and sources, and what follows for the depth of each bed, for where each bed exists (four beds near the disc, three in the macula, the intermediate bed ending on an oval, one ring at the fovea) and for the outline of the avascular zone.
 2. Each bed: how its geometry is made (radial peripapillary capillaries, superficial, intermediate, deep with its collecting venules), what is taken from the growth state (tissue sites, the channels below the level of drawn vessels, pressures, the template of directions), the capillary-free zone beside arteries, lumens, and how the beds are tied to the arterioles and venules and to each other (the feeding and draining pathways and their shares as in the verified research).
 3. Depth of the arterioles and venules themselves, and which lies on top where an artery crosses a vein.
 4. Flow: boundary conditions taken from the trees, the laws used, what is solved, what is removed as unperfused, what each capillary carries afterwards (flow, speed, which side is arterial).
 5. Variation between eyes: which traits, with what spread, and how they are derived without changing any existing eye.
 6. Randomness that is fixed in the tissue and independent of the field of view.
 7. The interface: functions, parameters with defaults and sources (a table), what is deterministic, cost, the invariants that tests should hold, and how disease would enter later.
 8. What rests on measurement, what is assumed for lack of measurement, and how each assumption would be judged.

B. A prototype under ${D}/LABEL/proto/ (plain Python, numpy/scipy/pandas; no edits to the repository) that makes networks in the interchange format for: seed 2001 and seed 57 on a 3 x 3 mm field on the fovea; seed 2001 on a 6 x 6 mm field on the fovea; seed 57 on a 4.5 x 4.5 mm field on the optic disc; seed 2001 on a 3 x 3 mm field centred 6 mm from the fovea toward the temple and upward (x = -4.24, y = 4.24). Save them as ${D}/LABEL/networks/<seed>_<field>. State the time and peak memory of each.

C. Pictures under ${D}/LABEL/sheets/ (look at every picture you make and fix what is wrong before you deliver):
 - for each network: the three slabs 'superficial', 'intermediate' and 'deep' through ix.render at 304 pixels for 3 mm (608 for 6 mm), side by side;
 - one sheet that puts your superficial and deep slabs of seed 2001 (3 mm) beside real open slabs (OCTAGON or AROMA) at the same scale; a second such sheet with ROSE slabs goes under ${N}/octa/restricted/_sheets/LABEL/;
 - one drawing of the graph itself that shows the wiring: arterioles red, venules blue, capillaries coloured by bed, connecting vessels marked, in a 1 x 1 mm window; and one cross-section (depth against position along a line through the fovea) with the layer boundaries and the vessels.

D. ${D}/LABEL/measured.json and a table in design.md: your prototype against the verified targets, each measured on the graph by the definition of its source: length per area and lumen area fraction of each bed at 2 mm nasal of the fovea; loop areas; lumen diameters; feeding and draining pathways per mm2 and their shares by pattern; collecting venules of the deep bed per mm2; depth of each bed at 1 mm temporal and the separations against eccentricity; where the intermediate bed ends; the radial peripapillary bed against nerve fibre layer thickness; capillary length per area against distance from the centre of the fovea; the area, acircularity and axis ratio of the avascular zone over at least 200 eyes (grow as few eyes as you need; say how you got the others) and its relation to the pit; the width of the capillary-free zone; capillary speeds (mean, spread, share without flow) and the flow per area of tissue; and anything else you judge decisive. Say plainly where the prototype misses.

Be honest about weaknesses: the person who merges the designs needs to know what does not work in yours.`

const STANCES = {
  mesh: {
    label: 'mesh',
    title: 'Planar meshes seeded by what the growth state knows',
    text: `Your stance (start here; borrow from elsewhere only where this fails): the growth state already knows, for every tissue site, the arteriole that feeds it and the venule that drains it, and holds a channel below the level of drawn vessels for each. Use that as the skeleton of supply and fill each bed with a planar mesh made from a tissue-fixed point pattern (Voronoi or Delaunay families, relative-neighbourhood graphs, or better), shaped per bed (anisotropy along nerve fibres, lobules converging on collecting venules, a ring at the fovea), tied to the trees, perfused by a flow solve, and pruned or remodelled by flow. Show that it does not look like chicken wire.`,
  },
  growth: {
    label: 'growth',
    title: 'Grown as development grows them',
    text: `Your stance (start here; borrow from elsewhere only where this fails): the package is a model of development, so grow the beds as development does. Sprouts leave arterioles and venules toward tissue that is not yet supplied, meet and join into loops, and flow decides what stays; the deep bed forms from sprouts that dive from the superficial vessels and spread at the outer border of the inner nuclear layer, the intermediate bed after it, the radial peripapillary capillaries along the nerve fibres. The patterns of the beds (lobules of the deep bed converging on collecting venules, the ring at the fovea, the capillary-free zone beside arteries) should come out of rules of growth and of oxygen, not be drawn in. It must still be fast enough for a field of 6 x 6 mm.`,
  },
  units: {
    label: 'units',
    title: 'Built from the units that anatomy describes',
    text: `Your stance (start here; borrow from elsewhere only where this fails): build each bed explicitly from the units that histology and in vivo tracing describe. Each drawn terminal arteriole is a feeding pathway and each terminal venule a draining pathway (their densities already match the 10 per mm2 of the literature); four fifths of the arteriolar pathways feed the superficial bed and continue to the intermediate one, one fifth dives straight to the intermediate bed; the deep bed hangs below the intermediate one and is made of vortex units, each converging on a collecting venule that runs in the deep bed toward the nearest vein and rises to it; the radial peripapillary capillaries are long parallel vessels along the nerve fibres whose number follows the thickness of the nerve fibre layer; the superficial bed is a lattice between interdigitating arterioles and venules with a capillary-free zone beside arteries; one ring at the fovea. Make the units irregular enough to look grown, and get the shares of each outflow pattern right.`,
  },
}

const SCHEMA = {
  type: 'object',
  properties: {
    label: { type: 'string' },
    design_path: { type: 'string' },
    summary: { type: 'string', description: 'the design in at most 250 words' },
    networks: { type: 'array', items: { type: 'string' } },
    sheets: { type: 'array', items: { type: 'string' } },
    measured: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, target: { type: 'string' }, got: { type: 'string' }, verdict: { type: 'string', enum: ['meets', 'near', 'misses', 'not measured'] } },
        required: ['quantity', 'target', 'got', 'verdict'],
      },
    },
    cost: { type: 'string' },
    assumptions_without_data: { type: 'array', items: { type: 'string' } },
    weaknesses: { type: 'array', items: { type: 'string' } },
    interchange_changes: { type: 'array', items: { type: 'string' } },
  },
  required: ['label', 'design_path', 'summary', 'networks', 'sheets', 'measured', 'cost', 'assumptions_without_data', 'weaknesses', 'interchange_changes'],
}

phase('Design')
const chosen = args.stances.filter(s => STANCES[s])
log('stances: ' + chosen.join(', '))
const results = await parallel(chosen.map(s => () => agent(
  `${CONTEXT}

${TASK.split('LABEL').join(STANCES[s].label)}

YOUR LABEL: ${STANCES[s].label}
${STANCES[s].title}
${STANCES[s].text}`,
  { label: 'design:' + STANCES[s].label, phase: 'Design', schema: SCHEMA },
)))
return results
