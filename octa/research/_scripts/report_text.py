"""The prose of code_integration.md. Curly braces hold values that write_report.py fills in."""

REPORT = """# Capillaries, depth and OCTA: what the package draws today and what it offers to build on

Measurements on simulated eyes as `vivarium_eye_vessels` makes them now, and a reading of its
code, for the design of the capillary plexuses, of vessel depth and of an OCTA image model. This
note does not design that model. Nothing in the repository was changed.

Paths without a directory are under `src/vivarium_eye_vessels/`; tests are under `tests/`. The
eyes were grown and the code was read at commit 1939139. Commit c632059, made while this note
was written, adds the terms of the ROSE datasets to `CLAUDE.md`, `README.rst`, `CHANGELOG.rst`,
`docs/validation.md` and `.gitignore` and changes no file under `src/` or `tests/`, so the line
numbers given here hold for both.

Contents: [Summary](#summary) · [How it was measured](#how-it-was-measured) ·
[1. The four fields](#1-the-four-fields-what-is-drawn-and-the-gap-it-leaves) ·
[2. Below the drawn vessels](#2-below-the-level-of-the-drawn-vessels) ·
[3. The avascular zone](#3-the-planned-avascular-zone-against-where-vessels-end) ·
[4. The template of directions](#4-the-template-of-directions) ·
[5. z, layer and link](#5-z-layer-and-link-and-what-other-vessels-would-break) ·
[6. Cost and seeding](#6-cost-seeding-and-random-fields) ·
[7. The validation code](#7-the-validation-code-and-octa) ·
[8. Extension points](#8-extension-points) · [9. Constraints](#9-constraints) ·
[10. Files](#10-files-and-how-to-repeat)

## Summary

1. **The drawn trees already come within two mesh edges of every tissue site of the four
   fields.** They end at 8 to 10 um (terminals of 10.6 um in an eye of average caliber) and hold
   6.9 to 7.0 mm of vessel per mm^2 in the two macular fields, 6.5 around the disc and 5.3 at
   6 mm temporal-superior, 1.8 to 3.1 mm per mm^2 of it thinner than 15 um (section 1.4).
2. **The gap.** Outside the avascular zone and the disc, half of the tissue lies more than 41 to
   55 um from the nearest drawn vessel centreline, a tenth more than 106 to 135 um, a hundredth
   more than 170 to 207 um, and the largest bare patch of a field has its middle 250 to 300 um
   from every vessel. To the nearest artery alone, and to the nearest vein alone, the medians are
   70 to 100 um and the 99th percentiles 230 to 330 um (section 1.3).
3. **The two trees already meet, unjoined.** A field of 3 x 3 mm on the fovea holds 74 arterial and
   76 venous terminals (16.7 per mm^2). About half of the terminals of either system (43 to
   56 % by field) end on a tissue site that a vessel of the other system passes or ends at, 14
   to 19 % exactly on a terminal of the other system, and nearly all the others have a vessel
   of the other system one mesh edge (130 to 200 um) away. The node table never joins them
   (section 1.2). Meeting is not joining, though: of the sites that hold a drawn vessel of each
   system, half hold two vessels that pass and only a tenth the ends of two twigs (section 2.4).
4. **Below the drawn level the growth state has one more channel per site and system**: about
   5,640 channels of each system per eye, 1,037 mm each, carrying the demand of one or two
   sites, 6.0 um wide by the caliber law in an eye of average caliber (6.3 um in these six).
   `geometry.q_min` decides what is drawn. With it at 0 the package's own geometry draws them
   all without a crossing inside a system: 109,600 nodes, 5,460 mm, and in the 3 mm field
   15.7 mm per mm^2 with a median gap of 20 um. It is still two trees, of straight pieces 130
   to 230 um long that end blind: the mesh of tissue sites, 0.13 to 0.20 mm apart in the four
   fields, which `docs/model.md` (section 9) calls "not a capillary bed at its real scale"
   (section 2).
5. **Every tissue site knows its arteriole and its venule.** Following the two parent pointers of
   a site gives the drawn node that feeds it and the drawn node that drains it, none to two
   channels away each. The path arteriole, site, venule is 155 um long in the median near the
   fovea and 221 um at 6 mm, 650 to 840 um at the longest: a list of about 590 such pairs in a
   3 x 3 mm field and 1,880 in 6 x 6 mm (section 2.4).
6. **The avascular zone is too large for angiography, and nothing lies inside it.** The planned
   zone of a default eye has an area of 0.57 mm^2 (0.34 to 0.91 over 4,000 seeds), twice the
   0.25 to 0.28 mm^2 that `docs/model.md` quotes for OCT angiography. The innermost tissue sites
   sit on its outline; the drawn vessels end 49 to 125 um further out in the mean of a
   direction (143 um in the median of 10 degree sectors), the nearest of them 354 to 477 um
   from the fovea in twelve eyes, and the area inside the innermost drawn vessels is 0.8 to
   1.2 mm^2 (section 3).
7. **The template of directions is not a map of nerve fibres.** It is an anisotropy of channel
   resistance: radial from the disc in a collar that ends 1.4 mm outside the rim and in the
   nasal sector without limit, radial from the fovea within 1.5 to 2.4 mm, nothing elsewhere
   (none in the temporal-superior field, none temporal of the collar). It is a private function,
   computable for any point from the landmarks and six parameters (section 4).
8. **`z`, `layer` and `link` exist and are constants** (0, 0, -1). `network.to_volume` is already
   three-dimensional and takes any block and resolution, but only vessel types 1 and 2. The
   fundus harness reads layer 0 only and draws links. Thin rows added to layer 0 change a fundus
   drawing as much as another labeller seed does, although none of them is drawn; in another
   layer they change nothing. A third vessel type is dropped silently by three readers and
   raises in one (section 5).
9. **Cost.** An eye grows in 5.6 s and its geometry takes 0.7 s; 142 and 234 MB at the peak.
   Growth has one random generator, and one extra draw from it makes another eye. The geometry
   has a second, independent source keyed on the eye, with numbered streams, which is the
   pattern for a capillary bed; a field made that way does not depend on the field of view
   (section 6). `plexus.anatomy` draws seven variates that no rule reads: room for new traits
   that leave every seed the eye it is.
10. **The validation code** is generic in its machinery (skeleton graph, void statistics, control
    generators, reference tables, panel scoring, report scaffolding, data cache) and specific to
    fundus drawings in everything that carries a number: the observation model, the 49 targets,
    the 31 statistics in disc-fovea distances, and the direction in which controls must fail (a
    capillary bed is the mesh that two of the fundus controls are rejected for). The git history
    holds an earlier OCTA harness and the review of why its capillary statistics could not be
    trusted (section 7).
11. **The six seeds of this note are not a typical draw**: their calibers are 5.6 % above those of
    the average eye and their avascular zones smaller than average (next section).

## How it was measured

- **Eyes.** Default parameters, seeds 2001 to 2006: `plexus.run(seed)` and
  `network.vessel_network(state, seed)`. Tables give the mean over the six eyes and, in
  brackets, the smallest and the largest eye. Seeds 2007 to 2012 were measured the same way as a
  check (section 1.6). An eye of these seeds has {nodes} nodes, {length} mm of vessel,
  {terminals_a} arterial and {terminals_v} venous terminals, a thinnest vessel of {thinnest} um
  and a widest of {widest} um; none keeps a shared plexus edge (`shared_edges_left` 0 in all
  twelve).
- **Fields.** 3 x 3 mm and 6 x 6 mm centred on the fovea (the origin); 4.5 x 4.5 mm centred on
  the centre of the disc of the eye; 3 x 3 mm centred at (-4.24, +4.24) mm, which is 6 mm from
  the fovea at 45 degrees between temporal (-x) and superior (+y). The last one lies inside the
  finely meshed ellipse of the engine.
- **Terminal**: a node of the node table without children. Every terminal is the node of a
  tissue site, and all but {pins_min} to {pins_max} of the 3,550 terminals of an eye lie exactly
  on it (section 2.6).
- **Distances** are to vessel centrelines, read from points at most 2 um apart along every
  segment (an error below 1 um). The grid has a point every 10 um, at the centres of its cells.
  "Tissue" leaves out the points inside the planned avascular zone of the eye
  (`plexus._faz_outline`) and those on the disc.
- **Machine.** Four cores, 15 GB, Python {python}, numpy {numpy}; one process at a time.

**The six seeds are an unusual draw of two traits.** The caliber trait of the six eyes is
{caliber_six}, where eyes of the model have {caliber_pop} over seeds 1 to 4000: three of the six
are at or beside the upper limit of the trait (1.116), and {caliber_run6} % of runs of six
consecutive seeds have a mean as high. All six planned avascular zones ({faz_six} mm in radius)
are smaller than the mean of the model, {faz_pop} mm. What follows from that:

- Every diameter of sections 1 and 2 is 5.6 % high in the mean of the six eyes. Positions,
  lengths, flows, counts and distances between centrelines do not depend on the caliber trait.
  Where a class of diameter matters, the tables also give the value "at the calibers of the
  average eye": every diameter divided by the caliber trait of its eye and, for a vein, by its
  vein-to-artery trait.
- Statements about the avascular zone are given for twelve eyes as well, and for the traits of
  4,000 seeds where no growth is needed (`plexus.anatomy` draws them in a millisecond).

## 1. The four fields: what is drawn and the gap it leaves

### 1.1 Terminals and nodes

{table_terminals}

- The median terminal carries 0.104 mm^2, the demand of three tissue sites of the imaged region
  (0.0346 mm^2 each), and is 10.56 um wide in an eye of average caliber, arterial or venous
  alike: below the twig anchor the caliber law is the same for both. The terminals of the six
  eyes are 10.1 to 11.8 um (arteries) and 9.9 to 12.6 um (veins) in the median because of their
  traits. The smallest terminals, on and beside the nerve head, carry 0.078 mm^2 (three sites of
  the disc), 9.1 um at average caliber.
- The number of nodes says how finely vessels are cut (segments of 44 um in the median), not how
  many vessels there are: a 3 x 3 mm field holds about 94 branch points and 150 terminals among
  1,630 nodes.
- Terminals are densest near the fovea (16.7 per mm^2), where the tissue sites are, and sparsest
  in the temporal-superior field (6.4 per mm^2).

### 1.2 From each terminal to the other system

Distances are measured to all terminals and vessels of the eye, not only those of the field. The
three rows of shares come from the growth state: whether the tissue site of the terminal is a
site of a drawn vessel of the other system.

{table_terminal_distances}

- 52 to 56 % of the arterial terminals end on a tissue site that a drawn venous vessel passes
  or ends at, and 15 to 19 % on the very site of a venous terminal; for the venous terminals
  the shares are 43 to 54 % and 14 to 19 %. Nearly all the others (40 to 55 % of the terminals)
  have a vessel of the other system one mesh edge away, and 1 to 4 % two edges. The distances
  of the table are larger than zero for most of the first group because the geometry moves a
  passing vessel off its site (section 2.6) while a terminal is pinned to its site.
- Seen from a terminal, the nearest terminal of the other system is 134 to 243 um away in the
  median, and the nearest terminal of its own system 212 to 355 um.
- The node table joins nothing: `link` is -1 in every row. What a drawing shows as a vessel that
  runs on from an arteriole into a venule (`docs/model.md`, section 10, item 2) are these
  coincident ends.

### 1.3 The gap a capillary bed has to fill

Distance from the points of a 10 um grid to the nearest drawn vessel centreline, in um, over the
tissue of the field (avascular zone and disc left out).

{table_gap}

- The median is 41 to 55 um and the 99th percentile 170 to 207 um: the scale of the gaps is that
  of the tissue mesh (sites 0.13 to 0.20 mm apart in these fields, section 2.3), about a third
  of a mesh edge in the median and one edge at the extreme.
- 42 to 54 % of the tissue is more than 50 um from every drawn vessel and 12 to 22 % more than
  100 um.
- To one system alone the distances are about 1.7 to 1.9 times those to any vessel. The sum of
  the distance to the nearest artery and to the nearest vein, the shortest way from an artery
  through a point of tissue to a vein, is 150 to 222 um in the median and 380 to 490 um at the
  99th percentile.
- In the whole 3 x 3 mm field the avascular zone sets the largest distances (431 um, 393 to 498).

### 1.4 Vessel length per area, by class of diameter

In mm of centreline per mm^2 of field. The upper rows are the vessels as drawn, with the caliber
traits of the six eyes; the lower rows class the same vessels by the diameter they would have in
an eye of average caliber.

{table_density}

- Density hardly differs between the macular fields and the disc field (6.5 to 7.0 mm per mm^2)
  and is a fifth to a quarter lower in the temporal-superior field (5.3), where the tissue
  sites are less than half as dense as at the fovea (section 2.3).
- Arteries and veins have equal shares everywhere.
- The whole eye has {length} mm of drawn vessel; lowering `q_min` to 0 adds 2,070 mm
  (section 2.5).

### 1.5 Arteries on veins: what a depth model has to take apart

Everything is drawn in one plane, so an artery and a vein that the plexus has on the same site
or edge lie on each other. An eye has {crossings_eye} crossings of an arterial with a venous
centreline (`vnv.anatomy.crossing_points` on the segments of the table).

{table_crossings}

- In two crossings of three (63 to 71 % by field) at least one of the two vessels is thinner
  than 15 um, and in 14 to 20 % both are.
- 10 to 19 % of the arterial length has its lumen overlapping a venous lumen in projection: the
  two centrelines are closer than the sum of the two radii. That is the plexus edges and sites
  that hold a vessel of each system (`docs/model.md`, section 10, item 9).

### 1.6 A second set of six eyes

The same measurements on seeds 2007 to 2012. The two sets agree within their ranges; the second
set has avascular zones of average size. Its times were taken while other scripts ran on the
machine and are not used elsewhere in this note.

{table_second_set}

### 1.7 Figures

- `figures/code_field_seed2001_3mm.png`, `figures/code_field_seed2001_6mm.png`,
  `figures/code_field_seed2002_3mm.png`, `figures/code_field_seed2002_6mm.png`: on the left the
  drawn vessels at their true calibers, arteries red, veins blue, arterial terminals as red
  circles and venous ones as blue squares, the outline of the planned avascular zone in black;
  on the right the distance to the nearest vessel centreline on the 10 um grid, with a colour
  bar in um that ends at 150 um.

## 2. Below the level of the drawn vessels

### 2.1 The smallest drawn vessel, and the parameter that decides

- **`geometry.q_min`** = 0.07 mm^2 (`retina/geometry.py:108`). `_select` (`:416-438`) keeps a
  channel when its site is attached and carries at least `q_min` (`:426`), keeps the root, and
  drops what does not hang on a vessel (`:429-433`). It is a parameter of the geometry, not of
  growth: the same growth state can be drawn at any `q_min`, and the default specification can
  set it (`retinal_vasculature.geometry.q_min`).
- **Caliber** follows from flow by `diameter_um` (`:274-285`): a straight line in log-log from
  the anchor `capillary` = (0.035 mm^2, 6.0 um) (`:112`) to `twig` = (0.485, 23.5) (`:114`),
  exponent 1/1.93, times the caliber traits of the eye (`_of_eye`, `:288-296`). At `q_min` that
  is 8.60 um in an eye of average caliber. The law therefore already reaches down to "a
  capillary, the channel of one patch of tissue" at 6 um.
- **Measured**: the thinnest vessel of the six eyes is {thinnest} um, and of an eye of average
  caliber 8.6 um in the periphery, where a site weighs less than 0.0346 mm^2. In the imaged
  region within 7 mm of the fovea a vessel carries three sites or more (0.104 mm^2, 10.6 um),
  because two sites (0.069 mm^2) fall just short of `q_min`.

### 2.2 What the growth state knows

A finished state (`plexus.run(seed)`; a dict that pickles to 5.3 MB) holds n = {sites} tissue
sites and {edges} mesh edges. {sites_fine} of the sites lie in the finely meshed ellipse about
the fovea (semi-axes 11.2 and 8.8 mm, 310 mm^2), {sites_disc} of those on the nerve head, and
{sites_far} in the coarse periphery. Its entries:

| Entry | What it is | Where |
|---|---|---|
| `state["pts"]` (n, 2) | positions of the tissue sites, mm; part of the interface | `retina/__init__.py:25-27`, `retina/plexus.py:1806` |
| `state["mesh"]["nbr"]` (n, 10) | the neighbours of every site, padded with -1; 6.0 per site in the mean | `retina/plexus.py:1063-1064`, `:1184-1187` |
| `state["mesh"]["glen"]`, `["nlen"]` (n, 10) | length of the edge to each neighbour, and its hydraulic length (length x log-normal noise x template x the resistance of a planned vessel) | `:1065-1071`, `:1173-1174`, `:1188-1189` |
| `state["mesh"]["src"]`, `["dst"]` | every edge in both directions as pairs of sites | `:1080-1081`, `:1177-1180` |
| `state["mesh"]["weight"]` (n,) | demand of every site in mm^2 (0.0346 in the imaged region within 7 mm of the fovea, less beyond and nasal of the disc, 0.026 on the nerve head, 0.17 in the far periphery); {demand} mm^2 per eye | `:1195-1205` |
| `state["mesh"]["is_disc"]`, `["raphe_sys"]` | whether a site is on the nerve head; per system, which edges cross its watershed | `:1143`, `:1168-1172` |
| `state["trees"][ARTERY or VEIN]` | per system and site: `par` (the site through which it is perfused), `flow` (demand downstream of the channel (par[i], i)), `attached`, `root`: the interface; and `pk`, `pressure`, `fixed`, `raphe`, which are the engine's own | `retina/__init__.py:28-35`, `retina/plexus.py:1252-1276` |
| `state["vascular_time"]` | front advance (mm; 0.2 mm is a day) at which the plexus entered each site | `:1762-1765`, `:1925` |
| `state["anat"]` | landmarks and traits (interface), and the engine's own: `faz` (radius, oval, axis, lobes of the outline), `raphe_lines`, `core`, `slow_center`, `slow_axes`, `cup_center`, `roots`, `rays` | `:595-612` |
| `state["competence"]`, `["core"]`, `["field"]`, `["relief"]`, `["proximal"]`, `["couple"]` | per site: how readily the plexus entered, the foveal core and the late field, and three ramps about the disc | `:1808-1817` |
| `state["rng"]` | the generator of the eye (section 6.2) | `:1803` |

Every site is attached to both systems when development is complete (all sites of the four
fields, in all six eyes), so every site has an arterial and a venous channel.

**The two elements per site.** In the Vivarium component a site is two simulants, element
`site` (arterial) and element `n_sites + site` (venous) (`components/vasculature.py:211-219`,
`element_label` `:420-422`), with the columns `x, y, z, vessel_type, parent_id, perfused, flow,
pressure, radius, arrival_day` (`:27-38`). `parent_id` and `flow` are the `par` and `flow` of
the trees (`:542-562`), `z` is zero (`:538`), and `radius` is NaN for an element that the node
table does not draw (`:591-601`): {sub_share} % of the elements of an eye. So the state table
already holds the channels below `q_min` as rows, each with its parent and its flow, without a
caliber.

**Who reads the channels below `q_min` today.** Only the viewer: `_capillary_channels`
(`components/vessel_visualizer.py:203-218`) collects the perfused channels that the node table
does not draw and paints them one pixel wide as the "plexus" layer (`:60`, `:898-907`).

### 2.3 Density of the sites and of the mesh

{table_sites}

- Site density falls from 69 per mm^2 at the fovea to 29 per mm^2 at 6 mm: the mesh is denser in
  the macula by design (`h_macula` 0.118 mm against `h` 0.20 mm), which is how the engine gives
  the macula more demand, not finer capillaries.
- The whole mesh has 18 to 26 mm of edge per mm^2. Half of its edges or a little more (51 to
  58 %) hold a channel of either system when development is complete: 10 to 13 mm per mm^2,
  which is every perfused channel that the state has, and 5.4 to 6.9 mm per mm^2 of that are
  drawn vessels.
- 10 to 13 % of the edges hold a channel of each system.

### 2.4 Every site: its arteriole, its venule and the way between them

For a site, "its arteriole" is the first site towards the arterial root that the node table
draws, and the node of the table at that site (column `site`); "its venule" likewise. The
position of a node is the one after the geometry.

{table_site_paths}

- In these fields a site is on its feeding vessel or one or two channels from it, never more
  (in the periphery, where sites weigh less, up to {max_hops}).
- 18 to 23 % of the sites are on a drawn vessel of each system ({shared_n3} sites in the 3 mm
  field): the path between the two is of no length there. In every field {shared_pass} of
  these sites hold two passing vessels (a crossing, or an artery and a vein in one plexus
  edge), {shared_one_end} the end of one twig on a passing vessel of the other system, and
  {shared_both_end} the ends of two twigs (`_scripts/measure_shared_sites.py`). A shared site
  is therefore not by itself a place where blood should pass from one system to the other.
- 23 to 31 % of the sites are on no drawn vessel: the tissue that only channels below `q_min`
  reach.
- The straight distance from the feeding to the draining node (135 to 221 um in the median) is
  the distance that a capillary path through a site has to bridge.

### 2.5 The channels below `q_min`, and what happens when they are drawn

Per eye, {vessel_sites_a} sites are drawn in the arterial system and {vessel_sites_v} in the
venous one, and {sub_a} arterial and {sub_v} venous channels lie below `q_min`: {sub_share} % of
the sites, with a total length of {sub_len_a} mm and {sub_len_v} mm.

- Flow: {sub_flow} mm^2.
- Diameter that the caliber law would give them, with the traits of these eyes: {sub_d}; in an
  eye of average caliber the median channel, of one site, has 6.0 um.
- Length: {sub_edge}.
- {hops1} % of them hang on a drawn vessel directly, {hops2} % behind one other channel and
  {hops3} % further back.

With `geometry.vessel_nodes(state, {{"q_min": 0.0}})` the package draws them. Six eyes:
{all_nodes} nodes, {all_length} mm, {all_terminals} terminals, a thinnest vessel of {all_min} um,
no crossing within a system (the tests' own count), {all_seconds} s per eye. By field:

{table_all_channels}

So the state closes the gap to a median of 20 to 28 um, with the farthest tissue of a field 110
to 160 um from a vessel. What it adds are straight mesh edges, smoothed a little by the path
model, that end blind at one site each: 50 terminals per mm^2 near the fovea, each the end of
an arterial or of a venous tree. It adds no loop and no connection from artery to vein.

### 2.6 How far the geometry moves drawn vessels from their sites

A capillary that is placed from the mesh has to meet the vessels where the geometry has put
them. Of the {nodes_at_sites} nodes of an eye that lie at a tissue site ({nodes_inserted} more
are inserted between sites; a segment is {seg_len}), the distance from the site, in um, as
median / 90th percentile / largest of six eyes:

| Diameter of the vessel | Displacement from its site, um |
|---|---|
| under 15 um | {disp_lt15} |
| 15 to 30 um | {disp_15} |
| 30 to 60 um | {disp_30} |
| over 60 um | {disp_60} |

The path model pins terminals and roots to their sites (`retina/geometry.py:757`). The removal
of crossings that follows it (`_remove_crossings`, `:987`), in which a thin vessel goes with the
displacement of a larger one, then moves a few terminals: {pins_total} in the twelve eyes,
{pins_min} to {pins_max} per eye, by up to {pins_largest} um. With that step switched off no
terminal of the twelve eyes is off its site (`_scripts/measure_terminal_pins.py`).

When the channels below `q_min` were appended to a node table at their mesh positions
(section 5.3), {crossings_naive} pairs of segments of one system crossed in one eye.

### 2.7 Could the state seed capillaries?

What it offers, for every tissue site:

- its position (`state["pts"][i]`) and the demand it stands for (`mesh["weight"][i]`);
- the arteriole that feeds it and the venule that drains it, as drawn nodes with their calibers,
  through `trees[...].par` and the `site` column of the node table (section 2.4);
- the mesh edges around it (`mesh["nbr"][i]`, six in the mean) with their lengths, half of them
  already used by a channel;
- the flow of its two channels, an arterial and a venous pressure in model units
  (`Tree.pressure`), and the day on which the plexus entered it.

What it does not offer:

- a scale of its own choosing: sites are 130 um apart at the fovea and 200 um at 6 mm, a mesh
  edge is 130 to 200 um long, the whole mesh has 18 to 26 mm of edge per mm^2 and the perfused
  channels on it 10 to 13;
- loops or a connection from the arterial to the venous side: both systems are trees, and of
  the sites that they share half hold two passing vessels and a tenth the ends of two twigs
  (section 2.4);
- anything inside the planned avascular zone (section 3);
- depth: every site is a point of one plane;
- positions that the drawn vessels still have (section 2.6).

For scale only, and not checked here: the anatomy note of this research (`plexuses.md`, as it
stood when this was written) quotes 30 to 34 mm of capillary per mm^2 for all depths together
near the avascular zone, measured with adaptive optics, and 15 to 16 mm per mm^2 as the skeleton
length of one slab on a commercial OCTA device. Against the first figure the 3 mm field has a
fifth to a quarter as drawn vessels (7.0 mm per mm^2), about half when every perfused channel
is drawn (15.7), and about four fifths in all the edges of its mesh, used or not (25.9).

## 3. The planned avascular zone against where vessels end

The engine puts no tissue site inside an outline about the fovea: a circle whose radius is the
parameter `faz_radius` (0.42 mm) times exp(0.12 N), with N a standard normal variate of the eye
cut off at two standard deviations, elongated and lobed (`retina/plexus.py:615-635`,
`_faz_outline` `:985-992`). It also removes the mesh edges that come closer to the fovea than
0.9 of the outline (`:1155`).
The outline is in the state (`state["anat"]["faz"]`); a node table carries only the trait
`faz_radius` and `faz_oval` (`attrs["anat"]["eye"]`), not the axis and the lobes.

{table_faz_overall}

By direction, six eyes. The distance profile is read along the ray; "innermost" is the site or
the point of a vessel, within 22.5 degrees of the direction, that lies least far beyond the
outline in its own direction.

{table_faz_directions}

- **The sites start on the outline.** Some 21 sites of an eye lie within 100 um outside it, the
  nearest 1 to 17 um, and 24 to 40 um in the mean of a direction.
- **The drawn vessels start further out.** The innermost vessel of a 45 degree sector lies 49 to
  125 um beyond the outline in the mean and up to 254 um; in sectors of 10 degrees the median
  is 143 um. In single directions a vessel runs along the outline, and in {inside_eyes} of the
  twelve eyes {inside_lo} to {inside_hi} mm of vessel lies inside it: the path model moves
  vessels, and nothing holds them out of the zone.
- **The vessel-free centre of a drawn eye** is 0.8 to 1.2 mm^2 by the innermost vessels of 36
  sectors (a circle of 0.49 to 0.63 mm in radius), with the nearest vessel 354 to 477 um from
  the fovea. `docs/model.md` (section 3) quotes 0.25 to 0.28 mm^2 for the avascular zone of OCT
  angiography, a circle of 0.29 mm, and says that the zone of the model is larger than the
  capillary-free zone because it was set for what a fundus label shows.
- **Over 4,000 seeds** the planned zone has a radius of {faz_pop} mm and an area of {faz_area_pop}
  mm^2. The six eyes of this note have {faz_six} mm: {faz_below} % of eyes have a zone smaller
  than the largest of the six.
- Beyond the zone the profile settles at 27 to 61 um in the median of a direction, the level of
  section 1.3.

Figure: `figures/code_faz_radial_profiles.png`, the profile of every eye in the eight
directions, laid out as the directions lie in the fundus, with the fovea of seed 2001 in the
middle. A dot marks where a ray leaves the planned zone of its eye.

## 4. The template of directions

**What it is.** `plexus._direction_field(a, b, length, anat, p)` (`retina/plexus.py:995-1039`)
returns, for plexus edges from `a` to `b`, a factor on their hydraulic resistance. It is used
once, when the mesh is built (`:1174`), and the product is stored with the noise of the edge in
`mesh["nlen"]`: the state does not hold the template by itself. With phi the direction of an
edge, phi_d the direction of the radius from the disc centre and phi_f that from the fovea,

    log factor = - G_d cos(2 (phi - phi_d)) - G_f cos(2 (phi - phi_f))

    G_d = max(fibre_gain x nasal sector x rise over 0.5 mm outside the rim,
              collar_gain x collar)                 (:1026-1034)
    G_f = foveal_gain x fade between foveal_reach   (:1035-1038)

so at every place the template is one axis phi* (modulo 180 degrees) and one strength A, with
log factor = -A cos(2 (phi - phi*)): a channel along the axis has exp(-A) of the resistance of
one at 45 degrees and a channel across it exp(+A). The parameters are `fibre_gain` 0.22,
`fibre_sector` (55, 95) degrees, `collar_gain` 0.35, `collar_reach` (0.3, 0.5, 1.4) mm,
`foveal_gain` 0.45 and `foveal_reach` (1.5, 2.4) mm (`:311-329`), and the constant
`FIBRE_ONSET` 0.5 mm (`:149`).

**What it stands for.** The code says: "The vessels of the retina follow the nerve fibres and the
astrocytes laid along them. The fibres leave the nerve head radially: in a collar round the
whole disc and, nasal of it, far into the retina. Round the fovea everything converges on it"
(`:1001-1007`). `docs/model.md` (section 4.2) adds that the model has no astrocytes and no nerve
fibre layer, only this field, and that its gains were set on drawings. So two of its three
parts stand for fibre courses, as radii from the disc; the third is the convergence of the end
branches on the fovea and no fibre course. Temporal of the disc beyond the collar, where the
fibres of a real eye arch round the macula and meet at the raphe, the template is zero. Its
effect on the vessels is modest: vessels of 23.5 um or more lie 18 degrees off the radius in
the nasal sector with it and 25 degrees without (`docs/model.md`, section 6).

**How to get it.** There is no public function. For any points it can be had from the private
one with two probe edges per point, at 0 and at 45 degrees:
`A = hypot(l0, l45)`, `phi* = atan2(-l45, -l0) / 2`, with `l` the logarithm of the returned
factor. `_scripts/template_field.py` does that and checks it against edges in four other
directions (largest error 2e-11). It needs `anat["disc"]`, `anat["disc_radius"]` and the six
parameters, all of which a saved node table carries (`attrs["anat"]`,
`attrs["metadata"]["plexus_parameters"]`), so no growth state is needed.

**Its value over the retina** (eye of seed 2001; the fields differ between eyes only by where
the disc lies):

{table_template}

Figure: `figures/code_template_quiver.png`: the axis as a dash at every grid point, coloured by
A, over the whole imaged region and over the disc and the fovea; dots where the template is
zero.

**For radial peripapillary capillaries** the engine thus offers the radius from the disc within
1.4 mm of the rim, which a line from `anat["disc"]` gives as well, and the nasal sector. It has
no courses of fibre bundles: none of the arcuate bundles, of the papillomacular bundle or of the
raphe, and no thickness of the fibre layer. The competence rule holds a related assumption, that
the plexus leaves the disc at its poles first because the fibre bundles are densest there
(`pole_lean`, `polar_bias`; `:1573-1586`), again as a field of numbers and not as fibres.

## 5. `z`, `layer` and `link`, and what other vessels would break

### 5.1 How the columns are made and who reads them

`geometry.vessel_nodes` writes the three as constants: `z` 0.0, `layer` 0, `link` -1
(`retina/geometry.py:1140`, `:1144-1145`); `network.NODE_DTYPES` declares them
(`retina/network.py:34-45`). In all twelve eyes they hold nothing else. `layer` and `link` are
left from the particle model that the package held before (commit 091564c), where `layer_id`
was the plexus of a vessel (0 superficial, 1 intermediate, 2 deep, with a plane `layer_z` each:
`components/plexus.py:37-39` of that commit) and `anastomosis_id` the vessel it had fused onto.
The validation code still reads them in that sense.

| Column | Read by | Not read by |
|---|---|---|
| `z` | `network.segments` (`retina/network.py:147-153`: three-dimensional length; zeros when the column is missing), `network.to_volume` (`:238-239`), the viewer's status line (`components/vessel_visualizer.py:193-200`, three-dimensional length) | the observation model (x and y only, `vnv/observation.py:1194-1196`), `anatomy.read_network` (`vnv/anatomy.py:342`), the viewer's painting (`components/vessel_visualizer.py:132-134`), the growth film, `panel._eye_of` |
| `layer` | `observation._stamps` keeps layer 0 (`vnv/observation.py:1187-1188`); `anatomy.read_network` keeps layer 0 (`vnv/anatomy.py:339`). A parent in another layer makes its child a root of what is read | `network.segments`, `summary`, `to_volume`, the viewer, the component, `panel._eye_of`, the tests' count of crossings |
| `link` | `observation._stamps` draws a straight piece from a node to its `link` at the caliber of the node it leaves (`vnv/observation.py:1199-1206`, `:1240-1242`); `anatomy.anatomy_card` counts the labelled nodes that have one as `visible_anastomoses` (`vnv/anatomy.py:371-374`, `:1272-1273`), a quantity whose target is 0 | `network.segments`, `summary`, `to_volume`, the viewer, the component |
| `vtype` | `to_volume`: one channel for type 1 and one for type 2, anything else is left out without a word (`retina/network.py:249-250`); `summary` names arteries and veins (`:191-194`); the observation model draws stamps of type 1 and 2 only (`vnv/observation.py:1919-1922`); `anatomy_card` takes every row that is not an artery for a vein (`vnv/anatomy.py:1247`, `:1254-1256`, `:1260`); the viewer paints veins, then arteries (`components/vessel_visualizer.py:987`, `:1021-1023`); `RetinalVasculature._element_radius` turns the type into a block of the state table (`components/vasculature.py:599-600`) | |
| `site` | `_element_radius` (`components/vasculature.py:595-600`), the viewer's `_capillary_channels` (`components/vessel_visualizer.py:210-217`), `panel._eye_of` (`vnv/panel.py:361-366`) | |
| `parent` | everything. A row without a parent is a root, and the observation model lets vessels be lost in the cup round every root (`vnv/observation.py:1254`, `:1266-1267`, `_lost_in_the_cup` `:1406`) and takes the mean of the roots for the disc when the table names none (`vnv/anatomy.py:347-348`) | |

Tests that hold the present meaning: the first vessel "dives" and is not counted
(`tests/test_vnv_anatomy.py:196-211`); only the superficial layer is drawn, and a table without
`layer`, `link` and `z` is all superficial (`tests/test_vnv_observation.py:1148-1167`); an
anastomosis is drawn as a vessel between the two trees (`:1178-1187`); a link is an anastomosis
when it would be seen, and a capillary-sized one is not (`tests/test_vnv_anatomy.py:597-607`);
the state table has `z` 0 (`tests/test_vasculature_component.py:233`); segments of a table
without depth (`tests/test_retina_network.py:81-86`).

### 5.2 What `network.to_volume` does

`to_volume(nodes, shape, extent, samples_per_voxel=3)` (`retina/network.py:204-267`) returns a
float32 array (2, nx, ny, nz), arteries then veins: the fraction of every voxel that lies inside
the lumen. Every segment is a cylinder of its radius between its two ends in three dimensions,
filled with points on a lattice across the lumen and along the axis (`_lumen_samples`,
`:291-337`; a cylinder along z is provided for, `:310-312`), a million points at a time, and the
fraction is capped at 1 per channel. Block and resolution are free; the default is 18 x 18 x
1.8 mm at 36 um (`:58-63`). It reads `z` and `vtype` and nothing of `layer` or `link`.

Measured on the eye of seed 2001:

{table_volume}

The last row is an en face projection made with the same function: one voxel along z, so that
the array times the depth of the block is the length of lumen under every pixel. The function
is therefore already a rasteriser of lumen for a field of any size at any resolution; in voxels
of 3 x 3 x 10 um a block of 3 x 3 x 0.3 mm costs 2 s and 0.5 GB of resident memory, and one of
6 x 6 x 0.3 mm 12 s and 1.3 GB. The only consumer besides the observer's `write_volume`
(`components/vasculature.py:750-759`) is the notebook `sim_outputs_to_numpy_array.ipynb` at the
root of the repository, which turns the vessels of one eye into a 500 x 500 x 50 array of both
types together and saves it as `data.npz`, "the input of the next step"; it notes that "only a
few slices in the middle of axis 2 hold vessels".

### 5.3 What happens to the readers when a table holds other rows

A stand-in for a capillary bed was made from the state: one row per perfused channel below
`q_min` ({render_rows_added} rows in this eye), at the mesh position of its site, with the
caliber that the caliber law gives its flow, its parent being the row of the site it hangs on.
It was appended to the node table of seed 2001 in three ways, and the package's own checks and
readers were run (`_scripts/experiment_tables.py`). The stand-in is a probe of the readers, not
a proposal for a bed.

{table_experiments}

What the table shows:

- **Rows of the two types in layer 0 keep every invariant but one**: each system is still one
  tree with one root, no row is wider than its parent, and the radius is still a function of
  flow and type. But {crossings_naive} pairs of segments of one system cross, because the drawn
  vessels have left the mesh (section 2.6). The check of the tests is two-dimensional and
  ignores `layer`: the same rows in layer 1 count as crossings too.
- **The fundus drawing changes although none of the added rows is drawn.** In the frame of 07_h
  {render_07_rows} of {render_07_pixels} vessel pixels differ, in that of 12_h {render_12_rows}
  of {render_12_pixels}; another labeller seed on the unchanged table changes {render_07_seed}
  and {render_12_seed} (`_scripts/experiment_render_order.py`). Nearly all of it is the order
  of the labeller's random numbers: `draw_native` makes stamps along every row of layer 0,
  seen or not, and draws the wobble of the edges and the wander of the strokes stamp by stamp
  (`vnv/observation.py:1854`, `:1894-1908`), so rows that add stamps give every stamp after
  them other numbers. With the drift of the threshold, the wobble, the wander and the rule of
  the rim switched off, {render_07_quiet} and {render_12_quiet} pixels differ; what is left of
  the difference was not traced. In layer 1 the picture is the same to the pixel. The anatomy
  scorecard does not move in either case: it reads only what a labeller would follow from a
  root, 22.6 um and wider.
- **A third vessel type** is left out by `to_volume` and by the fundus drawing without a
  message, is counted as vein by the scorecard (harmless only while it is thin), is not painted
  by the viewer, and raises an `IndexError` in `RetinalVasculature._element_radius` as soon as
  such a row names a site. The tests of the engine would fail on a table of
  `geometry.vessel_nodes` that held it (`tests/test_retina_engine.py:380`, `:389`).
- **`network.summary`** counts whatever it is given: 71,093 nodes and 5,531 mm instead of 59,916
  and 3,372. The description file of `save_network` and the log line of the component report
  that count, and the viewer's status line too.
- **`panel._eye_of`** still knows the eye by its seed and by the flows at its two roots, though
  its two hashes change.

Two more checks on the same eye. With the veins lifted to z = 0.02 mm the fundus drawing is
unchanged, the vessel length is unchanged (a constant offset), and `to_volume` puts the veins two
10 um slices above the arteries. With `link` set from an artery of more than 60 um to a vein and
from an arterial terminal to a venous one, the scorecard counts one visible anastomosis (the
wide one; the thin one is below what a labeller follows), and `segments`, `summary` and
`to_volume` see neither.

Extra columns and rows survive the files: a table with a third type, a second layer and two new
columns (`plexus`, `depth_um`) came back from `save_network` and `load_network` unchanged, as
parquet and as CSV, and a `metadata` entry given to `save_network` is in the description file.

### 5.4 The invariants, and the tests that hold them

| Invariant | Held by | With capillaries or other layers in the table |
|---|---|---|
| Each system is one tree with one root | `tests/test_retina_engine.py:383-394`, `:490-495`; `network.summary` `roots` | a capillary bed that joins arteries to veins is a graph with loops; one `parent` per row cannot say it, and `link` holds one partner per row |
| Types are 1 and 2 | `:380`, `:440`, `:459` | fails for a third type |
| A parent is of the type of its child | `:388-389` | fails where a capillary hangs on an arteriole unless it has the arteriole's type |
| No vessel is wider than its parent | `:406` | holds if calibers follow flow; a capillary that joins a venule is wider downstream on the venous side, which is the direction of the venous tree already |
| Within an eye the radius is a function of flow and type alone | `:411-415`, `tests/test_retina_engine.py:533-576` | fails for rows that take a caliber from anything else (a capillary caliber drawn at random, a class of its own without a flow) |
| One node per site and type | `:418-419` | fails as soon as two rows of one type name the same site |
| No vessel crosses a vessel of its own type | `:396`, `:446`, `:679-688`; the scorecard's `same_type_crossings` (`vnv/anatomy.py:1259-1271`) | a two-dimensional check that ignores `layer`: a mesh of one type crosses itself in projection as soon as it has more than one layer, and a planar bed crosses moved vessels unless it is made from their drawn positions |
| The same seed and parameters give the same eye through `simulate run` and `network.generate` | `tests/test_retina_engine.py:500-514`, `tests/test_vasculature_component.py:483-499`, `:1100-1110` | holds as long as the new rows are a function of the state and of fixed streams |
| Drawing the vessels leaves the growth state as it is | `tests/test_retina_engine.py:466-487` | a capillary step must not write to the state or draw from `state["rng"]` |
| The defaults of the component are the parameters of the engine, and a specification can spell out every one | `tests/test_vasculature_component.py:571-604`, `:1086-1110` | new parameters need a home that these tests know (a third dictionary beside `plexus.PARAMS` and `geometry.GEOMETRY_PARAMS`), and the numbers 124 and 42 in `CLAUDE.md`, `README.rst:147` and `docs/model.md:765` |

All of these are tests of what `geometry.vessel_nodes` and `network.generate` return. A capillary
bed that is a table of its own, or rows that a separate function adds, leaves them standing; a
change to what `vessel_nodes` returns does not.

## 6. Cost, seeding and random fields

### 6.1 Time and memory

Each stage in a process of its own; resident memory is the high-water mark of the process.

{table_cost}

Of the resident memory, 127 MB is the interpreter with its imports. The Python allocations at
their peak, traced with `tracemalloc` on seed 2001 in runs of their own, are {trace_growth} MB
for growth and {trace_geometry} MB for the geometry: the growth state is small, and the geometry
needs about a hundred MB for a second or less. `network.generate(2001)` in a warm process took
{generate_s} s. A fundus drawing of an eye (`observation.render`) takes {render_s} s and the
anatomy scorecard {card_s} s.

### 6.2 How an eye is seeded

- **Growth has one generator**: `np.random.default_rng(seed)` (`retina/plexus.py:1778`), kept as
  `state["rng"]` (`:1803`). It is consumed in a fixed order: the anatomy and the traits
  (`anatomy`, `:536-594`), the plan of the nerve head, the sites (`_relaxed_points`,
  `:972-973`), the noise of the edges (`:1173`), two smooth fields over the sites (`:1782-1783`),
  and then, in every step, one draw per site for each sweep of each system (`_remodel`, `:1482`;
  eight times n numbers per step) and the closing step (`:1998`). How far the generator has run
  at the end depends on the number of steps.
- **One extra draw makes another eye.** A state from which one number was drawn before the first
  step had {extra_draw} channels that differ after 40 steps. The code keeps this rule itself:
  seven variates "that no rule reads are drawn all the same: an eye is its seed, and leaving
  them out would make every seed another eye" (`:591-594`): one normal and six uniform numbers
  in `anatomy`, between the plan of the nerve head and the watersheds.
- **The geometry has its own source.** `_eye_key(state)` (`retina/geometry.py:318-329`) is a
  CRC-32 of the landmarks and of the first 32 tissue sites, the same at every step of an eye
  (checked: step 0 and the finished eye) and different in the twelve eyes.
  `_waves(key, stream, lengths)` (`:332-341`) seeds `np.random.default_rng([key, stream])` and
  draws 24 plane waves; `_noise(xy, waves)` (`:344-347`) is their sum at any points, a smooth
  field of unit variance. The one stream in use is `COUPLE_STREAM` = 1 (`:95-100`), named as
  "the number that tells its random stream from any other that may be drawn from that key".
  `tests/test_retina_engine.py:578-598` holds that the field is fixed in the tissue of an eye.
- **The observation model does the same** with named streams: `[seed, crc32(frame)]` and a
  number for each rule (`vnv/observation.py:1844-1845`, `:1866-1867`).
- **A saved node table** carries the seed (`attrs["metadata"]["seed"]`; None when
  `vessel_network` was not given one) and the landmarks, but not the first tissue sites: the
  key of the geometry cannot be made again from a file, the seed can.

### 6.3 A random field that does not depend on the field of view

Two ways were tried on the eye of seed 2001 (`_scripts/experiment_seeding.py`), both keyed by
`[key, stream]` with a stream number of their own.

- **A smooth field at absolute coordinates.** `_noise` at the points of a 3 x 3 mm grid, and at
  the same points as part of a 6 x 6 mm grid, differ by {noise_diff} at most (mean 0, standard
  deviation 1; the difference is rounding in the coordinates of the two grids). Two streams of
  one eye, and one stream in two eyes, are uncorrelated (-0.02). 450,000 points cost {noise_s}
  s. A threshold on such a field is the same in every field of view except where a value lies
  within 1e-13 of it.
- **Points drawn tile by tile.** A Poisson process drawn in tiles of 0.5 mm with
  `np.random.default_rng([key, stream, tile_x, tile_y])` gives exactly the same points
  ({tile_points} in the 3 mm field at 400 per mm^2) whether the 3 mm field, the 6 mm field or a
  shifted field asks for them. Tile numbers must be made non-negative first: a seed sequence
  refuses a negative entry.

Things to know when choosing: a list that holds a seed of 30 digits is accepted as a seed
sequence; the CRC-32 key has 32 bits, so two eyes of a set of some 90,000 can be expected to
share a key, and with it the field of every stream, where `[seed, stream]` cannot collide; and
`state["rng"]` after development is a fixed function of the seed and the parameters but must not
be touched earlier.

## 7. The validation code and OCTA

`vnv/` compares a network with drawings that experts made on 15 fundus photographs. What of it
could serve en face OCTA images, module by module:

| Module | Could serve OCTA | Specific to fundus drawings |
|---|---|---|
| `vnv/observation.py` (2,074 lines) | Its plan: `render(nodes, frame, seed)` returns a dictionary of images of one instrument and one reader (`:1973-2010`); every rule has its measurement in a comment (`PARAMS`, `:253`); random numbers come from named streams of `[seed, frame]` (`:1844-1845`); it never adds or bends a vessel. `_stamp` (`:1521-1557`) rasterises discs along centrelines at any scale, `reduce` (`:1054`) is a majority vote | All of its content: the HRF frame of 3504 x 2336 pixels at 5.2 um (`:236-244`), the 15 frames and hands (`data/hrf_frames.json`), a threshold of visibility at 19 to 27 um, strokes and brushes, the cup and the rim of a fundus camera, the three colours of an artery/vein label. It draws binary masks, not a signal; it keeps layer 0 and draws nothing under 19 um |
| `vnv/anatomy.py` (2,615 lines) | The form of a target: value, tolerance, source and the choice made where sources disagreed (`Target`, `:2151`; `targets`, `:2230`; `scorecard`, `:2574`); the rule that a target measured on real data is measured on the network by the same definition, held by tests on synthetic trees; geometry on a node table: `read_network` (`:331`), `crossing_points` (`:460`), `circle_crossings` and `line_crossings` (`:1054`, `:1071`), `fovea_clearance` (`:1091`), `reduce_graph` and `junction_table` (`:618`, `:714`), `junction_exponent` (`:563`) | 42 of the 49 targets are measured on the HRF labels in pixels of those photographs, and the network is read "as a label would show it": only what is 22.6 um and wider and connected to a root (`:357-369`), in classes of label width, in a field of 1.79 disc-fovea distances. Nothing in it sees a capillary, a layer or a mesh |
| `vnv/structure.py` (1,343 lines) | The tools: `centreline` (`:368`), `skeleton_graph` with branches, free ends, junctions and cycles (`:509`), `chain_length` and `arc_over_chord` free of the staircase of a pixel chain (`:415`, `:428`), `enclosed_regions` (`:689`), the void statistics as a distance transform of the centreline (`:869-886`), `Reference` with one row per real eye, `derive_reference` and `z_table` against mean, standard deviation and range (`:919-1096`), and the generators of controls `draw_strokes`, `chords_control`, `lattice_control`, `sticks_control`, `dashed_network` (`:1150-1322`). Vessel area share and centreline length per area are what OCTA calls perfusion density and vessel length density | `STATISTICS` (`:138-247`) and `image_statistics` (`:768-912`) need the disc and the disc-fovea distance in the picture and measure in those units; a macular scan of 3 or 6 mm holds no disc. The voids leave out 0.30 disc-fovea distances about the fovea (`:101`, about 1.4 mm), which is nearly all of a 3 mm scan. Calibers are read in working pixels of 20.8 um. The reference is the 15 HRF eyes. `z_table` is tied to `STATISTICS` |
| `structure.CONTROLS` (`:1112-1147`) | The idea, and the tests that hold statistics to rejecting controls by three real standard deviations and to accepting a real eye that was held out (`tests/test_vnv_structure.py`) | The directions: chords and lattice must fail for a low share of terminal branches and for many enclosed loops (`:1116-1127`). A capillary plexus is itself a mesh with few free ends and many loops, so by those two statistics these controls would pass for one. OCTA needs controls of its own, and the review of the earlier harness names the first: random straight chords |
| `vnv/panel.py` (928 lines) | The protocol and its bookkeeping: coded tiles, the key kept outside the tiles directory (`_check_directories`, `:304`), no eye shown twice (`_check_networks`, `_eye_of`, `:320-373`), and all of the scoring, which reads only the key and the ratings (`load_ratings` `:556`, `unblind` `:573`, `score` `:649`) | The tiles: `write_panel` draws through `observation.render` in HRF frames and sets real HRF masks beside them (`:235-254`), in the sets "bw" and "av" (`:87`); the three briefs speak of discs, arcades and labelling hands (`LENSES`, `:104-135`) |
| `vnv/report.py` (632 lines) | The scaffold: grow seeds (`grow`, `:148`), measure each, summarise with mean and standard error, write a directory with a summary that opens with the caveat (`CAVEAT`, `:91-98`), and no composite score | It calls the two scorecards above and draws in HRF frames (`measure`, `:296`) |
| `vnv/contact_sheet.py`, `vnv/animate.py` | `write_sheet` (`contact_sheet.py:78`) lays any pictures out under headings; the growth film draws a node table with lines of its calibers | `simulated_eye` (`contact_sheet.py:140`) goes through the fundus drawing |
| `vnv/simulation.py` | `grow_eye(spec, seed)` (`:55-64`) and `build_vasculature_simulation` with `get_vasculature(sim).state` (`:33-52`, `:141-146`) grow an eye of a specification headless and give the state | `grow_eye` returns the node table only |
| `vnv/reference_data.py` | The cache and its rules: `get_cache_dir` and `VEV_DATA_DIR` (`:55`), download on first use with a clear error when the data cannot be had (`ReferenceDataUnavailable`, `:51`; `_fetch_archive`, `:108`), nothing downloaded by a test | The three HRF sources |
| `vnv/data/` | The practice: measurements of the real eyes are packaged as JSON so that scoring needs no download, and deriving them again gives the packaged values (`tests/test_packaging.py` checks that the files are installed) | The three HRF files |

**An earlier OCTA harness is in the git history.** The particle model (commit 091564c) had a
capillary bed, three plexus layers and OCTA targets: `vnv/metrics.py` of that commit holds
`octa_window` (`:333`, a 3 x 3 mm window at 304 pixels), `vascular_signal` (`:252`),
`avascular_zone` and `faz_metrics` (`:294`, `:317`), `angiogram_vessels` (`:350`, a local
threshold on an angiogram), `capillary_morphology` (`:365`: junctions per mm^2, segment length,
segment tortuosity) and `capillary_statistics` (`:406`: spacing between vessels, skeleton length
per area), and `vnv/reference_data.py` of that commit holds `fetch_rose_images` and
`fetch_rose_labels` (`:65`, `:93`) for the ROSE-1 dataset, which is released on request and was
never downloaded by the code: the files were looked for under `<cache>/rose/ROSE/ROSE-1/`.
`CHANGELOG.rst` (entry v0.32.0) records what was read on the ROSE-1 labels with that code: for
the superficial complex 43 +/- 21 junctions per mm^2, segments of 120 +/- 21 um, a tortuosity of
1.137, a spacing of 78 um and 9.3 mm of skeleton per mm^2. These numbers were not checked here
(the cache of this machine, `~/.cache/vivarium_eye_vessels`, holds the three HRF directories
and no ROSE data), and `docs/comprehensive_review.md` gives reasons for caution:

- the ROSE images were not available to the review, so "the 11 OCTA-derived targets could not
  be re-derived and statements about real capillary beds are unchecked" (`:25-27`);
- "The OCTA capillary block is satisfied by random straight chords" (measurement-8, `:447`,
  `:695`);
- the fundus and the OCTA half of that objective disagreed about the unit (`:440`);
- the bed that met the targets was 40 to 43 % dead-end sprouts, and without them its spacing was
  25 to 60 % wider (`:612-614`, `:661`); it was straight chords (`:660`, `:716`);
- the plexus layers were "labels more than places": the deep bed hung from 40 and 26
  connectors, and the intermediate plexus held 2 capillaries (`:364-375`).

They are the failures that a new design has to exclude by construction and by controls.

**The rules that carry over** (`CLAUDE.md`, "Validation Rules"; `docs/validation.md`, section 5):
no composite score; a target measured on real images is measured on the simulation by the same
definition; statistics must reject negative controls and accept a held-out real image; the
image model never adds, bends, breaks or hides a vessel to look like the real thing; realism is
judged by a blind panel.

**A rule that is new** (`CLAUDE.md`, "Data Use Rules", and `docs/validation.md`, section 1; commit
c632059): no ROSE image or label enters the repository, the package, a dataset that the package
makes or anything public, as a file or as part of a figure; numbers measured on ROSE may be
published with a citation; the package never downloads ROSE, and tests that need it are skipped
where it is absent. For the harness that is what `vnv/data/` does for HRF already: packaged
numbers, with the images in the cache of whoever was given them. It also follows that a contact
sheet or the tiles of a panel that set real ROSE images beside simulated ones, as
`vnv_contact_sheet` and `vnv_blind_panel` do with HRF masks under `docs/vnv/`, cannot be
committed or published.

## 8. Extension points

1. **`geometry.q_min`** (`retina/geometry.py:108`, `_select` `:416-438`): the one switch between
   vessel and capillary level. At 0 it draws every perfused channel, still as two valid trees
   (section 2.5).
2. **The caliber law** `geometry.diameter_um(flow, vtype, g)` with `_of_eye(g, anat)`
   (`:274-296`): already anchored on a capillary of 6 um at the flow of one site, and it
   carries the caliber traits of the eye.
3. **The growth state** (section 2.2): for every site its position, demand, arteriole, venule,
   neighbours, entry time and two pressures. `retina/__init__.py:23-59` says which entries code
   outside the engine may rely on; the mesh, the pressures and the outline of the avascular
   zone are not among them yet.
4. **The `site` column** ties the drawn nodes to the state: one node per site and type
   (section 2.4), which is how a capillary made from the mesh finds the drawn position of the
   vessel it hangs on.
5. **`z`, `layer`, `link`** are in every table, with dtypes, and survive the files; the fundus
   harness already reads `layer` 0 as the superficial layer, the one a fundus camera shows, and
   treats `link` as a connection between the trees (section 5.1). Extra columns are kept by
   `save_network` and `load_network` (`retina/network.py:399-456`).
6. **`network.to_volume`** (`:204-267`): lumen fraction in a block of any size and resolution, in
   three dimensions, in batches of bounded memory; with one voxel along z, an en face
   projection (section 5.2).
7. **Tissue-fixed randomness**: `geometry._eye_key`, `_waves`, `_noise` and a stream number
   (`retina/geometry.py:95-100`, `:318-347`), or `[seed, stream, ...]` as the observation model
   does (section 6).
8. **Seven unread variates in `anatomy`** (`retina/plexus.py:591-594`): one normal and six
   uniform numbers per eye that new traits could take without changing any eye. A trait put in
   `anat["eye"]` as a plain float travels with every node table and into every description file
   by itself (`geometry.landmarks`, `retina/geometry.py:299-312`).
9. **The outline of the avascular zone**: `plexus._faz_outline(points, anat["faz"])`
   (`retina/plexus.py:985-992`), and the watershed lines, the foveal core and the late field in
   `state["anat"]`.
10. **`network.vessel_network(state, seed, geometry_params)`** (`retina/network.py:88-94`) and
    `provenance` (`:97-109`): the place where a table gets its metadata; a table can be grown
    again from its description (seed and both parameter sets) in 6 s.
11. **The component**: `RetinalVasculature.vessel_nodes()` and `.state` for other components
    (`components/vasculature.py:424-442`, `:375`); `VesselNetworkObserver` writes files at the
    end of a run (`:740-759`); `CONFIGURATION_DEFAULTS` are generated from the parameter
    dictionaries and checked at setup (`:308-320`, `engine_parameters` `:72-93`).
12. **Commands and data**: `CONSOLE_SCRIPTS` and `PACKAGE_DATA` in `setup.py` (`:40-52`),
    `MANIFEST.in`; `tests/test_packaging.py` checks both.
13. **Validation machinery** (section 7): the skeleton graph and void statistics of
    `vnv/structure.py`, its control generators, `Reference` and `z_table`, the scoring half of
    `vnv/panel.py`, the scaffold of `vnv/report.py`, the cache of `vnv/reference_data.py`, and
    `vnv/simulation.py` for eyes of a specification.
14. **The viewer's reader of the plexus** (`components/vessel_visualizer.py:203-218`): the one
    place that already walks the channels below `q_min`.

## 9. Constraints

1. **A seed is an eye.** Nothing new may draw from `state["rng"]` during development, and the
   geometry must leave the state as it is (section 6.2; tests in section 5.4).
2. **What `geometry.vessel_nodes` returns is pinned**: two types, one tree per type, no crossing
   within a type, radius from flow and type alone, one node per site and type (section 5.4).
   Capillaries and other layers either live outside that table or those tests change knowingly.
3. **Layer 0 is the fundus.** Rows added to layer 0 change fundus drawings as another labeller
   seed does, even when none is drawn, so the drawings behind the scorecards and the panels
   would no longer be reproduced; rows in another layer are invisible to the fundus harness
   (section 5.3).
4. **A third vessel type is not safe today**: left out silently by `to_volume`, the fundus
   drawing and the viewer, read as vein by the scorecard, and an `IndexError` in the component
   when it names a site (section 5.3).
5. **Trees cannot hold a bed.** `parent` gives a row one upstream row and `link` one partner; a
   capillary network with loops and with an arterial and a venous end needs another
   representation, or a rule for which of its connections `parent` holds.
6. **The mesh has its own scale and is not where the vessels are.** Sites are 130 to 200 um
   apart in the four fields, set by the demand of the tissue and not by a capillary spacing;
   drawn vessels of 15 um and more lie 22 to 50 um from their sites in the median and up to
   0.2 to 0.4 mm, and a few terminals per eye are off their sites too (sections 2.3, 2.6 and
   2.7).
7. **The avascular zone** of the engine has twice the area that `docs/model.md` quotes for the
   zone of angiography, differs from eye to eye, holds no site, and the innermost drawn vessels
   lie 143 um outside it in the median of 10 degree sectors (44 to 299 um between the 10th and
   the 90th percentile of the sectors). Its trait also sets the eye of every seed: changing
   `faz_radius` changes the sites and so every eye (section 3).
8. **No depth anywhere.** One plane; {crossings_eye} crossings of arteries with veins per eye
   and 10 to 19 % of the arterial length under or over a vein in projection without an order;
   the nerve head is flat, with the central vessels as two points on it (section 1.5;
   `docs/model.md`, section 9).
9. **The retina beyond the fine ellipse** (semi-axes 11.2 and 8.8 mm about the fovea) has sites
   0.6 mm apart (`h_coarse`, `retina/plexus.py:186-187`: "the far periphery, which no fundus
   photograph shows") and vessels as coarse. A field that stays within 11 mm of the fovea
   horizontally and 8.8 mm vertically is inside the ellipse; a wider one is not. Inside it the
   demand of a site already falls beyond 7 mm from the fovea and nasal of the disc
   (section 2.2).
10. **Simulants are fixed at setup**: two per tissue site, created once
    (`components/vasculature.py:376-377`, `:485-487`). Capillary nodes cannot become simulants
    without changing what a simulant is.
11. **The 32-bit key** of the geometry collides in large sets of eyes (section 6.3), and a saved
    table cannot make it again.
12. **Whole-eye capillaries are large.** With `q_min` 0 an eye already has 109,600 nodes for
    5,460 mm of vessel, 20 nodes per mm. The finely meshed ellipse is 310 mm^2 (semi-axes 11.2
    and 8.8 mm), so a bed of L mm per mm^2 over all of it would be 310 L mm of vessel: 4,650 mm
    and 93,000 rows for L = 15, twice that for L = 30, against the 3,390 mm and 60,700 rows of
    the present table. A field of 3 x 3 or 6 x 6 mm is 3 or 12 % of the ellipse, which is the
    case for randomness that does not depend on the field.
13. **The rules of validation** (section 7), the terms of the ROSE data, and the documents that
    state numbers: 575 tests, 124 and 42 parameters, the columns of the node table (`CLAUDE.md`,
    `README.rst`, `docs/model.md`, section 8).
14. **Seeds 2001 to 2006 are a wide-caliber, small-zone draw.** A check of a design on them
    alone would be a check on eyes 5.6 % wider than the average eye.

## 10. Files and how to repeat

Scripts are in `_scripts/` beside this note and write to `_scripts/cache/`. Run them as
`PYTHONPATH=/home/user/vivarium_eye_vessels/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg
PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python script.py` from `_scripts/`.

| Script | What it does |
|---|---|
| `grow_all.sh OUT SEED ...` with `grow_one.py` | grows eyes one process at a time; time and peak memory of growth and geometry; caches states and node tables. `TRACE=1 grow_one.py SEED growth|geometry cache` traces the allocations instead |
| `measure_fields.py` | section 1: terminals, distances, the 10 um grid, length per area; `figure_fields.py` draws the four field figures |
| `measure_crossings.py` | section 1.5 |
| `measure_state.py` | section 2: sites, mesh, channels below `q_min`, arteriole and venule of every site, displacements |
| `measure_shared_sites.py` | section 2.4: what meets at the sites that hold a vessel of each system |
| `measure_terminal_pins.py` | section 2.6: the terminals that are off their sites, and what moves them |
| `measure_all_channels.py` | section 2.5: the geometry at `q_min` 0 |
| `measure_faz.py`, `figure_faz.py` | section 3 and its figure |
| `template_field.py` | section 4 and its figure |
| `experiment_tables.py` | section 5.3: readers and checks on tables with extra rows |
| `experiment_render_order.py` | section 5.3: the fundus drawing with thin rows in layer 0, against another labeller seed and with the random rules off |
| `volume_cost.py` | section 5.2 |
| `experiment_seeding.py`, `population_traits.py` | section 6 and the traits of 4,000 seeds |
| `aggregate.py NAME SEED ...`, `write_report.py`, `report_text.py` | mean and range over eyes; this note and `code_measurements.json` |

`code_measurements.json` holds the numbers of sections 1 to 3 and 6 with mean, standard
deviation, smallest, largest and n over the six eyes, the same headline numbers for the second
six, the traits of 4,000 seeds and the records of the experiments.
"""
