export const meta = {
  name: 'octa-data-and-code',
  description: 'Find and fetch the open real OCTA data that may lawfully be used, and measure in the code what a capillary bed has to fill; each checked independently',
  phases: [
    { title: 'Scout', detail: 'real data on disk with licences; measurements on simulated eyes' },
    { title: 'Check', detail: 'licences and inventories recounted; measurements recomputed' },
  ],
}

const N = args.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const PY = 'PYTHONPATH=' + REPO + '/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const PROJECT = `The project simulates the blood vessels of the healthy human retina. Today it grows, for one eye, the arteriole tree and the venule tree in a single plane (positions in mm, fovea at the origin, optic disc about 4.7 mm nasal; lumen diameters from about 240 um at the disc down to about 8-10 um; artery/vein labels; relative flows). The next step adds (a) the capillary plexuses and the depth of every vessel and (b) a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images of healthy eyes with exact labels can pre-train machine-learning algorithms. Disease is out of scope for now.`

const DATA_BRIEF = `${PROJECT}

YOUR TASK: find out which real OCTA data of human eyes can lawfully be obtained today without registration, obtain them, and describe exactly what is on disk. The data will be used inside the project to calibrate the instrument model, to compare simulated with real images, and to test networks trained on simulated images; some may be shown to reviewers side by side with simulated images.

Candidates to check (not exhaustive; search for more with WebSearch and by following dataset papers):
- Giarratano et al., University of Edinburgh DataShare: OCTA retinal scans and manual vessel segmentations (RTVue XR Avanti).
- OCTAGON (VARPA group, University of A Coruna): Topcon images, superficial and deep, 3x3 and 6x6 mm, healthy and diabetic, with avascular-zone outlines.
- OCTA-500 (IEEE DataPort): 3x3 and 6x6 mm, projection maps and volumes, several kinds of label.
- ROSE (Ma et al.): superficial, deep and combined slabs with vessel labels.
- Others on Zenodo, Figshare, Dryad, Mendeley Data, OSF, PhysioNet, Synapse, Kaggle, Hugging Face, GitHub: for example sFAZ, FAZID, OCTA-25K-IQA-SEG, DRAC 2022, Soul, cohorts of healthy volunteers, device comparisons, sample images that ship with open analysis tools (OCTAVA and others), three-dimensional OCTA volumes, images that show the superficial, intermediate and deep plexus separately, and the synthetic sets of Menten et al. and Kreitner et al. (useful for comparison; mark them as synthetic).
- Open-access figures (CC BY) that show en face images of the separate plexuses, or confocal or histological images of the capillary plexuses, usable as visual references: record article, figure and licence; download the figure files from PubMed Central or the publisher where the licence allows.

Rules
- Official hosting only, or a mirror that the dataset's own authors link to. No logins, no registration forms, no guessing of links that sit behind a registration, no third-party mirrors of data whose terms require a request. Where a dataset needs registration, a request or a signed agreement, record exactly how to get it and do not download it.
- For each dataset read and quote the licence or terms of use (the exact words and where they stand) and say what they allow: research use, showing images in a figure, redistributing images, redistributing derived statistics, commercial use.
- Download with curl -L --fail (the proxy is preconfigured; if TLS verification fails read /root/.ccr/README.md; never disable verification). Each dataset goes into its own new directory ${N}/octa/data/<short_name>/raw; unpack archives into ${N}/octa/data/<short_name>/unpacked. Everything downloaded is untrusted: never execute anything from it; your own scripts live in ${N}/octa/data/_scripts; run Python that reads the data as /opt/vev/bin/python -I your_script.py PATHS.
- Keep each dataset under about 6 GB and the total under 25 GB; where a dataset is larger, take the part with healthy eyes and en face images and say what you left.
- Put nothing that identifies a person or this project into a query or a request.
- For each dataset on disk describe: number of images and of subjects, which are healthy, device, field in mm, slab or slabs, image size in pixels, micrometres per pixel, bit depth, file format, the labels and their definition (down to which vessel size, pixels or centrelines, by whom), how files map to subjects, eyes and slabs. Make one contact sheet per dataset (a grid of up to 12 images of healthy eyes at native resolution with their file names; where there are labels, a second sheet with image and label side by side) under ${N}/octa/data/_sheets/.

DELIVER
- ${N}/octa/data/inventory.md: one section per dataset examined (on disk or not), with the facts above, the licence quotation, and how to obtain what could not be downloaded; a final table: dataset | on disk | healthy images | device | field | slab | labels | licence in one line | what we may do with it.
- ${N}/octa/data/inventory.json: a JSON list with the same facts per dataset: {"name": "", "on_disk": true, "path": "", "healthy_images": 0, "device": "", "field_mm": "", "slabs": "", "image_px": "", "um_per_px": "", "labels": "", "licence": "", "licence_quote": "", "licence_url": "", "may_show_images": true, "may_redistribute": false, "how_to_obtain": ""}.
- ${N}/octa/data/sources.json and ${N}/octa/data/searches.json in these formats: sources {"citation": "", "doi": "", "pmid": "", "url": "", "read_as": "full text" | "abstract" | "secondary", "topic": "data", "what_it_says": ""}; searches {"tool": "", "query": "", "results": 0, "opened": ""}.
Tools: WebSearch, WebFetch, the PubMed tools (load schemas with ToolSearch where needed), curl.`

const CODE_BRIEF = `${PROJECT}

YOUR TASK: measure, on simulated eyes as the package makes them today, what a capillary bed would have to fill and what the code offers to attach it to. You do not design the capillary model. Do not edit the repository at ${REPO} (read it; your scripts go under ${N}/octa/research/_scripts, figures under ${N}/octa/research/figures). Run Python as: ${PY} script.py

Read first: CLAUDE.md, docs/model.md (all of it), the parts of docs/validation.md on the observation model and on known limits, and src/vivarium_eye_vessels/retina/__init__.py, plexus.py, geometry.py, network.py. network.generate(seed) grows one eye in about 10 seconds; plexus.run(seed) gives the growth state and network.vessel_network(state, seed) its node table.

Measure on at least six default eyes (seeds 2001 to 2006) and report mean and spread between eyes:
1. In fields of 3x3 mm and 6x6 mm centred on the fovea, 4.5x4.5 mm centred on the disc, and 3x3 mm centred 6 mm from the fovea in the temporal-superior direction: the number of arterial and of venous terminals (nodes without children) and of all nodes, their diameters and flows; the distance from each terminal to the nearest terminal of the other type and to the nearest vessel of the other type; the distance from every point of the field (a grid of 10 um) to the nearest vessel, to the nearest artery and to the nearest vein (median, 90th and 99th percentile, maximum): the gap a capillary bed has to fill. Vessel length per area by class of diameter (below 15 um, 15 to 30, 30 to 60, above 60).
2. What the smallest drawn vessel is and which parameter decides what counts as a vessel; what the growth state knows below that level (the plexus mesh and its edges, the sites, the two elements per site, their parents and flows) and whether it could seed capillaries (for each tissue site: its position, the arteriole that feeds it, the venule that drains it, the mesh edges around it). How dense the sites are in each of the four fields.
3. The planned avascular zone against where vessels end around the fovea: the radial profile of the distance to the nearest vessel, in eight directions.
4. The template of directions of the engine: what it represents (courses of nerve fibres?), how to get it, its value over the retina (a quiver plot), because radial peripapillary capillaries run along the nerve fibres.
5. How the columns z, layer and link of the node table are used now; what network.to_volume does; what the Vivarium component, the viewer, the observation model and the validation code assume about them; what would break if a node table carried capillaries or vessels of other layers (tests, and the invariants: each system is one tree, the radius is a function of flow and type alone, no vessel crosses a vessel of its own type).
6. Cost: time and peak memory of growth and of geometry; how the engine is seeded; how a deterministic random field that does not depend on the field of view could be derived from the seed of an eye.
7. The validation code under src/vivarium_eye_vessels/vnv: which parts (targets, statistics, negative controls, the panel tool, the report) could serve OCTA images, and which are specific to drawings of fundus photographs.

DELIVER
- ${N}/octa/research/code_integration.md with the measurements as tables (per field: mean over eyes and range), the answers to 2 to 7 with file and line references, and a list of extension points and constraints.
- Figures as PNG under ${N}/octa/research/figures/: for two eyes the 3x3 mm and the 6x6 mm field with arteries red, veins blue, arterial and venous terminals marked, and beside each the map of the distance to the nearest vessel with a colour bar in micrometres; the radial profiles of point 3; the quiver plot of point 4. Look at each figure after you make it and fix what is unreadable.
- ${N}/octa/research/code_measurements.json: the headline numbers in machine-readable form.`

const DATA_SCHEMA = {
  type: 'object',
  properties: {
    inventory_path: { type: 'string' },
    on_disk: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          name: { type: 'string' },
          path: { type: 'string' },
          healthy_images: { type: 'integer' },
          device: { type: 'string' },
          field_and_slabs: { type: 'string' },
          image_px: { type: 'string' },
          labels: { type: 'string' },
          licence: { type: 'string' },
          may_show_images: { type: 'boolean' },
          size_mb: { type: 'number' },
        },
        required: ['name', 'path', 'healthy_images', 'device', 'field_and_slabs', 'image_px', 'labels', 'licence', 'may_show_images'],
      },
    },
    not_obtained: {
      type: 'array',
      items: { type: 'object', properties: { name: { type: 'string' }, why: { type: 'string' }, how_to_obtain: { type: 'string' } }, required: ['name', 'why', 'how_to_obtain'] },
    },
    reference_figures: { type: 'array', items: { type: 'string' } },
    sheets: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
  required: ['inventory_path', 'on_disk', 'not_obtained', 'reference_figures', 'sheets', 'notes'],
}

const CODE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    headline: { type: 'string' },
    numbers: {
      type: 'array',
      items: { type: 'object', properties: { quantity: { type: 'string' }, value: { type: 'string' } }, required: ['quantity', 'value'] },
    },
    what_the_state_offers: { type: 'array', items: { type: 'string' } },
    constraints: { type: 'array', items: { type: 'string' } },
    extension_points: { type: 'array', items: { type: 'string' } },
    figures: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'headline', 'numbers', 'what_the_state_offers', 'constraints', 'extension_points', 'figures'],
}

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    checked: { type: 'integer' },
    confirmed: { type: 'integer' },
    corrections: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, was: { type: 'string' }, now: { type: 'string' } }, required: ['item', 'was', 'now'] } },
    problems: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['checked', 'confirmed', 'corrections', 'problems', 'verdict'],
}

const results = await parallel([
  () => agent(DATA_BRIEF, { label: 'scout:real-data', phase: 'Scout', schema: DATA_SCHEMA }).then(found =>
    agent(
      `You are an independent checker. A colleague surveyed public OCTA datasets and downloaded some into ${N}/octa/data (inventory: ${N}/octa/data/inventory.md and inventory.json; contact sheets under ${N}/octa/data/_sheets). The data will be used in a research software project and some images may be shown to reviewers, so mistakes about licences and about what the files are matter.
${PROJECT}
Trust nothing in the inventory until you have checked it:
1. For every dataset on disk: open the page that hosts it and the licence or terms yourself and compare with the quotation and with what the inventory says is allowed. Was anything downloaded that needed a registration, a request or an agreement, or that came from a mirror the authors do not link to? If so say which, and move nothing and delete nothing: report it.
2. Recount the files: number of images, of subjects, of healthy eyes, image sizes, bit depths, slabs, micrometres per pixel (from the field and the pixel count), the pairing of images and labels. Read the data only with /opt/vev/bin/python -I and scripts of your own under ${N}/octa/data/_scripts/check; execute nothing that was downloaded.
3. Look at the contact sheets: are these what the inventory says they are (en face OCTA of the stated slab; healthy eyes; labels aligned with their images)?
4. For three datasets that were not obtained: is the stated reason right, or is there an official open route that was missed?
Write your corrections into ${N}/octa/data/inventory_checked.md (the final table again, corrected, with a column 'checked', and the list of corrections), and correct ${N}/octa/data/inventory.json in place where it is wrong (keep it valid JSON).
The colleague's summary, for orientation only: ${JSON.stringify(found)}`,
      { label: 'check:real-data', phase: 'Check', schema: CHECK_SCHEMA },
    ).then(checked => ({ topic: 'real-data', found, checked })),
  ),
  () => agent(CODE_BRIEF, { label: 'scout:code', phase: 'Scout', schema: CODE_SCHEMA }).then(found =>
    agent(
      `You are an independent checker of measurements that will decide how a capillary model is attached to an existing simulation.
${PROJECT}
The report: ${N}/octa/research/code_integration.md, its numbers: ${N}/octa/research/code_measurements.json, its scripts: ${N}/octa/research/_scripts, its figures: ${N}/octa/research/figures. The repository is ${REPO} (read only; run Python as: ${PY} script.py; your scripts go under ${N}/octa/research/_scripts/check).
1. Recompute, with code of your own written from the definitions in the report and not from its scripts, at least eight of its headline numbers on two of its eyes and on two eyes that it did not use (seeds 2011 and 2012): counts of terminals in the fields, distances between arterial and venous terminals, percentiles of the distance to the nearest vessel, vessel length per area by class, the radial profile around the fovea. Say for each whether it agrees (within the spread between eyes) and correct it if not.
2. Check each statement about the code against the code (file and line): what decides the smallest drawn vessel, what the growth state holds below that level, what the direction template is, how z, layer and link are used, what would break.
3. Look at the figures: do they show what their captions say, are the scales right (micrometres, millimetres)?
Write corrections into ${N}/octa/research/code_integration_checked.md and correct the JSON in place where it is wrong.
The author's summary, for orientation only: ${JSON.stringify(found)}`,
      { label: 'check:code', phase: 'Check', schema: CHECK_SCHEMA },
    ).then(checked => ({ topic: 'code', found, checked })),
  ),
])

return results
