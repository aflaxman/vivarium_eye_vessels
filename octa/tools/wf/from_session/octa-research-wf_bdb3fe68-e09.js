export const meta = {
  name: 'octa-research',
  description: 'Literature research for the OCTA extension: each topic researched from primary sources, then checked by an independent reader',
  phases: [
    { title: 'Research', detail: 'one researcher per topic, numbers traced to sources that were opened' },
    { title: 'Verify', detail: 'an independent reader re-opens the sources of the numbers that matter' },
  ],
}

const N = args.scratch
const DIR = N + '/octa/research'

const RULES = `You are doing research for a software project that simulates the blood vessels of the healthy human retina. Today it grows, for one eye, the arteriole tree and the venule tree in a single plane: a graph with positions in mm (fovea at the origin, optic disc about 4.7 mm nasal), lumen diameters from about 240 um at the disc down to about 8-10 um at the smallest twigs, artery/vein labels and relative flows. The tissue sites it supplies are 0.2 mm apart (0.12 mm in the macula), so there is no capillary mesh, and every vessel has depth 0. The next step is to add (a) the capillary plexuses and the depth of every vessel and (b) a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images of healthy eyes, with exact labels, can be used to pre-train machine-learning algorithms (vessel and capillary segmentation, artery/vein labelling, foveal avascular zone, density measures). Disease is out of scope for now. An earlier pass of research covered the large vessels as seen in fundus photographs; do not repeat it.

Your findings set the numbers this model is built to and tested against. Rules:
1. Every number must come from a source that you opened in this session. Give value, unit, spread (SD, range or CI), n, who was measured (species, age, healthy or not), how (histology with stain and any correction for shrinkage, confocal microscopy, adaptive optics, OCTA device and algorithm and scan size), where in the retina (eccentricity, layer), and the exact place in the source (table, figure or section). Say whether you read the full text or only the abstract.
2. Never fill a gap from memory. A value that you remember but could not open a source for goes in a separate list 'remembered, not verified'.
3. Prefer primary measurements to reviews; use reviews to find them. Where sources disagree, give both and say why they may differ (method, device, definition). Mark every value that comes from an animal.
4. Keep the 'vessel density' or 'perfusion density' of OCTA (a property of a device's image after blur and thresholding) apart from anatomical quantities (lumen area fraction, vessel length per area, intercapillary distance).
5. Tools: the PubMed tools (load their schemas with ToolSearch, query "select:mcp__PubMed__search_articles,mcp__PubMed__get_article_metadata,mcp__PubMed__get_full_text_article,mcp__PubMed__find_related_articles,mcp__PubMed__lookup_article_by_citation,mcp__PubMed__convert_article_ids"), WebSearch and WebFetch (load them with ToolSearch if they are not already available to you). Open full texts where they are free (PubMed Central, publisher open access, arXiv, bioRxiv). Follow the instructions the tools give for citing them.
6. Put nothing that identifies a person or this project into a search query or a request.
7. Log every search: tool, query, number of results, which results you opened.
8. Work in passes and save as you go: write your notes into the report file from the start and extend it, so that nothing is lost if you run out of room. Read abstracts first; read in full the fifteen to thirty papers that carry the numbers.`

const DELIVER = (key) => `DELIVER
- ${DIR}/${key}.md: the report. Sections: (1) an answer to each question above with numbers and their sources; (2) a table 'targets': quantity | value | spread | n | where in the retina | method | source and place in it | how the same quantity is measured on a simulated vessel graph (exactly, from geometry) and, where the source measured an image, on a simulated image treated the same way; (3) what is unknown or disputed and how much it matters for a simulation; (4) remembered, not verified.
- ${DIR}/${key}.sources.json: a JSON list, one object per source that you used: {"citation": "authors, year, title, journal, volume, pages", "doi": "", "pmid": "", "url": "", "read_as": "full text" | "abstract" | "secondary", "topic": "${key}", "what_it_says": "one to three sentences with the numbers that we use"}.
- ${DIR}/${key}.searches.json: a JSON list, one object per search: {"tool": "", "query": "", "results": 0, "opened": ""}.
Then return the summary asked for: the headline in at most 150 words, the twenty to thirty numbers that matter most (each with its source in short form and how sure it is), what is disputed or unknown, and what follows for the design of the model.`

const TOPICS = {
  plexuses: {
    title: 'The capillary plexuses of the human retina: where they are and what they measure',
    claims: 30,
    brief: `QUESTIONS
A. Plexuses and where each exists. How many vascular plexuses does the human retina have at each location (around the optic disc, along the arcades, macula, parafovea, the edge of the foveal avascular zone, mid-periphery, far periphery)? The names in use (RPCP, SVP, ICP, DCP; SVC and DVC; SCP, MCP, DCP), the retinal layers in which each lies, where plexuses merge or end (eccentricities).
B. For each plexus, measured in humans (in macaque where human data are missing), by eccentricity: capillary lumen diameter; capillary density as area fraction; vessel length per area; intercapillary distance; size and shape of the meshes (loop area, number of sides); branching (junction degree, angles); tortuosity; orientation and pattern (radial peripapillary capillaries along the nerve fibres; the pattern of the superficial plexus; of the intermediate plexus; lobules or vortices of the deep plexus that converge on venules). Histology and confocal microscopy (for example the work of Yu, Balaratnasingam, Chan, Tan, An; Snodderly; Provis; Iwasaki and Inomata; Henkind), adaptive optics (Tam, Chui, Dubra, Rosen, Mo), projection-resolved OCTA (Campbell, Jia, Hormel), and whatever else you find.
C. The foveal avascular zone in healthy adults: area, perimeter, effective diameter, circularity or acircularity, axis ratio and orientation, with distributions (mean, SD, range, percentiles), by method (OCTA device and slab, adaptive optics, fluorescein angiography, histology); how its size relates to the foveal pit, age, sex and axial length (image magnification); the terminal capillary ring; how capillary density and the number of layers rise from the edge of the zone outward (radial profiles).
D. The capillary-free zone around arteries and arterioles: its width against vessel diameter, in which plexus, in humans; the density of capillaries beside veins.
E. From arteriole to capillary to venule: diameters of terminal (precapillary) arterioles and of postcapillary venules; how capillaries leave arterioles (side branches or only ends) and join venules; the length of the capillary path from arteriole to venule; the spacing between neighbouring arterioles and venules in the macula and outside it (the alternating pattern); branching orders where measured.
F. Radial peripapillary capillaries: where they exist (a map around the disc and along the arcades, their extent toward the macula), depth, length, spacing, diameter, density, relation to the thickness of the nerve fibre layer.
G. Variation: between healthy people (coefficients of variation of the quantities above), with age, between the two eyes of a person: what a simulation of many different eyes should reproduce.`,
  },
  depth_flow: {
    title: 'Depth of the vessels, connections between the plexuses, and blood flow',
    claims: 30,
    brief: `QUESTIONS
A. Depth. The thickness of each retinal layer (nerve fibre layer, ganglion cell layer, inner plexiform, inner nuclear, outer plexiform, outer nuclear, total) in healthy adults as a function of position: along the horizontal and vertical meridians through the fovea, by ETDRS sector, around the optic disc (profile of the peripapillary nerve fibre layer, its thickness against distance from the disc margin), along the arcades; the shape of the foveal pit (depth, width, slope; published parametric models of the pit). Device and segmentation convention for each number. From these and from sources that locate plexuses relative to layer boundaries (Campbell 2017 and others, histology): at what depth below the inner limiting membrane each plexus lies at each position. The depth of the large arteries and veins (how far they protrude toward the vitreous, how deep the lumen centre lies against vessel diameter), and at artery-vein crossings which vessel lies on top and how the one beneath is displaced.
B. Connections. How blood gets from the superficial arterioles to the intermediate and deep plexuses and back: the evidence for serial, parallel or mixed organisation in humans (histology and confocal microscopy: An, Balaratnasingam, Yu; OCTA: Bonnin, Nesper and Fawzi, Garrity, Freund, Hirano, Xu, Hormel, Cabral; mouse or primate work only as support: Fouquet, Paques). The density of vertical or oblique connecting vessels per mm2, their diameters, which are arteriolar and which venular, their spacing; the vortex or lobule units of the deep plexus (size, number of capillaries converging, spacing of the collecting venules, into which superficial veins they drain); whether deep collecting venules run for a distance in the deep plexus before they ascend; the structure of the intermediate plexus; how the intermediate and deep plexuses are joined. What an en face OCTA of each plexus shows of these connectors.
C. Flow. Measured blood velocities and flows in human retinal vessels by diameter: main arteries and veins, arterioles, venules, capillaries (adaptive optics: Zhong, Tam, de Castro, Bedggood and Metha, Gu, Neriyanuri; Doppler OCT; laser Doppler: Riva, Garhofer); pulsatility; capillary transit; red-cell flux, single-file flow, plasma gaps and stalls; pressures at the arteriolar and venular ends of the capillary bed; the laws of apparent viscosity used for microvascular networks (Pries) and the junction exponent (Murray) measured in the retina; what is known about how flow divides between the three plexuses. This is needed (i) to solve flow in a simulated capillary mesh and (ii) for the OCTA signal, which depends on speed.
D. Special regions: the edge of the avascular zone (how the plexuses merge into one ring, at what distance two and then three layers separate); the margin of the optic disc; the temporal raphe; the far periphery.
In your report add a table 'depth model' (plexus | layer boundaries that bound it | depth below the inner limiting membrane at the edge of the avascular zone and at 0.5, 1, 1.5, 2, 3 and 6 mm eccentricity, by meridian as far as sources allow | source), a list of connection rules with numbers and sources, and a table of velocities by class of vessel.`,
  },
  imaging: {
    title: 'How an OCTA instrument turns flow into an en face image',
    claims: 35,
    brief: `QUESTIONS
A. Signal. For each family of algorithm (split-spectrum amplitude decorrelation SSADA, optical microangiography OMAG and complex OMAG, full-spectrum amplitude decorrelation, OCTARA ratio analysis, speckle variance and phase variance): what is computed, from how many repeated B-scans at what interscan time, what the pixel value of an en face image means, how it depends on blood speed (the lowest detectable speed, the speed at which it saturates), on vessel diameter relative to the beam, on vessel orientation and depth, on the strength of the OCT signal; how noise is suppressed (reflectance threshold, subtraction of bulk motion); the statistics of the value in static tissue and inside the avascular zone; the grain of the speckle; the effect of averaging several scans. Published forward models or simulators of the OCTA signal (analytical, Monte Carlo, phantom studies such as Tokayer, Su, Choi (VISTA), Zhu, Wang).
B. Instruments. For each commercial device in wide use (Optovue RTVue XR Avanti with AngioVue, and Solix; Zeiss Cirrus AngioPlex and PLEX Elite 9000; Heidelberg Spectralis OCTA; Topcon Triton and others; Nidek; Canon; SVision or Intalight; research systems only where needed): wavelength, A-scan rate, axial and lateral optical resolution in tissue, scan patterns (field in mm, A-scans by B-scans, repeats, hence micrometres per pixel), motion correction (orthogonal registration, tracking), how the en face image is projected (maximum, mean, sum), the default boundaries of each named slab with their offsets, removal of projection artifacts, the size, bit depth and typical processing of the exported image (smoothing, contrast). A table.
C. What vessels look like. The apparent width of capillaries in en face OCTA against their true lumen (measured), the apparent width of larger vessels, brightness against calibre, whether large vessels show a dark centre or a halo, the intermittence of the capillary signal, what the edge of the avascular zone looks like; differences between slabs.
D. Artifacts in healthy eyes, each with mechanism, appearance, how often and how strong it is (studies of prevalence: Spaide 2015, Ghasemi Falavarjani 2017, Say 2017, Enders 2019, Holmen 2020, Kamalipour and others), and the numbers that allow simulating it: projection artifacts (tails below vessels: into which layers, how strong relative to the vessel, the appearance after removal including dark shadows), eye motion (white line, black line, displacement, stretch, doubling, quilting, banding; how many per scan), blink, defocus and vignetting, shadows of floaters, tilt, errors of the slab boundaries, differences of signal strength across the field and between scans, stripe noise.
E. Reference values of image measures in healthy adults by device, field and slab: vessel (perfusion) density, skeleton or vessel length density, area of the avascular zone, fractal dimension, vessel diameter index, flow index, with SD and repeatability; how much devices differ on the same eyes (comparison studies); the effect of signal strength and of averaging on these measures.
In your report add a parameter table for an instrument model (parameter | typical value and range | per device where known | source) and a list of artifacts with the parameters needed to simulate each.`,
  },
  prior_work: {
    title: 'Synthetic OCTA and pre-training: what has been done and what made it work',
    claims: 30,
    brief: `QUESTIONS
A. Read in full: Menten et al. 2022 (physiology-based simulation of the retinal vasculature for annotation-free segmentation of OCT angiographs) and Kreitner et al. 2024 (synthetic optical coherence tomography angiographs for detailed retinal vessel segmentation without human annotations), their supplements, and the documentation of their public code (the README and configuration files of the repository, for parameter values; do not copy code). Report: how vessels are generated (algorithm, parameters, which plexuses, how the avascular zone is made, the smallest radius), how labels are derived, the steps of image formation with their parameter ranges (noise, blur, contrast, artifacts), any learned adaptation (a GAN), the size of the training set, the network, the real datasets and label definitions used for testing, the metrics obtained against supervised baselines and against classical filters, the ablations that show which ingredient matters, the limitations the authors state; the licences of code and data.
B. Other work that makes OCTA or OCTA-like images or three-dimensional angiography from simulated vessels or with generative models (retina and brain; for example Wittmann 2024; Tetteh (DeepVesselNet); Schneider; the framework of Giarratano; diffusion or GAN models for OCTA; translation from OCT to OCTA), and work on what makes synthetic data transfer to real images (domain randomisation as in SynthSeg, the definition of the label at the limit of resolution, topology-aware losses such as clDice, self-supervised or foundation models for OCTA and how they are pre-trained).
C. Benchmarks: every public labelled OCTA dataset used for vessel, capillary, artery/vein or avascular-zone segmentation (OCTA-500, ROSE-1, ROSE-2, Giarratano, OCTA-SS, OCTAGON, sFAZ, OCTA-25K-IQA-SEG, Soul, DRAC and others): device, field, slab, image size, number of images and of healthy eyes, what exactly is labelled (down to which vessel size; pixels or centrelines; by whom), access and licence; the best published numbers (Dice, clDice, accuracy) for supervised, unsupervised and synthetic-data methods on each, and the agreement between graders where it is reported.
D. What 'useful for pre-training' means in numbers: reported gains from synthetic pre-training followed by fine-tuning on few real labels (curves of label efficiency), results without any real label, and the failure modes of synthetic OCTA that the literature notes (what looked wrong, what did not transfer).
In your report add a list of design lessons, each tied to its evidence, and a proposal of two or three experiments, feasible on a machine with four CPU cores and no GPU with small networks, that would show whether a new simulator is useful for pre-training: which public data, which split, which baselines, which published numbers to compare with.`,
  },
}

const RESEARCH_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    sources_count: { type: 'integer' },
    full_text_read: { type: 'integer' },
    searches_count: { type: 'integer' },
    headline: { type: 'string' },
    key_numbers: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          quantity: { type: 'string' },
          value: { type: 'string' },
          source: { type: 'string' },
          sure: { type: 'string', enum: ['high', 'medium', 'low'] },
        },
        required: ['quantity', 'value', 'source', 'sure'],
      },
    },
    disputed_or_unknown: { type: 'array', items: { type: 'string' } },
    design_implications: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'sources_count', 'full_text_read', 'searches_count', 'headline', 'key_numbers', 'disputed_or_unknown', 'design_implications'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    verified_path: { type: 'string' },
    checked: { type: 'integer' },
    confirmed: { type: 'integer' },
    corrected: {
      type: 'array',
      items: {
        type: 'object',
        properties: { claim: { type: 'string' }, was: { type: 'string' }, now: { type: 'string' }, source: { type: 'string' } },
        required: ['claim', 'was', 'now', 'source'],
      },
    },
    not_in_source: { type: 'array', items: { type: 'string' } },
    not_accessible: { type: 'array', items: { type: 'string' } },
    contrary_or_missed: { type: 'array', items: { type: 'string' } },
    still_uncertain: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['verified_path', 'checked', 'confirmed', 'corrected', 'not_in_source', 'not_accessible', 'contrary_or_missed', 'still_uncertain', 'verdict'],
}

const keys = args.topics.filter(k => TOPICS[k])
log('topics: ' + keys.join(', '))

const results = await pipeline(
  keys,
  (key) => agent(
    `${RULES}

TOPIC: ${TOPICS[key].title}

${TOPICS[key].brief}

${DELIVER(key)}`,
    { label: 'research:' + key, phase: 'Research', schema: RESEARCH_SCHEMA },
  ),
  (found, key) => agent(
    `You are an independent checker of a research report that will set the numbers a simulation of the healthy human retina is built to and tested against (capillary plexuses, depth of vessels, and a model of an OCT angiography instrument, for simulated OCTA images that pre-train machine-learning algorithms).
The report: ${DIR}/${key}.md   Its sources: ${DIR}/${key}.sources.json   Its searches: ${DIR}/${key}.searches.json
Its topic: ${TOPICS[key].title}
The questions it had to answer:
${TOPICS[key].brief}

Assume the report contains errors: wrong values, wrong units, numbers from animals presented as human, device-specific image measures presented as anatomy, values taken from abstracts or from secondary sources, and important sources that it missed.
1. Choose the ${TOPICS[key].claims} claims that matter most for building or testing the model (numbers that would become parameters or targets). For each, open the cited source yourself and compare value, unit, spread, n, population, method and location. Verdict for each: confirmed; corrected (give the right value and where it stands); not in the source; or source not accessible to you (say what you tried).
2. Search for contrary or better evidence on the ten most consequential numbers, with searches of your own.
3. Look for internal contradictions and for conclusions that the numbers do not support.
Write ${DIR}/${key}_verified.md: (a) the report's table of targets again, corrected, with a column 'checked' (confirmed, corrected, not checked, not accessible); (b) the corrections with before and after; (c) contrary evidence and missed sources with what they say; (d) what remains uncertain and how much it matters for a simulation. Append the sources that you add to ${DIR}/${key}.sources.json and your searches to ${DIR}/${key}.searches.json in the format of those files (read them first; they must stay valid JSON; do not remove entries).
Rules: only what you opened in this session counts; never fill a gap from memory; nothing that identifies a person or this project goes into a query or a request. Tools: the PubMed tools (load their schemas with ToolSearch, query "select:mcp__PubMed__search_articles,mcp__PubMed__get_article_metadata,mcp__PubMed__get_full_text_article,mcp__PubMed__find_related_articles,mcp__PubMed__lookup_article_by_citation,mcp__PubMed__convert_article_ids"), WebSearch and WebFetch (load with ToolSearch if needed); follow the instructions the tools give for citing them.
The researcher's own summary, for orientation only: ${JSON.stringify(found)}`,
    { label: 'verify:' + key, phase: 'Verify', schema: VERIFY_SCHEMA },
  ).then(verified => ({ topic: key, research: found, verified })),
)

return results
