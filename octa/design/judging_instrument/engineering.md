# The two OCTA instrument prototypes, tried by an engineer

What it would take to put one of them into the package, maintain it and make training data with it. Both prototypes were copied and run unchanged on networks their designers did not have; everything I ran is under `engineering/` beside this file, and `engineering/LOG.md` is the running log of the experiments and hypotheses in the order they happened. "Thin volume" is the prototype in the folder `physics`, "export" the one in the folder `export`. Times are CPU seconds on a shared machine of four cores unless said otherwise.

## 1. Verdict in short

**Neither goes into the package as it is; build one instrument from parts of both. Take the model in depth from the thin volume and the organisation, the labels and the randomiser from the export prototype.** Section 6 has the list of parts.

- **Both run on all 15 networks of the three capillary designs** (3 mm and 6 mm at the fovea, a 3 mm field 6 mm from it, the disc) with every preset that fits, give finite 8-bit pictures of the device's size, and give the same bytes for the same call in two fresh processes and after other work. Different seeds are independent in both.
- **The thin volume is right about depth.** It took the layer descriptions of all three designs through its small interface without a change, each device cuts its own slabs, a wide vessel shows in every slab its lumen reaches, the slabs of one acquisition share their background, capillaries without flow darken, and a volume exists inside it. **Its labels are not fit for training yet**: they do not follow displaced B-scans (3.9 px off in displaced rows), its one-pixel line labels lie half a pixel off, its "visible" label ignores the noise (59 % of the deep centre line it marks is not above the noise), and labels and picture disagree on the slab of wide vessels. Its volume ends 205 um below the inner limiting membrane, which loses 8 to 18 % of the vessels round a disc and blackens up to 62 % of a deep picture there without a message. Its labels depend on a response table whose computation needed 4.6 GB at 6 mm.
- **The export prototype is right about organisation and labels.** A scene per eye and a cheap acquisition (2.2 CPU s against 19.3 at 3 mm), labels that stay within 0.2 px of the picture also under motion, a "visible" label that matches a threshold detector (Dice 0.94), exact artery and vein lumens, a fine grid, a randomiser with a measure of how much. **Its depth handling cannot stay**: a segment belongs to one slab by the depth of its axis against two flat depths, the device's slab rule is a sentence that no code reads, a layer description that changes over the field cannot be given, wide vessels drop out of the superficial slab away from the fovea (up to 40 % of their length) and trunks come out in pieces on a disc. The flow response is switched off in all six presets, so a lumen without flow is drawn at full brightness, and every slab of every device has a fitted background of its own that the slabs of one scan do not share.
- **The difference in cost is organisation, not model.** Three quarters of the thin volume's time per acquisition is geometry of the eye that it computes again each time; with a scene kept between acquisitions about 5 CPU s would be left. 10,000 scans of 3 mm with all labels cost about 70 CPU hours with the thin volume and 31 to 43 with the export prototype today; in both the labels cost more than a further acquisition would.
- **Both store numbers only.** No preset and no code holds an array from a restricted or non-redistributable picture. 28 (thin volume) and 42 (export) of their fitted numbers rest on sets that include the restricted ROSE-1; they need its citation.
- **Neither checks its input, neither has a test that asserts anything.** A field outside the network, a NaN coordinate or an unknown bed pass without a message in both; depths written in micrometres cost the thin volume 5.5 GB on a 1 mm field.

## 2. What was done

- **Copies.** `physics/proto` and `export/proto` were copied to `engineering/physics/proto` and `engineering/export/proto`. No file of a designer, of a capillary design or of the repository was changed. Everything a prototype needed in order to run on the new networks was written outside it (`engineering/tools/eng_lib.py`).
- **Networks.** The 15 networks of the three capillary designs (mesh, units, growth): two 3 mm fields at the fovea (eyes 2001 and 57), the 6 mm field, a 3 mm field 6 mm temporal superior of the fovea, a 4.5 mm field on the disc. 66,527 to 458,913 segments in a table, median segment 7 to 15 um long (stand-in: 22,000 to 72,000 segments of 46 um), speeds on every segment, eleven columns that the stand-ins did not have.
- **Layers.** Neither prototype reads a design's layer description, and the three designs describe their layers in three ways (two different `.npz` files and an object). One adapter, `GridLayers`, reads each onto a grid and offers `boundary(name, x_mm, y_mm)`. The thin-volume prototype takes it in place of its own `LayerModel` without a change. The export prototype cannot take boundaries that change with position (section 4.4); for it the depth of every node was mapped so that the device's local slab boundaries land on the prototype's two flat depths (91 and 200 um). The slab rules are the three that both designs quote (AngioVue: Lavia 2019; Triton: Li 2018; Zeiss), so both prototypes cut the same slabs. Runs marked "as delivered" give each prototype the raw tables and its own stand-in layer handling.
- **Two faults of my own adapter**, found and repaired on the way (log, 01:55 and 02:17): the growth design's layer object calls a private function of the engine whose argument has changed; and the growth design lowers its beds under wide vessels by an amount stored per node (`lowered`, up to 225 um) that its layer object does not return. Growth networks were given at depth minus `lowered`. Both matter for the specification: the layer object that the instrument receives must contain everything that moves a bed in depth.
- **Calls.** Each prototype as its own instructions say: the export prototype with `python -I -B`, `Scene(nodes, segments, meta, preset)` once and `render(scene, seed, strengths)` per acquisition, `labels.labels(scene, shot)`; the thin volume with `render(nodes, segments, layers, preset, centre, seed, strengths)` and `labels.make(result, layers, preset, slab, meta, centre, table)` for each of three slabs.
- **Machine.** Four cores shared with other jobs of the session: load average 3.1 to 7.9 while my runs ran (given per run in `out/matrix/runs.jsonl`). One process of mine at a time (`tools/queue2.sh`), BLAS and OpenMP held to one thread. **CPU seconds** are the measure to compare; wall times are 1.2 to 2 times larger. Memory is the high-water mark of the process (`VmHWM`); Python with numpy, scipy, pandas and a 3 mm network loaded is about 200 MB of it. Python 3.11.18, numpy 2.4.6, scipy 1.16.3, scikit-image 0.26.0, Pillow 13.0.0, pandas 3.1.1.
- **Memory.** I was asked to keep any process under about 2 GB. Several of my processes went above it, each time but one through something the report describes: the thin volume's response table at 6 mm (6.1 and 4.6 GB, section 3.4), its handling of depths in the wrong unit (5.5 GB, section 3.4), the export prototype's cache in a long run (2.2 GB, section 4.4) and its labels with the fine grid at PLEX 6 mm (2.3 to 2.45 GB, section 4.1). The one that was my own doing: a script that held several scenes at a time (2.5 GB). The log has each.
- **Not done.** No second machine or operating system. No judgment of how real the pictures look or of the fits to real exports: that is the task of the measuring judge and of the panel; where their findings bear on an engineering point I say so. Parameters were sorted into "published", "fitted" and "assumed" by me from the code and each design's own tables.

## 3. The thin volume (folder `physics`)

### 3.1 Runs on networks its designer did not use

`tools/run_one.py`, one process per run: the network's own layers through `GridLayers`, nominal preset and strengths, seed 1, three slabs (superficial, deep complex, all) with every label. Ranges are over the three capillary designs. "Peak" is the high-water mark of acquisition and labels with the response table in hand.

| field | preset | runs | segments in field (thousand) | acquisition CPU s | labels CPU s | peak GB | mean grey: superficial / deep complex / all | segments below the volume |
|---|---|---|---|---|---|---|---|---|
| fovea, 3 mm | angiovue_3mm | 3 | 50 to 90 | 19.9 to 23.4 | 6.5 to 10.9 | 1.10 to 1.11 | 46 / 51 / 75 | 0.000 |
| fovea, 3 mm | plex_3mm | 3 | 50 to 90 | 16.3 to 19.4 | 5.8 to 10.1 | 0.91 to 0.92 | 43 / 20 / 44 | 0.000 |
| fovea, 3 mm | triton_3mm | 3 | 50 to 90 | 16.6 to 19.3 | 6.0 to 10.0 | 0.94 to 0.98 | 59 / 26 / 66 | 0.000 |
| 3 mm field 6 mm temporal superior | angiovue_3mm | 3 | 28 to 48 | 19.0 to 22.5 | 4.2 to 6.0 | 0.96 to 1.01 | 41 / 53 / 71 | 0.000 |
| 3 mm field 6 mm temporal superior | plex_3mm | 3 | 28 to 48 | 15.4 to 19.9 | 3.9 to 5.9 | 0.77 to 0.80 | 44 / 17 / 45 | 0.000 |
| 3 mm field 6 mm temporal superior | triton_3mm | 3 | 28 to 48 | 16.4 to 20.3 | 3.8 to 5.6 | 0.80 to 0.83 | 57 / 29 / 67 | 0.000 |
| fovea, 6 mm | angiovue_6mm | 3 | 214 to 370 | 50.6 to 59.9 | 25.7 to 39.8 | 1.83 to 1.85 | 52 / 61 / 81 | 0.000 |
| fovea, 6 mm | plex_6mm | 3 | 214 to 370 | 45.9 to 57.4 | 26.7 to 42.6 | 1.97 to 2.02 | 59 / 34 / 62 | 0.000 |
| fovea, 6 mm | triton_6mm | 3 | 214 to 370 | 41.3 to 48.8 | 21.1 to 31.4 | 1.56 to 1.60 | 62 / 26 / 69 | 0.000 |
| disc | angiovue_3mm | 3 | 56 to 90 | 20.0 to 26.2 | 5.9 to 10.4 | 1.10 to 1.18 | 51 / 27 / 64 | 0.076 to 0.184 |
| disc | angiovue_4p5mm | 3 | 144 to 203 | 24.8 to 29.6 | 15.5 to 22.8 | 1.59 to 1.70 | 50 / 46 / 71 | 0.035 to 0.098 |
| disc | plex_3mm | 3 | 56 to 90 | 16.3 to 21.5 | 5.2 to 9.7 | 0.91 to 0.99 | 44 / 16 / 47 | 0.076 to 0.184 |
| disc | triton_3mm | 3 | 56 to 90 | 17.2 to 21.8 | 5.3 to 9.6 | 0.93 to 1.04 | 68 / 16 / 71 | 0.076 to 0.184 |

- **It ran on every network with every preset that fits the field**: 39 runs with the designs' layers and 7 as delivered, none with an error. Every picture and every linear array is finite, 8 bit and of the device's size (304, 320 and 300 px at 3 mm; 400, 320 and 500 px at 6 mm).
- **Time.** A 3 mm acquisition costs 15 to 26 CPU s on the designs' networks, with little difference between 28,000 and 90,000 segments in the field; AngioVue costs most because it acquires two volumes. Labels of three slabs: 4 to 11 CPU s. A 6 mm scan: 41 to 60 CPU s and 21 to 43 CPU s for the labels. **That is about three times what the same call costs on the stand-in networks its designer had** (7.1 CPU s and 3.3 CPU s for the labels at AngioVue 3 mm; 19.7 and 9.6 at 6 mm; table below): the designs' networks have three to five times as many segments, in more depth bins. Section 3.7 says where the time goes.
- **Memory.** 0.8 to 1.2 GB at 3 mm. At 6 mm 1.6 to 2.0 GB for acquisition and labels, where the design says 1.0 to 1.6 GB on the stand-ins; and the response table that the labels of a preset need took 4.6 GB when it was not cached (section 3.4), which stopped my queue twice.
- **The slabs are the device's.** Each preset cuts by its own rule from the design's layers, so the same eye gives other slabs on other devices (mean grey of the deep complex 51, 26 and 20 for AngioVue, Triton and PLEX at the fovea). With the Zeiss rule the deep slab holds almost no vessels on two of the three designs (lumen area fraction 0.007 to 0.074, against 0.17 to 0.26 with the AngioVue rule). The export prototype given the same rule agrees, so that is the rule meeting the depths that the designs give their deep beds; but nothing reports a slab that is nearly empty.
- **Away from the fovea** (the field 6 mm temporal superior) it runs as at the fovea. Wide vessels whose axis lies below the superficial slab are in the superficial picture, as on a device, because their lumen reaches into it; they are missing from the labels (section 3.3).
- **On the disc** (the central 3 mm of the disc field with the three 3 mm presets, and the whole field with a 4.5 mm AngioVue preset made with `replace`) it runs, and the floor of the volume shows. 8 % (mesh), 12 % (growth) and 18 % (units) of the segments in the central 3 mm lie below 205 um and are not drawn (4 to 10 % of the whole 4.5 mm field). Where the design's deep slab itself lies below 205 um the picture is black with a sharp edge, without vessels, background or noise: 6 to 25 % of the deep-complex picture on the mesh design, 27 to 39 % on growth, 51 to 62 % on units (`out/sheets/disc_physics_units_growth.png`). Nothing is raised or reported. What it does well there: with the AngioVue and Triton rules the trunks are whole in the superficial picture, where the export prototype cuts them into pieces (section 4.1).

**As delivered** (the raw tables, the prototype's own `LayerModel` with a pit inside the outline of the avascular zone; one seed):

| network | preset | segments in field (thousand) | acquisition CPU s | labels CPU s | peak GB | mean grey: superficial / deep complex / all | segments below the volume |
|---|---|---|---|---|---|---|---|
| units_disc4p5 | angiovue_3mm | 90 | 28.2 | 9.1 | 1.17 | 52 / 66 / 92 | 0.184 |
| units_fovea3 | angiovue_3mm | 89 | 24.3 | 10.7 | 1.10 | 48 / 53 / 78 | 0.000 |
| units_fovea3 | plex_3mm | 89 | 19.4 | 10.4 | 0.92 | 43 / 22 / 45 | 0.000 |
| units_fovea3 | triton_3mm | 89 | 20.7 | 10.7 | 0.97 | 59 / 28 / 68 | 0.000 |
| units_fovea6 | angiovue_6mm | 337 | 55.7 | 39.6 | 1.82 | 58 / 61 / 83 | 0.000 |
| standin_fovea3 | angiovue_3mm | 17 | 7.1 | 3.3 | 0.86 | 45 / 53 / 76 | 0.000 |
| standin_fovea6 | angiovue_6mm | 62 | 19.7 | 9.6 | 1.45 | 53 / 64 / 84 | 0.000 |

- **The design's own cost figures are for the stand-ins and are low for real networks.** It gives 4 to 5 s for a 3 mm acquisition and 2.0 to 2.5 s for its labels, 8 to 12 s and 5.1 to 7.7 s at 6 mm, 0.71 to 0.87 GB and 1.0 to 1.6 GB. On the same stand-ins I measure 7.1 and 3.3 CPU s (AngioVue 3 mm, 0.86 GB) and 19.7 and 9.6 CPU s (6 mm, 1.45 GB). On the capillary designs' networks an acquisition costs three to five times the design's figure and the labels two to five times.
- On a design's network the prototype runs as delivered, but its own layer model does not know the design's boundaries, so its slabs cut the beds elsewhere: on the units network the superficial slab holds a lumen area fraction of 0.330 (AngioVue), 0.411 (Triton) and 0.432 (PLEX) where the design's own layers give 0.291, 0.397 and 0.466. Whoever uses it has to hand it the eye's layer object; the interface is there.
- On the disc as delivered: the same 18 % of the segments below the floor of the volume.

### 3.2 Determinism

`tools/determinism.py` on units_fovea3 with AngioVue 3 mm (two merged volumes), digests in `out/determinism/`.

- **Same call in two fresh processes** (different `PYTHONHASHSEED`): 101 of 101 arrays byte-identical (four pictures, the linear slabs, the noise-free signals, every label of three slabs, the event list).
- **Same seed after other work in the same process** (another seed, a randomised Triton acquisition): byte-identical. The network tables are untouched.
- **One slab alone** gives the picture it gives together with the others.
- **But a seed is one acquisition only for one value of `outer`.** With `outer=True` (needed for the "retina" slab) the superficial picture of the same seed is another picture: the noise fields are drawn for the whole volume, and a taller volume gets other numbers.
- **Different seeds are independent.** A field without vessels, seeds 1 and 2: correlation of the background 0.001, -0.004, -0.003 in the three slabs (92,416 pixels). Speckle on wide vessels, seeds 7 and 8: 0.027 (8,032 pixels).
- **Slabs of one acquisition belong together.** On a field without vessels the picture of all beds correlates 0.99 with the maximum of the superficial and the deep picture: they are cut from one volume, as a device's are.

### 3.3 Labels

`labels.make` gives, per slab, 21 arrays on the export grid (63 for three slabs, 10.3 MB raw, 1.15 MB as compressed npz): `lumen` (share of the pixel, 0 to 255), `centreline` (line, diameter, kind, bed), `visible`, the policies `grader`, `octa500_large`, `giarratano_all`, `rose_thick`, `rose_thin`, `kind` and `bed` of the visible vessel on top, `zone_network` and `zone_graded`, and artifact maps (`replica_signal`, `replica`, `motion_lines`, `displacement_um`, `blink`, `signal_strength`, the event and shadow lists). There is no policy for the ROSE-1 deep label, no artery or vein label that is independent of visibility, and no fine grid.

**Registration** (`tools/registration.py`: the noise-free picture against each label at shifts of -6 to 6 px in both axes, peak refined by a parabola; the label also flipped and transposed in seven ways; `out/registration_physics.json`).

- Orientation is right: correlation 0.22 to 0.90 at the true orientation, 0.03 to 0.08 at the best of the others.
- Labels drawn as strokes (lumen, visible, the stroke policies, kind, bed): -0.05 px in both axes on Triton, -0.09 to -0.10 px on AngioVue (label above and left of the picture). Two causes, both read in the code and matching the numbers: Pillow cuts line coordinates down to whole numbers (half a pixel of the 8-times finer drawing grid), and AngioVue's scan box is an even number of samples wide.
- **The one-pixel line labels (`centreline.line`, `rose_thin`) lie -0.46 to -0.60 px off in both axes**, on both presets and all slabs: they are drawn straight on the label grid with "position minus one half", and Pillow then cuts down. Every centre line is half a pixel (5 um) up and left of its vessel. Not stated; it matters for any centre-line score with a tolerance of one pixel.
- **The labels do not follow displaced B-scans, and the design does not say so.** Triton (one volume), displacement enlarged to 40 um, 6 events: in the 42 displaced rows the lumen label lies 3.9 px from the picture on average (largest block 5.0 px) and its measured offset equals the planted one to 0.1 px; in the other rows 0.07 px. The label stays where the vessel is in the eye. A map `displacement_um` is given (design: "offset of every scan line"), with which the labels of a one-volume device could be shifted afterwards; for two merged volumes the map is the mean of both and cannot be used so. At nominal settings about 6 lines per volume are off by up to 1 px (Triton) or 3 px (AngioVue).
- The artifact maps mark the rows that changed: the picture with motion differs from the one without in 46 rows, and exactly those 46 are marked.
- The zone labels cannot be placed by this method (a round dark zone correlates 0.11 to 0.22 at every orientation).
- **A wide vessel whose axis lies below a slab is missing from that slab's labels although the picture shows it.** `labels.in_slab` sorts a segment by the middle of its axis; the picture comes from the lumen in the volume. In the field 6 mm from the fovea (units network, AngioVue rule) 51 % of the pixels whose noise-free signal is above 0.6 of the plateau in the superficial picture have no lumen label, 52 % no visible label and 61 % no thick label (`out/misc_physics.json`). At the fovea no wide vessel lies that deep (section 4.1 has the shares per field).
- **Artery and vein.** `kind` is the kind of the visible vessel on top. Of the pixels that are more than half artery lumen, 78 % are labelled artery and 22 % capillary (a capillary passes above); veins 80 % and 19 %; where an artery and a vein overlap, 58 % artery and 33 % vein (`out/av_physics.json`). A label of arteries and veins for the large vessels has to come from the lumens by kind, which this prototype does not give.

**Is "visible" what is above the noise?** (`tools/visible_check.py`: 8 noise seeds of one scene; a pixel is found in a scan when it is above the 97.5th percentile of the same slab rendered without vessels, and counts as above the noise when found in at least half of the scans.) The label asks for a peak of 0.08 of the plateau, one number for every slab and scan.

| | superficial | deep complex |
|---|---|---|
| threshold of the detector (grey) | 27 | 73 |
| share of pixels above the noise / labelled visible | 0.49 / 0.52 | 0.18 / 0.57 |
| Dice | 0.86 | 0.49 |
| labelled pixels that are above the noise | 0.83 | 0.32 |
| centre-line pixels labelled visible but not above the noise | 0.16 | 0.59 |
| centre-line pixels above the noise but not labelled | 0.006 | 0.000 |

In the deep complex the label marks three times what a threshold finds: the background of that slab reaches 0.46 of the plateau at its 97.5th percentile, and the label does not know it. Its designer compared the label with the noise-free signal only (Dice 0.91). A caveat in the prototype's favour: its noise is sparse bright voxels, through which an eye or a network sees better than a threshold does.

**Policies against the public labels** (six scenes: the two foveal 3 mm fields of each capillary design, AngioVue 3 mm; measures of `tools/label_measures.py` on both sides; median over scenes; public values measured by me, `out/public_labels.json`).

| label | measure | public | thin volume |
|---|---|---|---|
| Giarratano, every visible vessel (91 px regions; n = 55) | pixel fraction | 0.453 (0.326 to 0.479) | 0.523 |
| | length mm/mm2; stroke px | 28.0; 1.64 | 25.2; 2.07 |
| OCTA-500 3 mm, large vessels (n = 200; provisional copy) | pixel fraction | 0.065 (0.060 to 0.073) | 0.086 |
| | length mm/mm2; stroke px | 2.82; 2.35 | 2.61; 3.33 |
| ROSE-1 superficial, thick (n = 39) | pixel fraction | 0.150 (0.133 to 0.167) | 0.125 |
| | length mm/mm2; stroke px | 5.80; 2.55 | 4.14; 3.05 |
| ROSE-1 superficial, thin | pixel fraction; length mm/mm2 | 0.079; 9.36 (7.65 to 12.3) | 0.108; 12.4 |
| ROSE-1 superficial, gt (thick or thin) | pixel fraction | 0.204 (0.172 to 0.215) | 0.227 |
| share of the thin label inside the thick one | | 0.50 | 0.15 |
| ROSE-1 deep (lines round the zone) | pixel fraction; length mm/mm2 | 0.009; 1.10 | none (its thin rule on the deep slab: 0.122; 14.3) |

The large-vessel label has the right length and strokes one pixel too wide (it draws the apparent width where the public label is a pen stroke), so a third too many pixels. The thick label is short (its cut at a lumen of 15 um is too high for these networks). The union that the ROSE-1 test scores is near (0.23 against 0.20). The thin label lacks the centre lines of the wide vessels that ROSE-1 has. All of it depends on networks and capillary brightness that are not final.

**Folder layout of the harness.** The three sets written from these labels (`out/policy/simset_physics_{svc,inner,dvc}`) pass `evaluate_simulated.py --check-only`. Two things had to be added from outside: the wide vessels' centre lines in `labels/thin`, and a deep label (I used its thin rule on the deep slab, which is not the ROSE-1 policy).

### 3.4 The code

- **Size.** The model is `octa_instrument.py` (969 lines, 27 functions; `acquire` alone is 185 lines) and `labels.py` (245 lines). The labels import `channels.py` (137 lines) and through it `measure.py` (455 lines of measurement code), so 1,806 lines have to be carried for pictures with labels. There is no README; the module docstrings and `design.md` say how to call it.
- **Dependencies.** numpy, scipy (ndimage, special), pandas, Pillow (labels) and, through `channels` and `measure`, scikit-image (imported when `labels` is imported). All are requirements of the package already.
- **Structure.** One frozen dataclass `Preset` (44 fields), a dataclass `Strengths` (12), a `LayerModel`, and a chain of functions: `prepare` (arrays of the segments near the field), `rasterise_wide` and `thin_samples` (lumen per depth bin), `scan_plan`, `acquire` (the volume), `en_face` (slab, removal, merge), `export`. `render` returns one dict that holds everything, the volumes included (about 0.9 GB at 3 mm stays alive until the caller drops the dict).
- **Style.** 56 of 58 functions carry full type hints. 202 lines are longer than 94 characters (longest 175): the files were not formatted with the package's black setting; that is mechanical. Names are descriptive, comments sparse.
- **Checks of input.** None of its own (`tools/edge_cases.py`, 17 cases on a 1 mm acquisition, `out/edge_physics.json`). What raises does so by accident of numpy or Python and names no entry: a negative or fractional seed (`ValueError: expected non-negative integer`, `TypeError: seed must be integer`), a strength or a slab that does not exist (`TypeError`, `KeyError`, the latter after the acquisition has been computed), a missing `bed` column. What goes through without a message: a field 30 mm outside the network and an empty segment table (a picture of noise, empty labels); a node with a NaN coordinate (its segments are dropped); radius 0 and negative radius (the negative ones are drawn in part); a missing `speed` column (flow saturated, mean grey 62.8 instead of 56.8); signed speeds (numpy warnings on the console, a finite and wrong picture, mean grey 51.4).
  - **Depths in micrometres where millimetres are meant** raise nothing, give a picture of noise with empty labels, and took 15.8 CPU s and 5.5 GB on the 1 mm field: `thin_samples` places a sample every half fine pixel along the length of a thin vessel in three dimensions, so a network that is wrong in depth allocates without bound. On a 3 mm field the same mistake would ask for about nine times as much.
- **New columns in the network format.** Harmless: it ran on tables with eleven columns it does not know. It reads `x`, `y`, `depth`, `a`, `b`, `radius`, `kind`, `bed` and, if present, `speed` (missing or NaN: saturated; 0: no signal). A bed number or a kind that it does not know (tried: bed 9, kind 7 on a tenth of the segments) leaves the picture as it was and falls out of the `bed` and `kind` labels without a message (the classes are written into `labels.make`).
- **Caches and hidden state.** No module state. One cache, and it is the weakest part of the code: the response table that the labels need (apparent width and peak of 15 straight vessels, five renders of the whole field), written as `response_<preset>.json` beside the code and keyed by the text of the whole preset.
  - It goes stale without a word. Three of the six tables that came with the prototype (all 6 mm presets) were keyed by presets that have since gained fields (`speckle_beam`; for PLEX also `line_gain_sd`, `noise_line`); the first label call at 6 mm found no match and computed the table again.
  - Computing it is costly for a reason that has nothing to do with the table: `channels.widening` also measures, for every three vessels, an "Otsu width" on a grid of 0.8 um over the whole field (3,750 x 3,750 px at 3 mm; 7,500 x 7,500 px at 6 mm, with six coordinate grids of that size), which the table does not use. The same table made without that step is identical to the last digit (`tools/test_safe_response.py`, Triton 3 mm, 15 rows) and costs 10.5 instead of 24.8 CPU s and 0.59 instead of 1.63 GB. At 6 mm the prototype's own path took 76 to 88 s (69 CPU s) and 4.6 GB for the table alone (6.1 GB when the caller held a rendering); without the step 25.7 CPU s and 1.2 GB (PLEX 6 mm).
  - `labels.make` called without a table computes it again on every call. A package cannot write beside its code.
- **Numerical fragility.**
  - The volume is fixed by module constants, 45 um above to 205 um below the inner limiting membrane (50 bins of 5 um). `outer=True` adds bins for tissue and noise, but the loop that deposits lumen stops at 205 um. On the disc field 8, 12 and 18 % of the segments of the three designs lie below that floor and are not drawn, and where a slab itself lies below it the picture is black with a sharp edge (section 3.1). Nothing is raised or reported.
  - The noise of a seed depends on the height of the volume: the superficial picture of seed 7 with `outer=True` is not the picture with `outer=False` (section 3.2).
  - The box that stands for the beam's travel during an A-scan is centred half a fine sample off when its width in samples is even (AngioVue: 0.05 px in each axis after merging).
  - `labels.make` takes `centre` a second time, with the fovea as default. Left out for a field away from the fovea it raises nothing and returns empty labels (lumen fraction 0.000 where the right call gives 0.170).
  - The label of the zone "as graded" starts from the pixel of the fovea; with the fovea outside the field that pixel is clamped to the border. In the field 6 mm from the fovea it called 3.5 mm2, 39 % of the field, avascular zone (`zone_network`, from the outline, was rightly empty).
  - Correlated noise is filtered with wrap-around: within one kernel width the left edge of a picture is correlated with the right edge.
- **Data in presets and code.** Presets hold numbers only. The six `response_*.json` files are outputs of the model (15 rows: lumen, width, peak), not measurements. No array, histogram, texture or patch from any image is stored. Numbers fitted on the restricted ROSE-1 are in the AngioVue 3 mm preset (zone noise: four numbers; grain of vessels: two; penetration; removal residual; smoothing; display; line events) and in the label policies (strokes, the peak cut of the thin label); numbers fitted on OCTAGON (CC BY-NC) are in the Triton presets. The sources are named in `design.md`; the code has a one-line comment per field. Outside presets and code, the designer's `work/real_measures.json` holds per set (pooled over pictures) a median profile across thin vessels (121 points) and a median spectrum (24 points), ROSE-1 among the sets: statistics, read by no model code. Its sheets with ROSE images are under `restricted/_sheets/physics/`.

### 3.5 Parameters

Counted from the code with `tools/parameters.py`, which checks my list against the fields of `Preset` (no field left out); the classes are my reading of the code and of the design's own table (`out/parameters_physics.json` has every entry).

| | numbers |
|---|---|
| in one preset (44 fields) | 42, plus 2 slab offsets of the device's rule |
| module and function constants that shape a picture (layer reflectances, reference reflectance, scan plan, shadows) | 23 |
| in `randomise` | 38 |
| in the labels | 7 |
| **all** | **112**, plus 11 numerical settings (bin 5 um, volume -45 to 205 um, fine grid, margins) |
| a published value used unchanged | 20 |
| arithmetic on published values | 10 |
| fitted on real pictures | 41, of which 28 on sets that include ROSE-1 and 25 on sets that include OCTAGON |
| assumed or set by eye | 41 (the ten layer reflectances, scan duty, blood attenuation, mask width, flow mask level, displacement, sizes of shadows, tilt, vignetting, defocus, doubling, the visibility threshold 0.08) |

Fitted parameters that the data cannot tell apart (several numbers fitted on one, or on fewer than their count):

- `tail_length_um` (50) and `blood_attenuation` (1.0): one measured number, the copy of wide vessels in the deep slab (0.50 of their contrast). `penetration_um` (40) describes the same loss of light a second time (its designer says so).
- `noise_static`, `noise_density`, `noise_exponent`, `mask_level`: four numbers per device on the mean and SD of the zone background in two or three slabs and the darkest 5 % outside it. The exponents come out 3, 0.5 and 0 for the three devices, with no physical account; `noise_zero_s` is measured for AngioVue only.
- `noise_line` and `line_gain_sd`: two numbers on one (the share of background variance in whole rows).
- `overlap_b` of Triton (0.75) and PLEX (0.6) was fitted while the reflectance of every layer is assumed; only the product B x reflectance of the layer / reference reflectance acts on a vessel.
- `display_lo`, `display_hi`, `display_gamma`: the grey of wide vessels and the black share of the zone, with gamma left at 1.
- `lines_per_volume`, the two ends of `line_strength` and `displacement_um`: fitted on the count of line events and their excess brightness; the displacement is constrained by neither.

### 3.6 Randomisation for training data

`randomise(preset, rng)` returns a changed preset and strengths. One scan in ten is clean (every artifact off). In the others it draws 19 things:

| what | drawn as | source the design names |
|---|---|---|
| signal strength of the scan | N(0, 140) in the unit of Gao 2016, cut at -350 and +250 | Gao 2016, 16 healthy scans |
| noise; speckle; line noise | x U(0.5, 1.6); x U(0.6, 1.4); x U(0, 3) | quartiles over real pictures (fitted) |
| replica; removal; residual | x U(0, 1.5); the device's in two of three, else none; U(0, 0.8) | copy measure over devices (fitted) |
| motion | off in 30 %, else x lognormal(0, 0.8) | Li 2018 |
| blink | x U(0, 2) on rates of 0.01 to 0.05 | Kamalipour 2021, Abu-Yaghi 2022 |
| vignetting; tilt; shadows | U(0, 80) at 3 mm; N(0, 40); 15 % of scans | rates published, sizes assumed |
| defocus; doubling of merged volumes | 20 %, U(0, 15) um; 10 %, 10 to 40 um | assumed (2 % doubling published for healthy eyes) |
| beam; smoothing; display white, gamma, black | x U(0.9, 1.4); +- 0.12 px; x U(0.8, 1.25), U(0.8, 1.2), + U(0, 0.03) | assumed; quartiles of real pictures; Kreitner 2024 |

Engineering remarks. The caller passes the generator, so the seeding of a data set is the caller's work. There is no knob for "how much". Because beam, smoothing and display are changed in the preset, the labels that depend on the instrument (visible, the policies, kind, bed) need a new response table for nine scans in ten (25 to 31 CPU s at 3 mm by the prototype's own path, 10.5 without the Otsu step that the table does not use; section 3.4), or are drawn with the table of the nominal preset and then differ from the picture by -3.5 to +2.8 um in the width of a 6 um vessel (three draws, `out/misc_physics.json`).

**Spread of 60 randomised acquisitions against real pictures of the same device** (AngioVue 3 mm only, because one acquisition costs 19.6 CPU s; `tools/randomise_run.py`: 30 draws on each of two networks, superficial slab; the statistics, the rule for "too narrow" and "too wide" and the caveat on two eyes against many are those of section 4.6; real pictures: the 39 ROSE-1 superficial images, measured and not shown).

| statistic | real: median (SD) | thin volume: median (SD) | SD rendered / SD real |
|---|---|---|---|
| median grey | 46 (6.2) | 25 (9.9) | 1.61 too wide |
| 99th percentile of grey | 210 (8.3) | 196 (35) | 4.24 too wide |
| mean grey in the core of the zone | 2.69 (2.13) | 0 (0.07) | 0.03 too narrow |
| share of black pixels in the core of the zone | 0.545 (0.205) | 1.00 (0.011) | 0.06 too narrow |
| sharpness (gradient over contrast) | 0.123 (0.0096) | 0.102 (0.0101) | 1.05 about right |
| share of power beyond 0.25 cycles per pixel | 0.138 (0.024) | 0.054 (0.041) | 1.72 too wide |
| banding of rows | 2.46 (0.43) | 1.75 (0.48) | 1.13 about right |
| line events along rows per picture | 0.23 | 0.38, in 22 % of pictures | 1.7 times as many |
| line events along columns per picture | 0.36 | 0.47, in 27 % of pictures | about right |

- **Brightness varies too much.** The white point is drawn x U(0.8, 1.25) and gamma U(0.8, 1.2); the 99th percentile of grey then moves four times as much as the real pictures differ, and the median 1.6 times.
- **Line events are in both directions at about the real rate**, because the second volume is acquired with the fast axis turned. The export prototype has none along the columns.
- Sharpness and banding vary about as the real pictures do; the share of fine grain varies 1.7 times too much (noise x U(0.5, 1.6) and smoothing +- 0.12 px act on it together).
- **The core of the zone is black in all 60 pictures**, and that is not the randomiser: it is black at nominal settings too, with the designs' layers and with the prototype's own `LayerModel` (mean grey 0.00, real 2.69; log, 03:55). At the centre of the pit the superficial slab has no thickness, so no noise voxel falls into it. The export prototype, whose background has a fitted profile across the pit, gives 5.5 there.
- One draw in ten is "clean", every artifact off: 6 of the 60.

### 3.7 Fit with the package, tests, cost

- **Pattern.** The package already has one observation model, `vnv/observation.py`: `render(nodes, frame, seed)` draws a network as an expert labels a photograph, its `PARAMS` are measurements with the evidence in a comment each, overrides of unknown names are refused, and each rule has a random stream of its own. The thin volume fits that shape as a function (`render(network, layers, preset, seed)`; streams seeded with (seed, stream, volume); labels from the network, never from the picture). What does not fit yet: the evidence of a parameter is in `design.md`, not beside the number; a `Preset` is a frozen dataclass, so a misspelt name fails, but with a `TypeError` and without the list of names that the package's `parameters()` gives; nothing checks values.
- **Rules of the package it would have to meet.** Type hints: 2 functions lack them. Black at 94 characters: 202 lines to reflow. Imports: all are requirements already. Files read at run time must be package data: the response tables are written beside the code today; they would have to be computed in memory, or kept in the user's cache directory, or shipped as data for the fixed presets. Data rules: its presets are numbers; the ones fitted on ROSE-1 need the citation of the data set in the documentation; the fitting and measuring scripts read ROSE from a fixed scratch path and would have to read the cache directory and be skipped where it is absent, as the package's tests do.
- **Tests that could hold each part** (the prototype's `tests.py` computes these and writes numbers; it asserts nothing):
  - lumen: a straight vessel of known lumen deposits its volume to 1 % in the canvas, for both rasterisers and across the 4.5 um switch between them;
  - signal law: Su's phantom (channels 8 to 64 um) within a tolerance; a vessel without flow gives no signal; a saturated one the plateau;
  - widening and plateau against lumen: the response table is monotone and within bounds (Mo 2016, mean);
  - noise: a slab without vessels has no ridge and the level of Gao's law at three signal strengths;
  - slabs: a wide vessel whose axis lies below a boundary appears in both slabs; an empty pit gives an empty slab without error;
  - a field without artifacts equals the export of the noise-free signal and all artifact labels are empty;
  - determinism: digests of two processes; a seed after other work; independence of seeds (the three tests of section 3.2, as written in `tools/determinism.py`);
  - labels: every label within 0.2 px of the picture and at the right orientation, also under displacement (`tools/registration.py` fails today for the line labels and under displacement);
  - input: the 17 cases of `tools/edge_cases.py`, each either refused with a message that names the entry or accepted on purpose; none may cost memory before it is refused;
  - depth: a network that reaches below the usual retina (a disc field) loses no vessel, or the call says how many it lost;
  - the folder layout of the harness (`--check-only`).
- **Cost of 10,000 scans of 3 mm with all labels** (CPU seconds on this machine, 27 runs of section 3.1; profile in `out/profile_physics.json`).
  - One scan: acquisition 19.3 CPU s (median; 15.4 to 26.2), labels of three slabs 6.0 (3.8 to 10.9): about 25 CPU s, **70 CPU hours for 10,000**. If every scan draws its own preset, as `randomise` does in nine draws of ten, each needs a response table: 25 to 31 CPU s more by the prototype's own path (about 140 CPU hours in all), 10.5 CPU s more without the Otsu step (about 97). A 6 mm scan with labels costs 69 to 94 CPU s.
  - **What dominates is geometry that is computed again for every acquisition.** Of 24 CPU s under the profiler: the lumen of the eye per depth bin 13.8 s (`thin_bin` 6.5 s, `rasterise_wide` 6.8 s, `thin_samples` 0.5 s), the beam 5.4 s (blur of every bin 3.3 s, sweep of the A-scan 2.1 s), and about 5 s for all that belongs to one acquisition (voxel arithmetic, noise, sampling, slabs, export). A scene kept between acquisitions, as the export prototype has, would leave the 5 s. In the labels the time goes to 3.6 million Pillow calls, one segment at a time, for eight stroke labels in three slabs.
  - Memory: 0.8 to 1.2 GB per process at 3 mm, 1.6 to 2.0 GB at 6 mm.
  - Disk: 63 label arrays, 10.3 MB raw, 1.15 MB as compressed npz, and four pictures of 70 to 77 kB as PNG: 1.5 MB per scan, **15 GB for 10,000**. In the layout of the harness (pictures and five policy labels of 4 to 14 kB) under 0.4 MB per scan.

### 3.8 Room for later

Tried on units_fovea3 with `tools/later.py` (`out/later_physics.json`); what was not tried is said to be read from the code.

- **Another device.** A new device is a new `Preset` made with `replace`. A Cirrus-like pattern (245 x 245 A-scans exported at 1024 px) ran in 13 s and gave picture and labels of 1024 px, registered (the labels are drawn on the export grid). A square Spectralis-like pattern (512 x 512 over 2.9 mm) ran in 26 s. Mean projection (Heidelberg) is a setting (`projection="mean"`) and ran; its picture is dark (mean grey 13 against 45) until a display is fitted. What cannot be had without real exports of the device: the three noise numbers, the grain, the display and the residual of its removal, which were fitted per device.
- **A pattern with other numbers of A-scans and B-scans** (Spectralis 384 or 768 x 256 with unequal spacing): not supported. With 384 x 256 the acquisition ran, the picture came out 384 x 576 (the export scales both axes by one factor), and the labels failed with an `IndexError`. Unequal spacing of A-scans and B-scans has no parameter.
- **Another field.** The field is one number; 4.5 mm presets were made from the 6 mm ones with `replace` (section 3.1). The fixed volume height is the limit: section 3.1.
- **Disease.**
  - Capillaries without flow (speed 0 in a disc of 0.4 mm radius): at nominal settings the noise-free signal in the patch falls from 0.21 to 0.14 of the plateau (what is left are the arterioles and venules), outside it stays (ratio 1.000). The lumen label keeps the vessels (0.257 before and after), the visible label drops them (0.50 to 0.21 of the patch). The number of vessels with lumen but without signal is given as one count per slab (`perfused_not_seen`: 2,626 to 3,716), not as a map; a label "lumen without flow" is missing.
  - Slow flow (all speeds x 0.2): mean noise-free signal 0.238 to 0.188; with no speeds at all (saturated) 0.256. The flow response acts at nominal settings.
  - A microaneurysm written as a segment of no length with a radius of 30 um: drawn as a sphere (signal in it 0.16 to 0.94), in the lumen label (0.96) and visible.
  - Oedema, exudates, failing slab boundaries: through the layer model, which is the caller's object; not tried.
- **A volume as output.** The volume exists inside `render`: per acquired volume seven arrays of 50 x 304 x 304 float32 (decorrelation with and without replicas, residual, in-place signal, replica, noise, reflectance; 259 MB for the two volumes of AngioVue 3 mm), in bins of 5 um relative to the inner limiting membrane. There is no function that merges the two volumes or writes a volume in a device's geometry (curved retina, structural OCT beside it); B-scans of the angiogram could be cut from it today.

### 3.9 Faults, most serious first

Each was seen in a run or read in the code, as the section named says.

1. **Labels do not follow displaced B-scans, and nothing says so** (3.3). In displaced rows the label lies where the vessel is in the eye, up to 3.9 px from the picture in my enlarged test; at nominal settings about six lines per volume, by up to 1 px (Triton) or 3 px (AngioVue).
2. **Picture and labels disagree on which vessels are in a slab** (3.3). The picture takes the lumen from the volume, the labels sort a segment by the middle of its axis. In the field 6 mm from the fovea 51 % of the bright wide-vessel pixels of the superficial picture have no lumen label.
3. **"Visible" does not know the noise** (3.3). One threshold of 0.08 of the plateau for every slab and scan; in the deep complex 59 % of the centre line that is labelled visible is not above the noise (Dice with a threshold detector 0.49).
4. **The floor of the volume at 205 um** (3.1, 3.4). On the disc field 8 to 18 % of the segments lie below it and are not drawn, and where a slab lies below it the picture is black with a sharp edge (51 to 62 % of the deep-complex picture on one design). No message.
5. **The response table** (3.4). Labels need five renders of straight vessels per preset; the function that makes them also measures an Otsu width that the table does not use, which is more than half of the time and nearly all of the memory (1.6 GB at 3 mm, 4.6 GB at 6 mm, 6.1 GB if a rendering is held meanwhile); the cache lies beside the code and goes stale without a word (three of the six delivered tables were stale); the randomiser changes the preset in nine draws of ten, so that every scan needs a table of its own or gets labels up to 3.5 um wrong in width.
6. **One-pixel line labels half a pixel off** (3.3): centre lines and the thin label lie 0.46 to 0.60 px up and left of their vessels.
7. **`labels.make` asks for the field centre a second time** and returns empty labels without a word when it is left out for a field away from the fovea; the zone "as graded" marks 39 % of such a field (3.4).
8. **Label policies** (3.3): no policy for the ROSE-1 deep label; the thin label lacks the wide vessels' centre lines; the thick label is 17 % short in area and 29 % in length; strokes of the large-vessel label one pixel too wide; `kind` gives 22 % of artery pixels to capillaries and there is no label of artery and vein lumen.
9. **Cost without need** (3.7): three quarters of every acquisition is geometry of the eye that is computed again for each acquisition; the result of `render` keeps 259 MB of volumes alive.
10. **A seed is one acquisition only for one value of `outer`** (3.2).
11. **No check of input** (3.4): a field outside the network, depths in micrometres, a signed speed or an unknown bed go through without a message (section 3.4 has what each does).
12. **Scan patterns that are not square** give a picture of the wrong shape and labels that fail (3.8).
13. **The randomiser** has no measure of "how much", leaves the seeding to the caller, and its spread is not that of real pictures in several statistics (3.6).
14. Smaller: correlated noise wraps round the picture edge; the scan box is half a fine sample off when even; the bench tests compute numbers and assert nothing; no README; 202 lines to reflow; a slab that a device's rule leaves almost without vessels (PLEX deep on two designs) is not reported.

## 4. The export prototype (folder `export`)

### 4.1 Runs on networks its designer did not use

Same runs, with `python -I -B`: `Scene` once, two acquisitions of seed 1 (the second is timed, when the layer signals are cached), labels with the fine grid. The designs' layers reach it through my mapping of node depths (section 2), so each device's slab rule is applied from outside. "Segments below both slabs" are dropped by the prototype.

| field | preset | runs | segments in field (thousand) | scene CPU s | acquisition CPU s | labels CPU s | peak GB | mean grey: superficial / deep / all | segments below both slabs |
|---|---|---|---|---|---|---|---|---|---|
| fovea, 3 mm | angiovue_3mm | 3 | 49 to 88 | 3.5 to 4.4 | 2.2 to 2.9 | 7.8 to 9.2 | 0.99 to 1.14 | 83 / 81 / 119 | 0.000 |
| fovea, 3 mm | plex_3mm | 3 | 49 to 87 | 3.2 to 3.8 | 1.8 to 2.1 | 6.4 to 8.2 | 0.90 to 0.96 | 107 / 25 / 113 | 0.000 |
| fovea, 3 mm | triton_3mm | 3 | 49 to 87 | 3.5 to 4.4 | 2.0 to 2.4 | 7.8 to 9.7 | 0.96 to 1.06 | 109 / 62 / 122 | 0.000 |
| 3 mm field 6 mm temporal superior | angiovue_3mm | 3 | 28 to 47 | 3.1 to 3.4 | 2.0 to 2.6 | 6.5 to 7.0 | 0.96 to 1.04 | 60 / 73 / 101 | 0.000 to 0.003 |
| 3 mm field 6 mm temporal superior | plex_3mm | 3 | 27 to 47 | 2.8 to 2.9 | 1.7 to 1.9 | 5.9 to 6.5 | 0.84 to 0.88 | 87 / 18 / 93 | 0.000 to 0.002 |
| 3 mm field 6 mm temporal superior | triton_3mm | 3 | 27 to 46 | 3.6 to 3.8 | 2.1 to 2.3 | 7.3 to 8.1 | 0.96 to 1.04 | 89 / 61 / 106 | 0.000 to 0.001 |
| fovea, 6 mm | angiovue_6mm | 3 | 219 to 377 | 7.8 to 9.4 | 4.2 to 5.2 | 17.2 to 21.4 | 1.76 to 1.96 | 89 / 76 / 119 | 0.000 |
| fovea, 6 mm | plex_6mm | 3 | 215 to 370 | 10.1 to 13.1 | 5.7 to 6.6 | 25.3 to 28.3 | 2.30 to 2.45 | 99 / 40 / 105 | 0.000 |
| fovea, 6 mm | triton_6mm | 3 | 222 to 382 | 5.1 to 6.7 | 2.1 to 2.5 | 10.9 to 14.2 | 1.10 to 1.22 | 111 / 58 / 122 | 0.000 |
| disc | angiovue_3mm | 3 | 54 to 88 | 3.2 to 4.4 | 2.4 to 2.8 | 7.5 to 9.8 | 1.06 to 1.13 | 98 / 69 / 120 | 0.000 to 0.003 |
| disc | angiovue_4p5mm | 3 | 143 to 201 | 6.8 to 8.7 | 4.3 to 5.0 | 15.5 to 20.4 | 1.70 to 1.91 | 96 / 68 / 118 | 0.000 to 0.001 |
| disc | plex_3mm | 3 | 55 to 88 | 3.4 to 4.6 | 1.8 to 2.3 | 6.7 to 9.0 | 0.99 to 1.11 | 91 / 39 / 105 | 0.000 to 0.067 |
| disc | triton_3mm | 3 | 54 to 87 | 3.4 to 4.2 | 1.9 to 2.5 | 7.2 to 9.2 | 1.02 to 1.09 | 123 / 57 / 128 | 0.000 to 0.001 |
| disc | triton_4p5mm | 3 | 146 to 205 | 4.2 to 5.2 | 2.1 to 2.7 | 9.9 to 11.3 | 1.06 to 1.12 | 117 / 57 / 124 | 0.000 |

- **It ran on every network with every preset that fits the field**: 42 runs with the designs' layers and 7 as delivered, none with an error; every picture and linear array is finite, 8 bit and of the device's size.
- **Time.** At 3 mm the scene costs 2.8 to 4.6 CPU s, a further acquisition 1.7 to 2.9 CPU s and the labels 5.9 to 9.8 CPU s. That is two to three times the cost on the stand-in networks (1.3, 0.9 and 4.8 CPU s at AngioVue 3 mm, table below; the design gives 1.0 to 1.5, 0.5 to 0.6 and 3.3 to 4.9 s there, and 0.7 GB with labels at 3 mm and 0.7 to 1.4 GB at 6 mm). At 6 mm 5.1 to 13.1, 2.1 to 6.6 and 10.9 to 28.3 CPU s, growing with the number of pixels (Triton 320, AngioVue 400, PLEX 500) more than with the number of segments. The labels cost three times an acquisition.
- **Memory.** 0.84 to 1.14 GB at 3 mm. At 6 mm 1.1 to 1.2 GB (Triton), 1.8 to 2.0 GB (AngioVue) and 2.3 to 2.45 GB (PLEX): the peak is in the labels with the fine grid of 2,000 px; scene and acquisition alone stay near 1.0 GB.
- **The slabs.** By itself the prototype cuts every device's slabs at the same two flat depths. With the rule of each device applied from outside it shows the same nearly empty PLEX deep slab as the thin volume (section 3.1): in the 6 mm picture of the units design the left two thirds of the deep slab have no vessels, with a sharp line where they begin (`out/sheets/fovea6_export_units.png`).
- **Away from the fovea, wide vessels leave the superficial slab.** A segment is in one slab, by the depth of its axis. The share of the length of vessels with a lumen of 20 um and more whose axis lies below the superficial slab, computed from the networks and the designs' layers without rendering (`tools/wide_in_slab.py`; in brackets the share that lies below the deep slab as well and is dropped); it is 0.00 in both 3 mm fields at the fovea for every design and rule:

| field | design | AngioVue rule | Triton rule | Zeiss rule |
|---|---|---|---|---|
| fovea, 6 mm | mesh | 0.00 | 0.00 | 0.00 |
| fovea, 6 mm | units | 0.01 | 0.00 | 0.00 |
| fovea, 6 mm | growth | 0.04 | 0.01 | 0.00 |
| 3 mm field 6 mm temporal superior | mesh | 0.10 | 0.02 | 0.02 |
| 3 mm field 6 mm temporal superior | units | 0.39 | 0.10 | 0.02 |
| 3 mm field 6 mm temporal superior | growth | 0.40 | 0.13 | 0.03 |
| disc, 4.5 mm | mesh | 0.26 (0.09) | 0.09 (0.04) | 0.35 (0.27) |
| disc, 4.5 mm | units | 0.01 | 0.00 | 0.01 |
| disc, 4.5 mm | growth | 0.02 | 0.01 | 0.02 |

  In the field 6 mm from the fovea, with the AngioVue rule, 79 to 88 % of that length has a lumen that reaches 5 um or more into the superficial slab: a device, and the thin volume, show those vessels in the superficial picture; here they are in the deep picture only.
- **On the disc** it runs. On the mesh design, whose layer file lets all inner boundaries meet inside the disc, the trunks come out in capsule-shaped pieces, some in the superficial and the rest in the deep picture, and with the Zeiss rule the whole disc is black in both slabs, vessels included (the slab shrinks to 24 to 81 um there and the trunks lie below it; 6.7 % of the segments are dropped; `out/sheets/disc_export_mesh.png`). On the units and growth designs the trunks are whole in the superficial picture, with a few pieces where an axis dips through the boundary (`out/sheets/disc_export_units_growth.png`). Nothing is raised or reported in either case.

**As delivered** (the raw tables, the prototype's `StandinLayers` with flat boundaries at 91 and 200 um):

| network | preset | segments in field (thousand) | scene CPU s | acquisition CPU s | labels CPU s | peak GB | mean grey: superficial / deep / all | segments below both slabs |
|---|---|---|---|---|---|---|---|---|
| units_disc4p5 | angiovue_3mm | 89 | 4.3 | 3.2 | 9.1 | 1.12 | 58 / 93 / 117 | 0.202 |
| units_fovea3 | angiovue_3mm | 87 | 4.3 | 3.4 | 9.3 | 1.15 | 85 / 80 / 119 | 0.000 |
| units_fovea3 | plex_3mm | 87 | 4.5 | 2.4 | 9.1 | 1.02 | 79 / 67 / 113 | 0.000 |
| units_fovea3 | triton_3mm | 87 | 4.9 | 2.7 | 10.5 | 1.14 | 93 / 79 / 122 | 0.000 |
| units_fovea6 | angiovue_6mm | 343 | 10.3 | 5.9 | 23.1 | 2.06 | 93 / 68 / 116 | 0.000 |
| standin_fovea3 | angiovue_3mm | 16 | 1.3 | 0.9 | 4.8 | 0.65 | 77 / 80 / 115 | 0.000 |
| standin_fovea6 | angiovue_6mm | 62 | 2.8 | 1.5 | 9.4 | 1.02 | 79 / 76 / 113 | 0.000 |

- **As delivered, AngioVue, Triton and PLEX cut the same slabs**: on the units network the superficial slab holds a lumen area fraction of 0.303 and the deep slab 0.238 to 0.239 with all three presets. With each device's rule applied from outside they hold 0.284 and 0.261 (AngioVue), 0.385 and 0.139 (Triton), 0.456 and 0.015 (PLEX); the thin volume, which applies the rules itself, gives 0.291 and 0.265, 0.397 and 0.144, 0.466 and 0.015 on the same eye. So the two prototypes agree on what a slab holds once they are given the same layers and rules.
- **On the disc as delivered, a fifth of the network disappears without a word**: 20.2 % of the segments of the units disc field lie below the flat deep boundary at 200 um and are dropped, and most of what is left lands in the deep slab (mean grey 58 in the superficial picture, 93 in the deep one).

### 4.2 Determinism

Same tool, same scene.

- **Same call in two fresh processes** (different `PYTHONHASHSEED`): 82 of 82 arrays byte-identical (four pictures, four linear slabs, three noise-free signals, 71 labels on both grids).
- **Same seed after other work** (other seeds, a randomised acquisition, a defocused one with motion and a blink on the same `Scene`, another `Scene` of another preset): byte-identical. The network tables are untouched.
- **One slab alone** gives the picture it gives together with the others.
- **Different seeds are independent.** A field without vessels, seeds 1 and 2: 0.017 (superficial), -0.005 (deep), -0.007 (all beds); the 0.017 is the pit profile that both share in the mean, not shared random numbers. Speckle on wide vessels, seeds 7 and 8: 0.021 (13,515 pixels).
- **Slabs of one acquisition share vessels and speckle but not background.** On a field without vessels the picture of all beds correlates 0.002 with the maximum of the superficial and the deep picture: each slab draws its background from a stream of its own. A device cuts all slabs from one volume. This matters as soon as two slabs of one scan are used together (a method that removes projections, a network fed several slabs).
- **The randomiser does not keep its promise about seeds.** `randomise.draw` says that every draw is made whatever `amount` and population are, "so that a seed means the same scan at every setting". Of 200 seeds the motion factor differs between `amount` 1 and 0.5 in 32 and between the "clinic" and "healthy" rates in 39: the size of a tilt or a vignette is drawn only when its rate test passes, which shifts every later draw.
- Triton pictures go through a JPEG encoder; the bytes repeat on this machine, and whether they repeat with another JPEG library was not tried.

### 4.3 Labels

`labels.labels(scene, shot)` gives 67 arrays: on the acquisition grid and, for most, on the fine grid four times finer (110 MB raw, 8.1 MB as compressed npz; 45 arrays and 10.6 MB raw without the fine grid). Exact: `lumen_<slab>`, `lumen_artery`, `lumen_vein`, `lumen_capillary`, `bed_<n>`, `centreline_<slab>` (radius), `centreline_kind`, `calibre`, `zone_<slab>`. As a grader would draw: `visible_<slab>`, `visible_kind_<slab>`, `zone_visible_<slab>`. Policies: `policy_octa500_large`, `policy_rose_thick`, `policy_rose_thin`, `policy_rose`, `policy_rose_deep`, `policy_giarratano`. Artifacts: `replica`, `replica_left`, `removed_flow`, `shadow`, `white_lines`, `row_raise`, `blink`, `band_gain`, `displacement_um`, `doubling_um`, `reflectance_log10` and its parts.

**Registration** (same tool; `out/registration_export.json`).

- Orientation is right: correlation 0.28 to 0.92 at the true orientation, 0.03 to 0.15 at the best of the others.
- Every label that is reduced from the fine grid lies +0.09 to +0.15 px below and right of the picture, in both axes, on both presets; `visible_kind`, the one label taken by subsampling, lies at 0.00. Cause read in the code: the picture is sampled at the third of the four fine pixels of an A-scan, the labels average all four: 1/8 px (1.2 um at 3 mm). Constant and harmless, and easy to remove.
- **The labels follow displaced B-scans, as the design says.** Triton (one volume), steps enlarged to 30 um SD: 253 of 320 rows displaced by 2.7 px on average; offset between label and picture 0.14 px in the displaced rows and 0.14 px in the others (largest block 0.19 px), for lumen, visible, centre line, ROSE thick and ROSE thin.
- Two merged volumes with displacement (AngioVue): the lumen label is the mean of the two displaced maps and keeps r = 0.93 with the picture; centre lines and policies are drawn in the geometry of the first volume only (stated in `labels.py`), and `doubling_um` says where the two disagree (mean 20 um, largest 39 um in this draw).
- Artifact maps: no row of the picture changed under motion without being marked (all 320 changed and all are marked, since a displacement step lasts to the end of the scan; not a sharp test).
- **Size.** Labels are on the acquisition grid; the picture is resampled to `export_pixels`. A preset with 245 A-scans exported at 1,024 px gives a picture of 1,024 px and labels of 245 px (980 on the fine grid): they have to be resampled by the user for every device whose export grid is not its acquisition grid.
- **Artery and vein.** `lumen_artery` and `lumen_vein` are exact. `visible_kind` is not: arteries and veins share a layer and are told apart "by the nearer lumen", ties going to the artery. Of the pixels that are more than half artery lumen 94 % are labelled artery and 6 % capillary; of the vein pixels 82 % vein, 13 % artery, 5 % capillary; where both overlap, 97 % artery (`out/av_export.json`).

**Is "visible" what is above the noise?** (same detector; 20 noise seeds.) The label's threshold is the 97.5th percentile of the slab's background at the signal strength of the scan, computed from the preset: 35.9 and 60.0 grey, where my renders without vessels give 37 and 61.

| | superficial | deep |
|---|---|---|
| share of pixels above the noise / labelled visible | 0.60 / 0.53 | 0.59 / 0.59 |
| Dice | 0.94 | 0.94 |
| labelled pixels that are above the noise | 0.995 | 0.94 |
| centre-line pixels labelled visible but not above the noise | 0.000 | 0.004 |
| centre-line pixels above the noise but not labelled | 0.000 | 0.000 |

The label is what a threshold detector finds, a little narrower (it is drawn at half height). In this scene every vessel is visible, because the prototype draws every capillary bright (the measuring judge finds it too bright), so the test does not show the rule near its limit.

**Policies against the public labels** (same six scenes, same measures).

| label | measure | public | export |
|---|---|---|---|
| Giarratano, every visible vessel (91 px regions) | pixel fraction | 0.453 (0.326 to 0.479) | 0.662 |
| | length mm/mm2; stroke px | 28.0; 1.64 | 24.5; 2.70 |
| OCTA-500 3 mm, large vessels | pixel fraction | 0.065 (0.060 to 0.073) | 0.087 |
| | length mm/mm2; stroke px | 2.82; 2.35 | 2.62; 3.31 |
| ROSE-1 superficial, thick | pixel fraction | 0.150 (0.133 to 0.167) | 0.239 |
| | length mm/mm2; stroke px | 5.80; 2.55 | 7.80; 2.98 |
| ROSE-1 superficial, thin | pixel fraction; length mm/mm2 | 0.079; 9.36 (7.65 to 12.3) | 0.117; 12.4 |
| ROSE-1 superficial, gt (thick or thin) | pixel fraction | 0.204 (0.172 to 0.215) | 0.336 |
| share of the thin label inside the thick one | | 0.50 | 0.20 |
| ROSE-1 deep (lines round the zone) | pixel fraction; length mm/mm2 | 0.009; 1.10 | 0.013; 1.28 |
| ROSE-1 deep, distance from the picture centre: 5th, 50th, 95th percentile (px) | | 25, 47, 63 | 60, 121, 179 |

Lengths are near; strokes are too wide, so every pixel fraction is 34 to 65 % above the public one. The thin label is chosen to have 10.0 mm/mm2 (the widest capillaries until that length is reached, whatever the picture shows) and measures 12.4: reduced from the fine grid with "any", the line is two pixels thick at steps. It lacks the wide vessels' centre lines. The deep label is the widest deep segments anywhere in the field, not a ring round the zone, as its designer says. The large-vessel label is the same as the thin volume's (right length, strokes a pixel too wide).

**Folder layout of the harness.** The three sets (`out/policy/simset_export_{svc,inner,dvc}`) pass `evaluate_simulated.py --check-only`. Added from outside: the wide vessels' centre lines in `labels/thin`.

### 4.4 The code

- **Size.** The model is `instrument.py` (729 lines; `render` is 147 lines with six inner functions), `raster.py` (295), `labels.py` (259; one function of 154 lines with six inner functions) and `randomise.py` (111): 1,394 lines, plus `presets_fitted.json` (16 kB). `README.txt` names every script and how to run it.
- **Dependencies of the model.** numpy, scipy, Pillow; pandas only through the tables it is given. scikit-image is used by the measurement scripts alone.
- **Structure.** `Preset` (33 fields, with a `Background` and a `Display` per slab and one `Motion`), `Scene` (once per eye and preset: the layers slab x {large, capillary} x bed with their exact lumen coverage on a grid four times finer than the A-scans), `render(scene, seed, strengths)` giving a `Shot` (pictures, linear values, noise-free signal, what acted where), `labels.labels(scene, shot)`, `randomise.draw`. The split into a costly scene and a cheap acquisition is what a data-set generator wants.
- **Style.** 65 of 68 functions carry full type hints; 281 lines are longer than 94 characters (longest 192), with several `# fmt: skip`.
- **Checks of input.** Four `ValueError`s of its own (unknown noise family, unknown removal rule, bad reduction, `amount` outside 0 to 1). The same 17 cases (`out/edge_export.json`): a negative or fractional seed, a slab that does not exist and a missing `bed` column raise by accident of numpy or Python. Without a message: a field outside the network and an empty segment table (a picture of background, empty labels); a NaN coordinate (segments dropped); radius 0 and negative radius (both not drawn); signed speeds and a missing `speed` column (no effect: speeds are not used, section 4.8). **A strength that does not exist is ignored without a word** (`strengths` is a plain dict laid over the defaults), so a misspelt `defocus` for `defocus_um` gives the picture without defocus. Depths in micrometres end in `ValueError: zero-size array to reduction operation maximum which has no identity`: an accident (every segment is below both slabs and no layer is left), not a check.
- **New columns in the network format.** Harmless: it ran on tables with eleven columns it does not know. It reads the same columns as the thin volume; `speed` is read and, in all six fitted presets, not used (section 4.8). A kind that it does not know (tried: 7) is drawn as a large vessel, because everything that is not kind 3 is "large", and appears as 7 in `centreline_kind`; an unknown bed (tried: 9) gets a layer and a label `bed_9` of its own. That is the friendlier behaviour for a format that grows, and still silent.
- **What it drops in silence.** A segment whose axis lies below the deep slab becomes part of no layer and of no label (slab index 2 is never drawn). With my first, faulty layer adapter this hid 10 % of a network without any message (log, 02:17).
- **Layers.** `Scene` asks its layer object for `boundaries()`, two flat depths, and `slab_of(depth)`; `raster.split_at_depths` cuts at flat depths; the pit is a fixed profile round the outline of the avascular zone (`PIT_FLAT`, `PIT_EDGE`, `PIT_RIM`), not taken from the layer object; `StandinLayers.thickness_um` is never called. The preset's `slab_rule` is a sentence that no code reads, so AngioVue, Triton and PLEX cut the same slabs. A layer model with boundaries that change over the field cannot be given without changing `Scene` and `raster`.
- **Caches and hidden state.**
  - The presets exist twice: as Python defaults in `instrument.py` and in `presets_fitted.json`, which replaces them at import if it is there. Without the file 23 to 35 of the 84 values of a preset are others (Triton: beam 11.8 instead of 8.6 um, B 0.32 instead of 0.6, removal residue 0.1 instead of 0.48), `plex_3mm_unsharp` does not exist, and nothing says so (`out/presets_with_json.json`, `out/presets_without_json.json`).
  - `Scene._signal_cache` keeps the noise-free signal of every layer for every beam width and fast axis that was ever asked for and never drops one. Four renders with three beam widths left 96 entries and 630 MB (section 4.2); in 30 randomised acquisitions of one scene (AngioVue 3 mm) the entries went from 32 to 288 and the process from 574 to 2,180 MB, about 200 MB for each of the eight acquisitions that drew a defocus (section 4.6).
  - Random streams are named, and the name is turned into a number by a sum of character codes. The 76 names in use with up to 16 layers give 76 different numbers; other names could collide. `numpy.random.SeedSequence` takes a tuple and needs no hash.
  - In the fitting code (not the model) `fitlib.scene_for` changes `scene.preset` in place and `analysis.FOVEA` is a module variable set from outside.
- **Numerical fragility.**
  - Pillow fills polygons and discs slightly fat; `raster.py` subtracts 0.31 and 0.40 drawing pixels, measured on this Pillow, and `raster.calibrate()` repeats the measurement. A test has to hold it, or a new Pillow moves every lumen by a fraction of a micrometre.
  - The picture is sampled at the third of the four fine pixels of an A-scan, the labels average all four: 1/8 pixel between them (section 4.3).
  - Triton pictures pass through a JPEG encoder and decoder. On this machine the bytes repeat; another JPEG library may give other bytes, so a test on digests can hold only for one environment (not tried: one machine).
  - Pictures are resampled to `export_pixels`, labels are not: a preset with 245 A-scans exported at 1,024 px gives a picture of 1,024 px and labels of 245 px (section 4.3).
- **Data in presets and code.** `presets_fitted.json` holds scalars and two-number ranges only (walked through: the longest list has two entries). No array, histogram, texture or patch from any image is stored anywhere in the code. Numbers fitted on the restricted ROSE-1 and on UT-FSOCTA (research-only agreement) are in the AngioVue 3 mm preset (background: 24 numbers; pit profile: 3; display white and the 84 grey levels; speckle; smoothing; removal residue) and in the label policies (strokes and lengths of the ROSE-1 labels); numbers fitted on OCTAGON (CC BY-NC) in the Triton presets (and the JPEG quality, read from its files). They are written as the optimiser left them (0.03809950174000282), and the evidence for each is in `design.md` and the fit scripts, not beside the number.
  - Outside presets and code, in the designer's working folder: `work/real_part0.json` and `work/real_part1.json` hold three grey-level histograms of 256 bins for every real picture that was measured, 117 entries of ROSE-1 pictures and 167 of UT-FSOCTA among 1,730. They are statistics, no model code reads them, and they should not be shipped per picture. Two working pictures show UT-FSOCTA images (`work/look_faz_crops.png`, `work/look_angiovue_open.png`), which were to be shown in no sheet. Every sheet with a ROSE image is under `restricted/_sheets/export/`, and `look.py` refuses to write one elsewhere; a search for the 39 ROSE-1 superficial images in 11 working pictures of both designers found none (`tools/audit_pictures.py`: correlation peaks 0.44 to 0.53, the level of unrelated pictures).

### 4.5 Parameters

Same count (`out/parameters_export.json`).

| | numbers |
|---|---|
| in one preset (33 fields: 25 scalars, 3 backgrounds of 8, a display of 5, a motion of 16) | 70 |
| module and function constants that shape a picture (pit profile, loss of flow with reflectance, depth cells, line texture, floaters) | 26 |
| in `randomise` (rates and distributions) | 29 |
| in the labels | 11 |
| **all** | **136**, plus 8 numerical settings |
| a published value used unchanged | 18 |
| arithmetic on published values, or counted on open grades | 11 |
| fitted on real pictures | 47, of which 42 on sets that include ROSE-1 and 39 on sets that include OCTAGON or UT-FSOCTA |
| assumed or set by eye | 60 (10 of the 16 motion numbers, the shapes and sizes of floaters, tilt, vignette and defocus, scan duty, shadow, the axial gate switched off, tail speckle, the unsharp option) |

The export prototype has more numbers because it fits what the thin volume derives: every slab of every device has a background of its own (8 numbers), where the thin volume has one noise rule for the volume. That is why its zone statistics meet the real ones and why a device without real exports on disk cannot be given a preset.

Fitted parameters that the data cannot tell apart:

- `removal_residue` and `removal_alpha`: set equal by assumption and fitted on one number (the grey on large superficial vessels in the deep slab).
- The beam (8.6 um), `overlap_b` and `smooth_px`: Mo's widening is met only if all blur beyond the bench beam is placed after the overlap law; that split is assumed. Triton's B (0.6) and smoothing (0.55 px) share two numbers (edge of wide vessels, brightness of the thinnest).
- A background: `scale`, `offset`, `cells`, `cells_tissue`, `tissue`, `tissue_power`, the family and two correlation lengths on the mean, SD, share of zeros and its fall towards the zone edge, skewness and two autocorrelations of one slab: just determined. For PLEX, `tissue` 0.05 and `tissue_power` 3 "only reproduce the observation" that gaps are darker than the pit.
- Motion: `line_rate`, the share of strong lines and the four ends of the two strength ranges on the count of bright rows and of row steps; AngioVue's line strengths on nothing, because its real pictures show no line to fit; `break_um` on nothing.
- `tail_weight` (0.61) is measured on AngioVue HD 6 mm without removal and carried to Triton and PLEX.

### 4.6 Randomisation for training data

`randomise.draw(preset, seed, amount, population, only)` returns strengths; the preset is not touched, so one `Scene` serves every acquisition of an eye and the labels need nothing new. It draws ten things:

| what | drawn as | source the design names |
|---|---|---|
| signal strength (log10 of reflectance) | N(0, 0.10), cut at -0.35 and +0.20 | Gao 2016 |
| display gain; speckle | log-normal, SD 0.05; SD 0.10 | spread between real pictures of one device (fitted) |
| defocus | rate 0.19 (3 mm, clinic) or 0.02 (healthy); 3 to 10 um, a sixth 10 to 20 um | rates: AROMA grades, Abu-Yaghi 2022; size assumed |
| tilt; vignette (6 mm only); floaters | rate 0.07; -; rate 0.15, by a Poisson number | same; sizes and shapes assumed |
| blink | rate 0.10, a band of 3 to 12 B-scans | Abu-Yaghi 2022; width assumed |
| motion | gamma(1.5) with mean 1 on the rates of the preset | over-dispersed line counts in OCTAGON (fitted) |
| tails | N(1, 0.11) | Edmond, 80 pairs (fitted) |

`amount` in 0 to 1 scales every probability and size, `population` chooses between rates of healthy volunteers and of a clinic, `only` keeps single entries, `NONE` switches everything off. This is the more usable design. Its faults: the promise that a seed is the same scan at every setting does not hold (section 4.2); beam, display white and background level are never varied beyond the three scalar factors, and the black level, the grey-level count and the grain of the background stay fixed.

**Spread of 60 randomised acquisitions against real pictures of the same device** (`tools/randomise_run.py`: 30 draws at `amount` 1 with the "clinic" rates on each of two networks, superficial slab; nine statistics of `tools/spread_stats.py`, by one definition for real and rendered pictures, with seven checks on synthetic pictures; `out/spread_summary.json`). The number is the SD over the rendered pictures divided by the SD over the real pictures; below 0.67 I call the spread too narrow, above 1.5 too wide. The rendered pictures are two eyes and the real ones 36 to 137 eyes, so the comparison is hard on "too wide" and soft on "too narrow".

| statistic | AngioVue 3 mm (ROSE-1 superficial, 39) | Triton 3 mm (OCTAGON healthy, 36) | PLEX 3 mm (AROMA, all grades, 137) |
|---|---|---|---|
| median grey | 1.08 about right | 1.97 too wide | 6.27 too wide |
| 99th percentile of grey | 1.44 about right | 3.49 too wide | 2.91 too wide |
| mean grey in the core of the zone | 0.68 about right | 0.55 too narrow | 1.60 too wide |
| share of black pixels in the core of the zone | 0.38 too narrow | 0.60 too narrow | 1.05 about right |
| sharpness (gradient over contrast) | 0.92 about right | 0.97 about right | 1.45 about right |
| share of power beyond 0.25 cycles per pixel | 1.16 about right | 0.61 too narrow | 0.44 too narrow |
| banding of rows | 0.86 about right | 0.89 about right | 2.16 too wide |
| line events along rows per picture: real / rendered | 0.23 / 0.48 | 0.72 / 1.32 | 0.09 / 0.37 |
| line events along columns per picture: real / rendered | 0.36 / 0 | 1.81 / 0 | 0.18 / 0 |

- For AngioVue the spread is about right in seven of nine statistics. That is the device whose real pictures the designer had most of.
- **The brightness of PLEX pictures varies six times too much** (median grey 122 with an SD of 32; the 137 real pictures, of every quality grade, 43 with an SD of 5). The PLEX preset lets the flow signal follow reflectance (`flow_amplitude_coupling`), so the drawn signal strength of the scan scales the whole picture, where the device's exports are levelled. Triton: twice too much.
- Line events along rows are two to four times as frequent as in the real pictures, and none of the 180 pictures has one along the columns, where real AngioVue pictures have them as often as along rows (two volumes with crossed fast axes; the prototype draws lines from the first volume only). For Triton the real count of 1.8 per picture is two columns in nearly every picture, probably a frame of the export and not motion.
- Grain and zone core vary too little on Triton and PLEX: nothing draws the grain or the level of the background.
- With `population="healthy"` (Triton, against the same healthy OCTAGON pictures): brightness still twice too wide (1.89); line events along rows 1.28 per picture against 0.72, the same as with the clinic rates, because motion does not depend on the population; sharpness then varies too little (0.53), defocus being rare.
- The levels themselves (median grey 77 against 46 on AngioVue, 105 against 63 on Triton, 122 against 43 on PLEX with these networks) are the measuring judge's subject.
- Cost and memory of the run: 2.5, 1.5 and 1.2 CPU s per acquisition (superficial slab alone); the cache of a scene grew from 32 to 288 entries and the process from 574 to 2,180 MB in 30 acquisitions (AngioVue).

### 4.7 Fit with the package, tests, cost

- **Pattern.** As a function it fits the shape of `vnv/observation.py` as well (`render(scene, seed, strengths)`; named streams; labels from the network; the sentence of its design, "no step creates a vessel", is the package's rule for an observation model). Its split into `Scene` and `render` is the package's `grow_eye` once, draw many. What does not fit yet: presets as a JSON file of unrounded optimiser output without evidence beside the numbers, read at import and duplicated in the code; `strengths` as a dict in which unknown names pass; the layer interface.
- **Rules of the package it would have to meet.** Type hints: 3 functions lack them. Black at 94 characters: 281 lines to reflow, `# fmt: skip` to remove. Imports: all are requirements already. `presets_fitted.json` would become package data (`PACKAGE_DATA`, `MANIFEST.in`) or, better, a Python table like `PARAMS` with a comment per number. Data rules: numbers only, as required; the numbers fitted on ROSE-1 need the citation. The fit scripts read the restricted folder by a fixed path.
- **Tests that could hold each part** (`channels.py` computes the bench tests and writes numbers; it asserts nothing):
  - raster: drawn width of straight lumens within 0.1 um of the true width at any angle (`raster.calibrate`), so that a new Pillow cannot move it unseen;
  - law: Su's channels; Mo's widening; plateau of a wide vessel equals 1 in a field without artifacts;
  - background: mean, SD and share of zeros of a slab without vessels against the numbers the preset was fitted to; the slope of Gao's law;
  - slabs: a wide vessel across a boundary is in both slabs (fails today outside the fovea, section 4.1);
  - `QUIET` gives the display of the noise-free signal, and every artifact map is empty;
  - determinism and independence as in section 4.2, plus: slabs of one acquisition share their background (fails today), a seed is the same scan at every `amount` (fails today), the cache of a `Scene` stays bounded (fails today);
  - labels: every label within 0.2 px of the picture, at the right orientation and under displacement (passes), of the picture's size for every preset (fails for `export_pixels` other than `pixels`);
  - presets: the file and the code agree, every name is known;
  - input: the 17 cases of `tools/edge_cases.py`, each either refused with a message that names the entry or accepted on purpose; none may cost memory before it is refused;
  - depth: no segment is left in no slab without a count of them being returned;
  - the folder layout of the harness (`--check-only`).
- **Cost of 10,000 scans of 3 mm with all labels** (27 runs of section 4.1; `out/time_export_labels.json`; profile in `out/profile_export.json`).
  - Scene 3.6 CPU s (median; 2.8 to 4.6), first acquisition 3.9, each further one 2.2 (1.7 to 2.9), labels 7.8 (5.9 to 9.8). A new eye for every scan: about 15 CPU s, **43 CPU hours for 10,000**. Four acquisitions of each eye: about 11 CPU s per scan, 31 CPU hours. A 6 mm scan with labels: 13 to 35 CPU s after a scene of 5 to 13.
  - **What dominates is the labels**, two thirds of a scan. Most label arrays do not depend on the acquisition unless B-scans are displaced, and could be made once per scene. Within a further acquisition all of the time (2.97 of 2.99 CPU s) is the drawing of 49 fields of gamma random numbers on the fine grid, the speckle and background of every layer.
  - Memory: 0.84 to 1.14 GB per process at 3 mm; 1.1 to 2.45 GB at 6 mm, the labels with the fine grid being the peak; plus the cache of section 4.4, which grows in a long run.
  - Disk: with the fine grid 67 arrays, 110 MB raw, 8.1 MB as compressed npz (the fine arrays are float32 where one byte would do): 8.4 MB per scan with four pictures, **84 GB for 10,000**. Without the fine grid 45 arrays, 10.6 MB raw, 1.6 MB compressed: 1.9 MB per scan, 19 GB. In the layout of the harness under 0.4 MB per scan.

### 4.8 Room for later

Same trials (`out/later_export.json`).

- **Another device.** A square Spectralis-like pattern (512 x 512 over 2.9 mm) ran and its labels fit. A Cirrus-like pattern (245 A-scans exported at 1024 px) ran, but the picture is 1024 x 1024 and the labels are 245 x 245 (980 on the fine grid): for every device whose export grid is not its acquisition grid (Zeiss exports 1024 px) the labels have to be resampled by the user. A new device needs, beyond the pattern, 24 background numbers, a display, speckle and smoothing fitted on its real exports; without real pictures there is nothing to start from, because the background is fitted, not derived.
- **A pattern with other numbers of A-scans and B-scans, unequal spacing, mean projection:** cannot be written down. The preset has one number `pixels`; the maximum over layers is written into `render`.
- **Another field.** One number. Outside the fovea the slab assignment by axis fails (section 4.1), and the pit profile is tied to the outline of the avascular zone.
- **Disease.**
  - Capillaries without flow: with the presets as fitted nothing changes (signal in the patch 0.366 before and after): `alpha0_per_ms` is `None` in all six, so speeds are not read and a lumen without flow is drawn at full brightness. With `alpha0_per_ms = 2` the signal in the patch falls from 0.33 to 0.17 and the visible label from 0.50 to 0.20 of the patch; the lumen label stays (0.252), and so does `policy_rose_thin` (0.106 before and after), which picks capillaries by width whatever the picture shows. There is no label "lumen without flow".
  - Slow flow (speeds x 0.2): no change as fitted; with `alpha0_per_ms = 2` the mean signal goes from 0.358 to 0.285. Switching the response on also changes the healthy picture (0.388 to 0.358), so the presets would have to be fitted again with it.
  - A microaneurysm as a segment of no length: drawn as a disc (signal 0.35 to 0.95), in the lumen label (0.94) and visible.
  - Oedema, thinning: would need the layer interface that is missing.
- **A volume as output.** None exists and none can be made: every step works on pictures of layers in the plane of the en face image. Slabs other than the three it knows (superficial, deep complex, both) need new layers and new fitted backgrounds.

### 4.9 Faults, most serious first

1. **The slabs are not the device's** (4.4, 4.1). A segment belongs to one slab by the depth of its axis against two flat depths; the device's slab rule is a sentence in the preset that no code reads, so AngioVue, Triton and PLEX cut the same slabs; a layer model that changes over the field cannot be given. I gave it the designs' layers by moving every node in depth from outside.
2. **Wide vessels switch slab along their course** (4.1). A trunk whose axis lies below the boundary is in the deep slab only, whatever its lumen reaches: 39 to 40 % of the wide-vessel length of the field 6 mm from the fovea on two designs (AngioVue rule), and pieces of trunks on the disc. A device shows such a vessel in the superficial slab.
3. **What lies below the deep slab is dropped without a word** (4.4): no layer, no label, no count.
4. **The flow response is switched off in all six presets** (4.8). Speeds are read and not used; a lumen without flow is drawn at full brightness. Switching it on changes the healthy picture, so the presets would have to be fitted again.
5. **Slabs of one acquisition do not share their background** (4.2): correlation 0.002 where a device gives 1.
6. **Policy labels** (4.3): strokes too wide, so that every pixel fraction is 34 to 65 % above the public label; the thin label is the widest capillaries up to a fixed length, whatever the picture shows, and stays when the capillaries lose their flow; the deep label is not a ring round the zone; `visible_kind` gives 13 % of vein pixels to arteries.
7. **The presets exist twice** (4.4): the JSON file replaces 23 to 35 of the 84 values of each preset in the code at import; without the file other pictures come out and nothing says so.
8. **Labels are on the acquisition grid, the picture on the export grid** (4.3, 4.8): for a device that resamples (245 A-scans to 1,024 px) they do not fit.
9. **`Scene` keeps every noise-free layer signal it ever made** (4.4, 4.6): memory grows with every new beam width.
10. **The randomiser's promise about seeds does not hold** (4.2), and it varies neither beam nor black level nor grain (4.6).
11. **A new device cannot be given a preset without its real exports** (4.5, 4.8): 24 background numbers per device are fitted, not derived. No volume, no mean projection, no pattern with other numbers of A-scans and B-scans.
12. **`strengths` is a dict in which a misspelt name passes** (4.4); a field outside the network, depths in micrometres or an unknown kind go through without a message (4.4).
13. Memory of the labels with the fine grid at 6 mm: 2.3 to 2.45 GB for PLEX (4.1); 110 MB of label arrays per 3 mm scan (4.3).
14. Smaller: labels 1/8 px off; stream names hashed by a sum of character codes (anagrams collide); corrections for Pillow's fat drawing and a JPEG encoder make the bytes depend on the environment; the bench tests assert nothing; 281 lines to reflow; dead code (`slab_rule`, `thickness_um`); numbers written as the optimiser left them.

## 5. The two side by side

| | thin volume | export |
|---|---|---|
| **1. Unseen networks** (15 of three designs, every preset that fits) | 39 runs, none with an error | 42 runs, none with an error |
| cost on the designs' networks against the design's own figures (stand-ins) | acquisition 3 to 5 times, labels 2 to 5 times | scene and acquisition 2 to 5 times, labels about twice |
| takes a design's layer description | yes, through its `boundary(name, x, y)` interface, unchanged | no: two flat depths; depths of the nodes moved from outside |
| slabs of AngioVue, Triton, PLEX | each by its own rule | the same for all (the rule is a sentence that no code reads) |
| pictures finite, 8 bit, device size | yes | yes |
| what goes wrong without a message | disc: 8 to 18 % of segments below the floor of the volume; up to 62 % of a deep picture black | wide vessels in one slab only (up to 40 % of their length away from the fovea); trunks in pieces and a black disc on one design; what is below the deep slab dropped |
| CPU s per 3 mm scan: acquisition / labels | 19.3 / 6.0 (medians of 27) | scene 3.6 once; 2.2 / 7.8 |
| CPU s per 6 mm scan: acquisition / labels | 41 to 60 / 21 to 43 | scene 5 to 13; 2.1 to 6.6 / 11 to 28 |
| peak memory, 3 mm / 6 mm | 0.8 to 1.2 GB / 1.6 to 2.0 GB; response table 1.6 / 4.6 GB when not cached | 0.84 to 1.14 GB / 1.1 to 2.45 GB; cache of a scene grows (2.2 GB after 30 randomised acquisitions) |
| **2. Same bytes in two fresh processes** | yes (101 arrays) | yes (82 arrays) |
| same seed after other work | yes; another picture with `outer=True` | yes |
| different seeds independent | yes (background r 0.001 to -0.004; speckle 0.027) | yes (0.017 to -0.007; 0.021) |
| slabs of one acquisition share their background | yes (r 0.99) | no (r 0.002) |
| **3. Labels: offset from the picture** | strokes -0.05 to -0.10 px; one-pixel lines -0.46 to -0.60 px | +0.09 to +0.15 px; `visible_kind` 0.00 |
| follow displaced B-scans | no: 3.9 px in displaced rows; not stated | yes: 0.14 px; stated |
| "visible" against a threshold detector (Dice, superficial / deep) | 0.86 / 0.49 | 0.94 / 0.94 |
| picture and labels agree on the slab of a vessel | no (51 % of bright wide-vessel pixels unlabelled away from the fovea) | yes (both by the axis, both wrong for wide vessels) |
| policy labels, pixel fraction against public: Giarratano 0.453; OCTA-500 0.065; ROSE-1 thick 0.150, thin 0.079, both 0.204; deep 0.009 | 0.523; 0.086; 0.125, 0.108, 0.227; no deep policy | 0.662; 0.087; 0.239, 0.117, 0.336; 0.013 (not a ring) |
| stroke width, px: Giarratano 1.64; OCTA-500 2.35; ROSE-1 thick 2.55 | 2.07; 3.33; 3.05 | 2.70; 3.31; 2.98 |
| length, mm/mm2: Giarratano 28.0; OCTA-500 2.82; ROSE-1 thick 5.80, thin 9.36, deep 1.10 | 25.2; 2.61; 4.14, 12.4; - | 24.5; 2.62; 7.80, 12.4; 1.28 |
| harness layout, `--check-only` | passes (wide centre lines and a deep label added from outside) | passes (wide centre lines added from outside) |
| exact artery and vein labels; fine grid | no; no | yes; yes (four times finer) |
| **4. Code**: lines of the model | 1,806 (with the measuring code its labels import) | 1,394 and a JSON file of presets |
| functions with full type hints; lines over 94 characters | 56 of 58; 202 | 65 of 68; 281 |
| checks of input | none | four; unknown strengths pass |
| hidden state | response tables beside the code, stale without a word | presets twice (JSON over code); cache without bound; streams by a sum of character codes |
| restricted data stored | numbers only | numbers only (in the designer's working folder, not read by the model: per-picture histograms of ROSE-1 and UT-FSOCTA, and two pictures that show UT-FSOCTA images) |
| **5. Parameters** | 112: 20 published, 10 derived, 41 fitted, 41 assumed | 136: 18, 11, 47, 60 |
| fitted on sets with ROSE-1 / with OCTAGON or UT-FSOCTA | 28 / 25 | 42 / 39 |
| **6. Randomiser** | 19 things, changes the preset (labels then need a new table), no measure of how much | 10 things, strengths only, `amount`, `population`, `only`; its promise about seeds does not hold |
| spread against real pictures | AngioVue: brightness 1.6 to 4.2 times too wide, grain 1.7 times; sharpness and banding about right; line events along rows and columns near the real rates; zone core black in every picture | AngioVue: about right in 7 of 9 statistics; Triton and PLEX: brightness 2 and 6 times too wide, grain too narrow; line events along rows 2 to 4 times the real rate, none along columns |
| **7. Fit with the package** | a function of network, layers, preset and seed, like `observation.render`; dataclass presets in the code | the same, and the split into scene and acquisition; presets in a JSON file |
| tests | bench computations, nothing asserted | bench computations, nothing asserted |
| 10,000 scans of 3 mm with labels | 70 CPU hours (97 to 140 with a table per scan); 15 GB | 31 to 43 CPU hours; 19 GB, or 84 GB with the fine grid |
| what dominates | geometry of the eye computed again per acquisition (three quarters) | the labels (two thirds) |
| **8. Later**: a device whose export grid is not its acquisition grid | picture and labels fit | labels stay on the acquisition grid |
| a new device without real exports | preset by `replace`; noise, grain and display unfitted | no: 24 background numbers per device are fitted |
| mean projection; pattern that is not square | yes; no | no; no |
| capillaries without flow, slow flow | act on the picture (signal in the patch 0.21 to 0.14) | no effect: flow response off in all presets |
| a volume as output | inside `render` today | cannot be made |

## 6. What to build on

Neither prototype can go into the package as it is, and neither should be thrown away. They fail in different places: the thin volume is right about depth and wrong about labels and organisation; the export prototype is right about labels and organisation and wrong about depth. The parts fit together, because the difference in cost between them is one of organisation and not of the model (section 3.7).

**From the thin volume: the model in depth.**

1. The layer interface: an object with `boundary(name, x_mm, y_mm)`. It took the layer descriptions of all three capillary designs through one adapter of 60 lines, unchanged (section 2). The specification of the capillary model should name this as the thing an eye hands to the instrument, and it must contain everything that moves a bed in depth (the growth design's `lowered` did not).
2. Slab rules as data in the preset (a named boundary and an offset for the top and the bottom of each slab), so that AngioVue, Triton and PLEX cut their own slabs, and `slab_bounds`, `slab_mask`, `project` (maximum or mean).
3. A vessel is in every slab that its lumen reaches: lumen per depth cell, not one slab per segment.
4. The flow response switched on, with speeds read (`flow_response`); with it, capillaries without flow and slow flow act on the picture without any change to the instrument.
5. All slabs of an acquisition cut from the same cells, so that their backgrounds and their speckle agree.
6. The preset as one frozen dataclass in the code and new devices by `replace`; pictures and labels on the export grid of the device, whatever its acquisition grid.
7. Later, when wanted: the volume as an output.

**From the export prototype: the organisation, the labels, the randomiser.**

1. `Scene` once per eye and preset, `render(scene, seed, strengths)` per acquisition, a `Shot` that records what acted where. Three quarters of the thin volume's 20 CPU s per acquisition is geometry that belongs in such a scene; what would be left is about 5 CPU s.
2. The fine grid (four times the A-scans) with exact lumen coverage, and the raster with its measured correction for Pillow (to be held by a test).
3. The label module: labels made in the geometry that was acquired, so that they follow displaced B-scans (0.14 px against 3.9 px); exact lumen per kind; "visible" as the noise-free signal against the noise level of the slab at the scan's signal strength (Dice 0.94 against 0.49 in the deep slab), which also needs no response table; the artifact maps with `doubling_um`.
4. `randomise.draw(preset, seed, amount, population, only)`, which returns strengths and leaves the preset alone, so that a scene serves all acquisitions of an eye and labels need nothing new.
5. Named random streams (with `numpy.random.SeedSequence` in place of the sum of character codes).
6. The display chain per device (grey levels, JPEG for Triton) and, if the measuring judge finds its backgrounds nearer to real pictures, their families and fitted numbers, drawn once per acquisition in depth cells that the slabs share.
7. Its `README.txt`, and its and the thin volume's bench computations as the start of a test file.

**From neither; to be written new.**

- Checks of input in the manner of the package (`parameters()` that refuses unknown names; messages that name the entry): units and ranges of the network columns, a field inside the network, a volume as tall as the layer object says, a count of what fell outside any slab, and a warning when a slab of a device holds almost no vessels.
- The depth axis of the volume. Today it is 50 bins of 5 um from the inner limiting membrane down to 205 um. It has to reach as deep as the layer object says (two of the three designs need 400 um and more round the disc), and what a slab shows where it has no thickness has to be decided: at the centre of the pit the thin volume leaves the core of the zone black in every picture, where real pictures have noise and the export prototype's fitted profile is near their level (section 3.6).
- Parameters as a table like `observation.PARAMS`, each number rounded, with its evidence and its data set beside it; one place, no JSON that overrides code.
- The label policies, against the public labels: stroke widths (0.4 to 1.1 px too wide in both), the thin label by what is visible with the wide vessels' centre lines in it, a ROSE-1 deep label that is a ring round the zone, a label of lumen without flow.
- Tests that assert (the lists in sections 3.7 and 4.7), the three determinism tests and the registration test of `engineering/tools` among them.
- No cache beside the code and none that grows without bound.

**If the measurements and the panel say that the export prototype's pictures are clearly the more real**, the same list holds with the trunk turned round: keep its code and replace its depth handling (items 1 to 5 of the first list). That is the shorter path. It was already half done from outside in this trial (the slab rule of each device and the designs' layers by moving nodes in depth), and it leaves three things for good: no volume, no projection other than the maximum, and a background of every slab of every device that can only be fitted on real exports of that device.

## 7. Limits of this report

- One machine, one operating system, one set of library versions; "same bytes" was shown between processes, not between machines. Triton pictures pass through a JPEG encoder, whose bytes may differ elsewhere.
- Four cores shared with other jobs (load 3.7 to 7.5 while my runs ran); CPU seconds are given for that reason, and they still vary by a tenth or two between runs of the same thing.
- Each cell of the run tables is one seed on one to three networks. The label comparisons use six scenes at the fovea with the AngioVue 3 mm preset only, and depend on capillary networks and capillary brightness that are not final.
- The designs' layers reached the export prototype through my own mapping of node depths, and the thin volume through my own adapter; a fault in either would show as a fault of the prototype. Two such faults were found and repaired (section 2); the wide-vessel shares of section 4.1 were computed from the networks and layers without any rendering, so they do not depend on the mapping.
- The disc field is outside what either design claims. How a device's software draws slabs across a disc is in neither model, so the disc runs show what happens without a message, not how far from a real disc scan the pictures are.
- The spread of randomised acquisitions was compared with real pictures in nine simple statistics of my own on 60 acquisitions of two networks; the real sets differ from the rendered ones in more than acquisition (other eyes, and for PLEX all quality grades of AROMA).
- The sorting of parameters into published, derived, fitted and assumed is my reading of the code and of each design's own table.
- I did not judge how real the pictures look or how well the fits to real exports hold: that is the measuring judge's report (`judging_instrument/measure.md`) and the panel's.
- The search for ROSE images in the designers' working pictures compares at three scales only; a copy drawn at another scale would escape it. The sheet scripts were read as the second check.
- ROSE was read for measuring only; no ROSE picture is shown in any sheet of mine, and none of my files holds an array cut from a ROSE image. I made no sheet with UT-FSOCTA pictures and measured none of them; I saw two of its crops in a working picture of the export designer while checking it (section 4.4).

## 8. Files

All under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/engineering/`.

- `LOG.md`: the running log of experiments and hypotheses, in the order they happened, with the wrong turns.
- `physics/proto/`, `export/proto/`: the copies that were run (unchanged, but for response tables that the thin volume wrote into its own folder).
- `tools/`: `eng_lib.py` (networks, layer adapter, depth mapping, the response table without the Otsu step), `run_one.py` and `queue2.sh` (the run matrix), `determinism.py`, `registration.py`, `visible_check.py`, `label_measures.py`, `public_labels.py`, `policy_stats.py`, `av_check.py`, `wide_in_slab.py`, `disc_layers.py`, `later.py`, `misc_physics.py`, `edge_cases.py`, `profile_cost.py`, `randomise_run.py`, `spread_stats.py` with `test_spread_stats.py`, `real_spread.py`, `parameters.py`, `test_safe_response.py`, `audit_pictures.py`, and the scripts that make the tables.
- `out/`: `matrix/runs.jsonl` (one record per run: times, memory, load, checks, label summaries) with the pictures; `tables/`; `determinism/`; `registration_*.json`; `visible_*.json`; `policy/` (the six sets in the harness layout); `public_labels.json`; `wide_in_slab.json`; `disc_layers.json`; `later_*.json`; `misc_physics.json`; `edge_*.json`; `profile_*.json`; `randomise/`; `real_spread.json`; `spread_summary.json`; `parameters_*.json`; `audit_pictures.json`; `test_safe_response_triton_3mm.json`; `sheets/` (simulated pictures only).
