**Unreleased**

 - **Scans in depth**: the command ``octa_depth_scan`` and the module
   ``octa.depth_scan``

   - **What it gives.** Of every network of a directory a noisy volume with a label
     for every voxel, on the grid of the truth in depth: a grain, the stripes of a
     moving eye, the shadow and the false copies that a vessel throws on the tissue under it
     (``docs/model.md``, 13.13). Its numbers follow one healthy fovea, read as a raw
     volume of a research system (doi:10.6084/m9.figshare.30334420.v1); nothing was
     kept back to test it
   - **Where vessels lie.** In that eye the wide vessels near the fovea lie at .15
     to .30 of the way from the inner limiting membrane to the ellipsoid zone, in
     the model at .08 to .10. The layers have a new parameter, ``with_bed``, that
     puts them there; it is (0, 0) by default, and no eye and no field changes.
     ``depth_scan.IN_DEPTH`` holds it with other numbers for work in depth. They are
     not the default, because readers called superficial pictures made with these
     layers real 14 times of 64, and 25 of 64 as shipped (``docs/validation.md``, 7.13)
   - **How fine vessels run.** ``IN_DEPTH`` has numbers of the two deeper beds as well,
     chosen on one eye of the model against that volume: the fine vessels of the
     middle slab stand out as much as there (.41 to .43, was .32 to .33, there .42),
     those of the deepest wind a little more like it. They still lie too near to each
     other (58 to 62 um, there 64 to 66)
   - **Bright lines.** The tissue has the two thin lines of that eye about the
     ellipsoid zone, one more than a hundred times as bright as what lies above it.
     Networks that were trained without them took its edge for vessels
   - **A second device.** ``octa_depth_scan --device plex`` draws scans with the brightness,
     the noise and the false copies of the flow cubes of a PLEX Elite 9000, fitted to both
     eyes of one person, with the beds at the depths of those eyes

 - **Practice in depth, then real scans in depth**: on both eyes of a person whom nothing had
   seen, a network that practised on simulated scans with false copies marked the vessels of
   the two deeper layers better than one without them (.410 against .270, by a score without
   labels) and than one that practised on the first device of ``octa_depth_scan`` (.354). A rule with two
   numbers and no practice comes near (.384) (``docs/validation.md``, 7.15)
 - **The label of all vessels marks as much as a rater**: ``policy_all`` keeps the vessels that
   stand 1.1 standard deviations above the mean of their picture and marks them where they reach
   0.91 of their ridge. Under ``plex_3mm_export`` it covers 0.43 to 0.46 of a superficial picture
   (0.71 to 0.73 before), and its rater 0.43. Its numbers no longer rest on regions that are kept
   for testing. Labels of a seed made before differ (``docs/model.md``, 13.7)
 - **Practice before real labels**: a small network that had first been trained on pictures
   of the package marked the vessels of real superficial scans better than one that had not
   when it then saw one labelled picture (Dice .816 against .793), and no better with five
   or more. Without a real label a vesselness filter was ahead of it (.851 against .831)
   (``docs/validation.md``, 7.14). It practised on ``policy_all`` with its numbers of before

 - **Every seed is another eye**: the vessels round the fovea sweep in from the
   side of the disc

   - **What was wrong.** Above and below the fovea the larger vessels of an eye
     ran straight at it, and temporal of it those of the upper and of the lower
     half came together in a crowded seam. In the expert labels of the 15 healthy
     eyes of HRF they sweep in from the side of the disc and run across the
     horizontal, and in four published OCT angiograms those above and below the
     fovea lean to one side as well. The cause was the template of the
     growth engine, whose best channels pointed at the fovea from every side
   - **The rule** (``docs/model.md``, 4.2). The template leans: straight above and
     below the fovea by 20 degrees at 0.5 mm from it and by 60 from 2.5 mm on
     (``foveal_lean``), and temporal of it by 90 on the horizontal
     (``foveal_lean_temporal``). It reaches less far towards the disc than away
     from it (``foveal_reach``, ``foveal_reach_nasal``), and the watersheds of the
     two systems lie half as far from the horizontal (``raphe_sep`` 0.35 mm, was
     0.70). ``plexus.PARAMS`` has 127 entries, three more than it had
   - **What became another.** The eye of every seed, and all that is made of one:
     node tables, fields, pictures, labels, truth volumes and data sets. Seeds of
     before and of now do not go together. With ``foveal_gain`` 0.45,
     ``foveal_lean`` (0, 0), ``foveal_lean_temporal`` 0, both reaches (1.5, 2.4)
     and ``raphe_sep`` 0.70 the engine grows the eyes that it grew before, to the
     last bit, which a test holds; the reference of the capillary beds is made on
     those. The scorecards were read again: 31 of 49 anatomical quantities lie
     within one tolerance with the seeds of the report (32 before), 3 beyond two
     (4 before), and a drawing lies outside the range of real ones on 6.2 of 31
     statistics (6.1 before), over thirty seeds on 4.3 (3.6 before). What an entry
     below gives of single eyes was read on those of before, where it does not
     say otherwise; the default eye (seed 123456) was read again: its day, and the
     pieces, the megabytes and the pressures of its fields
   - **What it rests on** (``docs/validation.md``, 4.9 and 7.9). The numbers of the
     rule were chosen by counts of the labels, so these are no test of it. Readers
     that were AI vision models called drawings of the macula real 13 times of 36
     where they called those of before real 7 times, and, in a second reading, 10
     times with the narrower seam for 5 with the wider one; expert masks 31 and 34
     times. A single OCT angiogram of the new eyes among four published ones was
     held the least real by 4 of 16 readers, where chance gives 3.2. No human
     grader has judged either
 - Side trees by one rule for every size, three beds in lines between them, thirty-six forms
   of the OCTA instrument, and two presets of a PLEX Elite 9000: ``plex_3mm_export`` is set to
   look like the scans that the device saves, ``plex_3mm_matched`` like the pictures in
   articles. ``octa_dataset OUT --eyes 0-9`` makes all of it, with the first of the two

   - **How real it looks.** Most readers still see two kinds of picture. Eight of either slab,
     AI vision models, saw the scans that ``octa_dataset`` writes of twelve eyes that nobody
     had looked at among scans that a device had saved. Of the deep slab they called 25 of 48
     pictures of the model real and 29 of 48 saved scans. But all 25 calls came from the five
     readers who were shown a scan with the trace of a blink, which they took for the mark of a
     real one; the three others had every picture right. On twelve other eyes without a blink
     sixteen readers called none of 64 deep pictures of the model real and all of 64 saved
     scans. That was before every eye had a deep bed with numbers of its own and before the
     last setting of the camera (both below): with these, on the same eyes, it was 12 of 64
     and 59 of 64 by sixteen new readers, and in the superficial slab 11 of 32 and 25 of 32 by
     eight. Of the superficial slab of before the first readers called 47
     of 48 pictures of the model real and 13 of 48 saved scans: they took the one for the
     other. Asked whether the finest vessels look like a spider's web (1) or like tiny arteries
     and veins (7), other readers gave the superficial pictures of the model 5.2 and saved
     scans 5.2, the deep ones 4.6 and 4.1, and beds without side trees under the same preset
     2.1 and 2.8. No human grader has seen the pictures (``docs/validation.md``, 7.12)
   - **For whoever used** ``side_trees`` **before**: a field with
     ``side_trees`` 1 is another network now. The generator of side
     trees and the net between them that the package had are gone, with
     their parameters (``side_tree_port_every``, ``side_tree_apart``,
     ``side_tree_served``, ``side_tree_lumen_length``,
     ``side_tree_sprout_every`` and the twelve ``net_*``): params that
     name one are refused. ``side_tree_widest`` is one number where it
     was two. ``side_trees.lumens``, ``cut`` and ``crossing``,
     ``places.SideTrees`` and ``places.superficial_pathways`` are gone.
     Plans and fields of the two states do not go together
   - **The side trees** (``retina/side_trees.py``, written anew). The drawn
     vessels branch on down to capillaries by one rule: vessels go on to the
     avascular zone, the other ends of drawn vessels go on, branches of up to
     1.67 mm fill the wide free places and part at their ends, places that are
     still far from a vessel get a branch, and small branches of 0.08 to 0.37
     mm leave at uneven distances. They run on curves, keep from each other
     and thin from fork to fork, and no vessel thins towards its end in one
     step. A branch leaves on the outer side of a bend of its vessel, where
     there is one near its place (``side_tree_bend_within``)
   - **Corners at the branches** (``side_tree_pull_um``,
     ``side_tree_pull_mm``). Where a branch leaves a drawn vessel or a side
     tree the vessel does not run straight on but bends away from it: the
     place is drawn a little to the side of the branch, and what lies about
     it moves with it, in every bed. That is a device of the drawing, chosen
     because the larger vessels of published pictures have such corners. The
     pathways, the collecting venules and the crossings that the description
     of a network lists are moved with the vessels, and
     ``side_trees.corners`` counts the places. A row of the node table
     stands where ``EyePlan.x`` and ``y`` say but for that
   - **The superficial bed in lines** (``retina/lines.py``, new). Between
     arteries and veins the superficial capillaries of such a field are
     laid as lines: a noise that is filtered to the direction from artery
     to vein and to the distance that the length asked for gives. They
     stand on the vessels at both ends, go on from the ends of branches
     and leave the plane for the intermediate bed. Their directions stray
     from place to place, and less at the avascular zone
     (``line_edge_calm``, ``line_edge_calm_mm``). At a junction a line goes
     on in the strand that leaves it the straightest: the strands of a line
     share their lumens with those near them (``line_lumen_along``), and one
     that stands on another line at both ends is thinner
     (``line_lumen_tie``). That was chosen because a thread of a published
     picture keeps its brightness farther than from one junction to the
     next; how wide a path of capillaries in a retina is all along was not
     measured
   - **The two deeper beds in lines.** With side trees they are no longer grown either. The
     lines of the intermediate bed stand on what the superficial bed and the pathways bring
     down, those of the deep bed on its crowns. A line that ends in the open leaves the
     intermediate bed for the deep one, or rises to the nearest node of a bed above. The
     intermediate bed goes up and down a little within its thickness
     (``BedFields.intermediate_depth_in_lines``). A number of the deep bed is the parameter
     ``deep_line_*``, and where there is none the ``line_*`` of the superficial one; one of the
     intermediate bed is ``middle_line_*``, and else that of the deep bed. So whoever sets a
     ``line_*`` sets it for three beds, but where a deeper one has a number of its own. Farther
     than 1.5 mm from the fovea either deeper bed ends where less than ``least_length`` is
     asked of it, as a grown one does, and before that it thins out with what is asked: lines
     are left out where they would have to lie farther apart than ``line_between`` lets them.
     The lines of the deep bed begin farther out beside the fovea than above and below it
     (``deep_edge_wide``), and those of the intermediate bed outside its inner edge
     (``middle_edge_farther``). The strands of a line of the deep bed share their lumens over
     0.3 mm, and its ties are thinner (``deep_line_lumen_along``, ``deep_line_lumen_tie``), so
     that a line can be followed farther in a picture. A round gap between the lines of the
     deep bed is crossed by a fine capillary (``deep_line_gap``, ``deep_line_gap_lumen``), and
     an end in the open goes on to a line that is as near as 0.06 mm (``deep_line_rung_mm``).
     Most lines of the intermediate bed are thinner than those of the superficial one
     (``middle_line_lumen``, ``deep_line_foot``) and lie farther apart than the layer model
     asks (``middle_line_amount``). That was chosen for the pictures, in which much of this bed
     lay as a haze behind the deep one; it is no finding on a retina. In the fields of 3 mm at
     the fovea of twenty eyes the intermediate bed holds 0.65 times the length that the layer
     model asks for, and the deep one 1.5 times
   - **The net of the superficial bed is filled between the branches.** A capillary crosses
     every round gap there that is wide for the distance of the lines (``line_gap``,
     ``line_gap_most``, ``line_gap_lumen``). Where a gap lies between branches alone it goes
     from one of them to another. So the bed holds about what the layer model asks of it at the
     fovea, and 1.1 to 1.8 times that farther than 5 mm from it. Within 0.35 mm of the
     avascular zone only the widest are crossed (``line_gap_outside``, ``line_gap_edge``). The
     ends of the drawn vessels run on farther into the net (``side_tree_run_low``,
     ``side_tree_run_high``), and a line is wider beside the zone than in the open
     (``line_lumen``, ``line_edge_lumen``, ``line_edge_lumen_mm``). Without all this the net
     had black holes of 0.1 to 0.2 mm, which readers named first. The rule was chosen by eight
     new readers at a time, AI vision models, who said of two versions of an eye which looks
     more like four published pictures (``docs/validation.md``, 7.9), and its numbers beside
     saved scans (7.12)
   - **Crowns** (``retina/crowns.py``, new): small venule trees of the deep bed about the feet
     of the collecting venules, by which it drains. Their pieces are venules of the bed (role
     3) and belong to the pathway of their foot; no piece of a field with side trees has the
     role of a collecting venule (6) any more. The description of a network counts them
     (``side_trees.crowns``), and the lines of each bed (``lines_of_the_intermediate_bed``,
     ``lines_of_the_deep_bed``). Their numbers and those of the two deeper beds were chosen by
     a search over the settings of the deep bed and of the camera together, on numbers of four
     published pictures of the deep slab of one device, and then by readers, AI vision models,
     that put versions of the same eyes in the order of their likeness to these
     (``docs/validation.md``, 7.9). A crown follows from the feet about its own, those outside
     the box of a field among them, and a line of the deep bed reads the crowns about such
     feet as well, so that two fields of an eye hold the same lines where their fields proper
     overlap
   - **The deep bed drains in small trees** (``retina/drains.py``, new). A vessel of the deep
     bed, a line as well as an arm of a crown, is the wider the more of the bed drains through
     it on the way to the foot of a collecting venule (``deep_drain_power``,
     ``deep_drain_unit``, ``deep_drain_held``). Every crown has a trunk that takes in arms
     along its way, and no widening of its own towards the foot any more (``crown_more`` 0).
     The lines of the bed are thinner towards its inner edge (``deep_line_edge_lumen``,
     ``deep_line_edge_lumen_mm``), because those of saved scans are dimmer there. In published
     pictures they are the brightest there: ``deep_rim_wider`` 0.35 with
     ``deep_line_edge_lumen`` 0 gives that. The vessels of the two deeper beds brighten and
     fade along their way, because their lumens go up and down from place to place
     (``deep_sway_sd``, ``deep_sway_lengths``). Whatever comes of all this, no vessel of the
     two beds is thinner than 5.5 um or wider than 12 (``deep_held_um``). The intermediate bed
     lies 5 um deeper than the border of its layers and goes up and down by more
     (``icp_depth``, ``middle_level_um``), so that the deep slab of ``plex_3mm_matched`` holds
     it here and there, as a second net behind the first. All this was built for what readers
     had named in pictures of the version before: stars of equal spokes, and lines of one width
     and one brightness from the dark middle to the corners. The numbers were chosen by
     pictures, and no lumens of a retina were measured for them (``docs/model.md``, 12.15)
   - **Every eye has a deep bed of its own** (``deep_eyes_differ``, off by default, on in
     ``octa_dataset`` and in the shipped specification). Thirty numbers of the deep bed (how
     far apart its feet, its crowns, its ways and its lines lie, how straight they run and how
     wide they are) take one of two values each, drawn from the key of the eye
     (``bed_params.DEEP_OF_AN_EYE``); one that is given by hand keeps its value.
     The description of a network has what was drawn (``side_trees.deep_of_the_eye``). Such
     fields need a ``halo`` of 1.85 mm, which costs time. ``deep_eyes_differ: 0`` gives the
     one deep bed of before. ``downhill_across`` and ``downhill_shortest_mm`` are two
     numbers of the ways that were fixed until now
   - **The lines of the deep bed are ways on which it drains** (``retina/downhill.py``, new).
     From every place of the bed a way runs downhill to the foot of a collecting venule, by the
     crown of that foot. Two ways that meet are one from there on, and a line runs where enough
     of the bed drains through a place (``downhill_from_mm2``, ``downhill_road``,
     ``downhill_reach``, ``downhill_weak``, ``downhill_weak_mm``, ``downhill_edge_mm``). So
     fine vessels join one after another like the twigs of a small tree, where the ridges of a
     noise, which are the lines of the two other beds, pass and cross each other like the
     threads of a web. With ``downhill_from_mm2`` 0 those of the deep bed are ridges as well.
     With the ways the crowns have fewer and shorter arms and are less alike (``crown_arms``,
     ``crown_long``, ``crown_trunk``, ``crown_unequal``), what drains through a vessel widens
     it by more (``deep_drain_power``, ``deep_drain_held``), the lines of the two deeper beds
     keep closer to their directions (``deep_line_steer``, ``deep_line_wander_deg``,
     ``deep_line_wander_lengths``, ``deep_line_wiggle_deg``), and the gaps between those of the
     deep one are crossed from a smaller size on (``deep_line_gap``). In what order the
     capillaries of a retina join each other was not measured for it
   - **About the dark middle of the deep bed** some vessels run along its edge and fewer end at
     it. A way that leads round the fovea costs less than one that leads towards it, the least
     at the edge (``downhill_around``, ``downhill_around_edge``, ``downhill_around_edge_mm``).
     A line begins there only where more of the bed drains through it (``downhill_from_edge``,
     ``downhill_from_edge_mm``), a gap between lines stays open there
     (``deep_line_gap_outside``, ``deep_line_gap_edge``), and the feet of the venules and the
     branches of their crowns keep away from it (``deep_points_from_edge_mm``,
     ``deep_crowns_from_edge_mm``)
   - **Away from a foot the lines of the deep bed do not point at it any more.** The foot of a
     collecting venule holds the lines about it to their ways over a length of its own, 0.03 to
     0.30 mm, and lets them go over the next 0.10 mm (``downhill_hold_mm``,
     ``downhill_hold_over_mm``). Beyond that they run as they would in a bed without ways, in
     the sense that leads downhill (``downhill_free``, ``downhill_free_deg``,
     ``downhill_free_lengths``). Before, lines pointed at a gathering place from 0.3 mm away
     and more, like the spokes of a wheel, which neither the lines of 73 saved scans of a
     public set do nor readers held for real (``docs/validation.md``, 7.9 and 7.12). With
     ``downhill_free`` 0 the bed is the one without this rule
   - **Beside the dark middle of the superficial bed** the lines and the terminal ring are
     wider (``line_edge_lumen``, ``side_tree_ring_lumen``): the vessels were there, but too
     thin to be seen, so that pictures had empty places there which the 73 saved scans do not
     have. A tenth of the ring has no capillary, away from the vessels that arrive
     (``side_tree_ring_broken``), and the rim strays by more (``side_tree_rim_taut``,
     ``side_tree_rim_wavy``) (``docs/validation.md``, 7.12)
   - **Gaps that the removal of dead branches opens in the superficial bed are crossed.** The
     lines keep their distance from every branch of a side tree, also from one that feeds
     nothing and is taken out later, and where that had stood a round place without a vessel
     was left. Fine capillaries cross such a place now by the rule of the other gaps
     (``lines.Gaps``, ``lines.Crossings``, the argument ``keeps`` of ``lines.lay``); the
     description of a network counts them (``gaps_crossed_after_the_removal``). Beside saved
     scans readers put the pictures with that step before those without it in 14 of 16 orders
     (``docs/validation.md``, 7.12). It has no parameter of its own, and a field without side
     trees does not have it
   - **Both layers were chosen anew beside saved scans** (``docs/validation.md``, 7.12). The
     pictures in articles have a harder contrast than the files that a device writes. So
     forty-one numbers of the side trees, of the lines and of the deep bed were set anew in
     eight steps, four of either layer. Each step was taken by eight new readers, AI vision
     models, who put versions of the same eyes in the order of their likeness to six of 73
     saved scans of a public set. On four other eyes the outcome came before the vessels of the
     day before in all 16 orders of either layer. Beside the published pictures it came before
     those in 19 of 32 orders in the superficial layer and in 20 of 32 in the deep one, which
     shows no difference
   - **Cross-links of the deep bed** (``deep_line_rung_mm``). Lines of it that together stand
     on arteries alone, or on veins alone, are tied to a line or a vessel that is as near as
     0.06 mm, as those of the superficial bed are (``docs/model.md``, 12.15)
   - **An eye whose tissue the winding would fold winds by less.** The drawn vessels wind
     because the tissue is displaced with them. Where that would lay one place on another, the
     whole displacement of the eye is made smaller by one factor (``wiring.Meander``)
   - **How the deep bed was chosen**: by eight new readers at a time, AI vision models, who put
     versions of six eyes in the order of their likeness to four published pictures. The first
     form of the ways came before the bed without them in 46 of 48 orders, the numbers that
     were taken for the ways before each of seven other sets in 29 to 43 of 48, and ways that
     end at a branch before ways that stopped a little short of it in 41 of 48. Before the bed
     of that state came the open gaps, the fewer lines and the ways round the fovea in 41 of
     48, and before those the vessels along the edge in 31 of 47; a least lumen of 6 um came
     before one of 4.5 um in 38 of 48, and lines that stray by 14 degrees before lines that
     stray by 26 in 38 of 48. What was tried and not taken stands beside them
     (``docs/validation.md``, 7.9)
   - **The drawn vessels of such a field** (``wiring``, a third rule,
     ``drawn_with_side_trees``) lie beside the segments of the node table: they wind. They have
     lumens of their own and thin towards their ends and the avascular zone. The thinner ones
     are ironed to arcs (``wiring.ironed``, ``side_tree_course_mm``, ``side_tree_course_um``):
     each is an elastic rod that the tissue holds, which takes the corners out that the edges
     of the tissue mesh of the engine give it. A wider one keeps its course, and those that
     leave it hang on it and do not pull it. A vessel of the node table is drawn from 18 um of
     lumen on (``side_tree_keep_um``). ``EyePlan.x``, ``y`` and ``radius`` say where a row
     stands; ``tree_node`` and ``tree_segment`` of a network name the row that a node or a
     piece is of, not a place. The layer model has two parameters more, ``sheet_level`` and
     ``pit_oval``, and eight of its parameters have values that belong to side trees
     (``layers.SIDE_TREE_LAYERS``), which a field takes where none is given: with them the
     outline of the avascular zone is half as ragged, and the pit and the inner edges of the
     two deeper beds are longer along the horizontal through the fovea than along the vertical.
     The terminal ring lies on the line at which the vessels arrive and has gaps
     (``ring_lumen`` is new). That line runs a little taut from one vessel to the next
     (``side_tree_rim_taut``) and strays between them, so that the dark middle is no ellipse
   - **Parameters.** The beds have 455 (578 numbers), 103 of them ``side_tree_*``, 71
     ``line_*``, two of the lumens of the superficial bed in lines, which go up and down from
     place to place (``superficial_patch_*``), 68 of the two deeper beds in lines
     (``middle_*``, ``deep_line_*``, ``deep_edge_*``, ``deep_patch_*``, ``deep_rim_*``,
     ``deep_drain_*``, ``deep_sway_*``, ``deep_held_um``, ``deep_points_*``,
     ``deep_crowns_*``), 18 ``downhill_*``, ``deep_eyes_differ``, 24 ``crown_*`` and ``pathway_lumen``, the layers
     79, and a model specification can set 702. ``tissue.STREAMS`` has 61 uses, twenty-four of
     them of side trees, crowns and lines (52040 to 52065); 52020 to 52024, 52041 and 52057 are
     not given out again. What the numbers of a rule may be one by one stands in a table
     (``retina/doors.py``). A field with side trees refuses ``stems`` 0, a ``tree_piece`` above
     0.017 mm, a ``halo`` below ``side_tree_farthest``, below what a crown reads (three times
     ``crown_longest``, ``crown_clear`` and 0.014 mm), below what a corner of a vessel reads
     (three times ``side_tree_pull_mm`` and 0.067 mm), below what the lumen of a line does
     (three times ``line_lumen_along``), where the deep bed drains in small trees below 1.5 mm,
     or below what lies upstream of a line of that bed (1.43 mm with the defaults), and numbers
     with which nothing can be laid, by the name of the parameter and before an eye is read
   - **Defaults.** ``octa_dataset``, ``octa.dataset.write_dataset`` and ``scene_of`` take
     ``plex_3mm_export`` and the field at the fovea where they are not told, and grow an eye
     with side trees; the look of pictures in articles is ``--presets plex_3mm_matched``.
     ``capillaries: {side_trees: 0}`` in the params gives the grown bed. ``run.json`` says
     which was built; a data set of grown eyes that does not say it was begun by other code and
     is not closed. The shipped model specification asks for side trees in a field that is
     added to its list. ``PARAMS["side_trees"]`` stays 0: ``capillaries.network`` and a
     specification without that entry build beds that are grown, and ``vnv_capillary_report``
     builds without side trees whatever a default is
   - **Twenty-five forms of a preset**, each off by default (``octa/presets.py``,
     ``motion.py``, ``compose.py``, ``acquire.py``, ``uneven.py``). Five are of the static
     noise of a zone: ``Noise.clusters``, a part of it that is smooth over some 0.05 mm, so
     that the grain comes in clusters; ``Noise.rows``, a part that all A-scans of a row have in
     common; ``Noise.thin_power``, by which it is fainter where the zone holds more tissue;
     ``Noise.strokes_px``, by which its grain is drawn out into short strokes; and
     ``Noise.skew``, by which it leans to bright values. ``Motion.drift_um``, ``drift_even``
     and ``drift_back``: every B-scan lies a little aside of the one before it.
     ``Display.background_most``, ``Display.background_from`` and ``Display.background_wide``:
     the level at which a background holds the picture, the level above which it reads it, so
     that plain noise takes nothing of itself away, and a second background over a wider reach.
     ``Display.row_offset_over_um``: the offset that the display takes from a row is read about
     every place of it and not over the whole row. ``Display.gain_rule``: the gain of a scan
     moves the white of its display alone ("white"), and not its noise over the black, as it
     does where it multiplies the picture ("picture"). ``Preset.gaps`` (a record ``Gaps``): a
     thin vessel shows no flow where no red cell passed in any of its looks. ``Preset.uneven``
     (a record ``Uneven``, in the new module ``octa/uneven.py``): every small vessel of the two
     deeper beds gives a share of its signal that belongs to it, fades slowly along it and is
     the same in every scan, where it reaches down into the slab ``deep``.
     ``Preset.speckle_rule``: the speckle of neighbouring A-scans is alike as the light of two
     beams at that distance overlaps ("beam"), or as a chain hands it on from one to the next
     ("chain"). ``Preset.speckle_below``: the speckle of a slab that does not begin at the
     inner surface is so many times that of the first. ``Preset.speckle_even``: over a wide
     vessel, where the signal is near that of free flow, the speckle evens out and leaves the
     smooth bright face that such a vessel has on a scan. ``Preset.veil`` (a record ``Veil``):
     such a slab has a faint grey ground in patches where it holds vessels of its own. Eight
     are of a slab from which the device removes projections. ``Preset.removal_loss``: it loses
     a share of its flow where the scan shows a vessel above it. ``Preset.removal_grey``: at
     the same places it has a faint copy of what lies above, with the grain of that and, where
     ``tail_by_calibre_um`` is above 0, fainter for a thinner vessel. ``Preset.removal_near``:
     that copy fades where the slab itself shows no flow. ``Preset.removal_noise``: the noise
     of the slab loses a level at those places, and what is left of it varies the more.
     ``Preset.noise_beside_flow``: what stands of that noise is the stronger the more flow the
     slab shows about the place. ``Preset.removal_background``: it loses a background of its
     own in the place of the local one of the display. ``Preset.removal_haze``: it has a soft
     grey about what the scan shows above it. ``Preset.foot_grey``: it has one where the
     venules that drain a bed rise from it. ``lost_to_removal`` and ``grey_of_removal`` of the
     record of a shot have the share and the copy. That record, ``run.json`` and
     ``dataset.json`` name the forms, the labels follow them as far as ``docs/model.md``, 13.7,
     says, and each number is refused by its name where nothing can be computed with it
   - **The preset** ``plex_3mm_matched``, the seventh, is ``plex_3mm`` with 62 numbers set
     anew, all of these forms on but ``removal_grey``, ``speckle_even``, ``background_from``,
     ``row_offset_over_um`` and ``gain_rule``, and tails that go by the calibre
     (``tail_by_calibre_um``). It was set together with the vessels on published pictures of a
     PLEX Elite 9000 at 3 x 3 mm, five of the superficial and four of the deep slab, from five
     articles (Sacconi et al. 2020, Singer et al. 2020, Terheyden et al. 2020, Kawai et al.
     2021, Zheng et al. 2026, each under CC BY 4.0; numbers of them alone are in the package).
     It is no measurement of the device, and nobody has looked at its slabs ``all`` and
     ``retina``. ``EVIDENCE`` has 119 entries for it. Fifteen of its numbers were chosen by the
     readers who chose the deep bed: a brightness of its own for every small vessel of the deep
     slab, with a wide spread and in soft patches, a grey ground, fewer gaps along a capillary,
     a brighter deep slab and a finer grain of its dark middle. In the superficial slab such a
     brightness came behind in 42 of 48 orders, and that slab has none
   - **What the removal of projections takes from its deep slab and leaves there**, and the
     grey about the feet of the venules, were set by a comparison with four published pairs of
     pictures of the one device, the superficial and the deep one of one scan each, of four of
     those articles: where the superficial picture is bright the vessels of the deep one are
     dimmer, and the gaps between them grey; in the dark centre of the deep one nothing of the
     superficial capillaries stands, and the pixels under them are black more often than
     beside them; and where venules gather the bed the ground is grey. The grey copy that the
     preset had in those gaps is off again, because readers put pictures without it first in 32
     of 48 orders. That is no finding on what in the device makes any of it
     (``docs/model.md``, 13.3 and 13.5)
   - **Where the two slabs of that preset meet.** Its superficial slab ends and its deep one
     begins 16 um above the place that the published rule of the device gives. In the layer
     model of the package that rule cuts below the deep bed out to some 0.85 mm from the
     fovea, and where the preset cuts, the cut crosses the bed at the radius at which the dark
     centre of the published deep pictures ends. A count asks for that: just outside the rim
     of that centre the fine structure of the deep picture goes with that of the superficial
     one in the published pairs, and in the pictures of the preset it does so now, where it
     went against it with a bed that ended there. So the rim is taken for a cut of the device,
     and the deep bed goes on within it and stands in the superficial picture
     (``docs/model.md``, 13.3 and 13.10). The README of a data set says of a preset whose
     slabs have two borders where either is cut and what lies between, and has the lines of
     ``NOT_CLAIMED`` on the cut of a preset (``NOT_CLAIMED_OF_ITS_CUT``) where the params of
     the run left both bounds as they are. A noise zone without thickness goes to a slab by
     the depths at the place where no rule says which of two surfaces is the inner one (13.5)
   - **The truth in depth of a field with side trees** misses no thin vessel: every one of the
     126,500 to 174,700 pieces of a field of 3 mm at the fovea is met by a sample line, and
     every voxel on the centre lines has lumen (eleven eyes; 13.7)
   - **What was read on pictures beside published ones**, outside the package, by readers that
     were AI vision models (``docs/validation.md``, 7.9). In the last two tests eight of them
     for either slab saw scans of nine unseen eyes under ``plex_3mm_matched`` beside four
     published pictures, with the vessels as they were before they were chosen anew beside
     saved scans. Of the superficial slab they called 20 of 32 pictures of the model real and
     17 of 32 published ones: they did not know which kind is the real one. Of the deep slab
     they called 9 of 32 and 24 of 32 real, and told them apart without a miss. Nine other
     readers marked how the finest vessels of a superficial picture look to them, from 1, a
     web, to 7, small arteries and veins: 1.1 for beds without side trees, 4.8 for an earlier
     version of these lines and trees, and 5.1 for published pictures. What still differs is
     listed there, with the numbers of the pictures
   - **Beside the scans of a public set** (``docs/validation.md``, 7.10): the rows of 7.8
     read again on eight eyes with side trees, under ``plex_3mm`` and under
     ``plex_3mm_matched``, with nothing fitted. Under the second the dark middle has the size
     of the real one (242 and 545 um in the two slabs for 233 and 528) and the net of the
     capillaries is as open; its display is harder than that of these scans, with twice as
     many black pixels
   - **The preset** ``plex_3mm_export``, the eighth, is ``plex_3mm_matched`` with the
     numbers of its look fitted on scans as the device saves them, where that one was set by
     pictures as articles print them. A first fit went by the medians of 79 scans
     (``docs/validation.md``, 7.11). A second read 73 of these scans themselves and set 31
     numbers of the camera together by 231 measures of the two slabs, on eight eyes with
     side trees (7.12 there). Five rules came with it that the other has off: a faint copy
     of the vessels above in the deep slab, a speckle that evens out over wide vessels, a
     local background of what lies above plain noise, the offset of a row read about every
     place of it, and a gain that moves the white of the display alone
     (``display.gain_rule``). Eight rules of the other are off, a look follows a Weibull
     law, and the two single slabs meet 23 um above the place of the published rule. A last
     setting, of 39 numbers by single readings of the same scans, put on eleven rules that
     no other preset has: seams between B-scans, an offset of a row as a factor, a shoulder
     of the display, a sharpness that changes over a scan, a blur and a speckle that differ
     along and across the rows, and what the removal of projections takes and leaves
     (``docs/model.md``, 13.3). The preset brings ``signal_sd``, ``speckle_sd``,
     ``background_sd`` and ``black_shift_sd`` to the randomiser. With them its scans lay,
     before that setting, 0.75 times as far apart as those 73 in the deep slab and 0.84
     times in the superficial one, in the median of the measures. ``octa_dataset`` takes it
     where it is not told otherwise, and ``--presets plex_3mm_matched`` gives the look of
     print. ``EVIDENCE`` has 128 entries for it and 735 in all, ``NOT_CLAIMED`` 30 lines.
     What is near the scans and what is not, on the eyes of the fits and on others, stands
     in 7.11 and 7.12
   - **Mended in such a field**: a line stands on the wall at which it was
     cut, and what goes on from an end or ties a line is laid only where it
     crosses no piece that stands. The zone beside an artery that a grown
     bed keeps free is free in a bed in lines as well
     (``BedFields.free_beside_an_artery``, ``Banks.free``). The nearest
     wall of a vessel is the nearest, where it was that of the nearest
     axis. A branch keeps from the vessels of the other kind
     from its first step on. An end of a drawn vessel that turns against
     its own course goes, one that leaves its vessel backwards goes
     whole (``side_tree_end_leave_deg``), and a vessel keeps its lumen
     where such a branch went (``side_tree_lost_taper_um``).
     ``outline_mm`` of a field with side trees is the innermost closed
     way of its vessels. ``vnv_capillary_report`` refuses a network with
     side trees that it is given (``--networks``): its rows were set on
     beds without them. ``RetinalVasculature`` says in its log which
     layers the side trees put in force. ``line_lean_uneven``,
     ``line_lean_lengths`` and ``line_lean_vein`` are gone
   - **Labels under a drift.** Where the drift of the eye alone set two
     rows apart, what lies between them in the eye is drawn on the
     nearer row, for lines, strokes, calibres and the pieces that a
     policy asks one by one: a level capillary along the B-scans had no
     line at all in one scan of twelve. In a picture of more pixels than
     A-scans a line goes on from row to row. A break that an event makes
     stays one, and a scan without a drift has the labels that it had,
     to the byte
   - **Black in what is called visible.** ``visible_<slab>`` is of the
     picture before its display, and its entry says so.
     ``scans.parquet`` has ``visible_black_<slab>``, the share of its
     pixels that are black in the exported picture (13.7 has it for
     ``plex_3mm_matched``, where it is not small), and the README of a
     data set has the medians of its run and what makes a vessel black
   - **A shot knows its scene.** The record of a shot has ``field`` (the
     centre, the side and the A-scans) and ``scene_sha256``.
     ``labels.labels``, ``truth.shown`` and ``truth.shown_beyond`` refuse a
     shot of another preset, field, eye or set of vessels by what differs
     (``acquire.check_shot``), where they gave arrays that said nothing
   - **The drift of** ``plex_3mm_matched``. Its steps are not evened
     (``drift_even`` 0; the 0.28 of the search evened nothing). Its
     evidence says on which four of the five published pictures the step
     was read, at which size, and what the fifth gives. It hides the
     breaks of the events that the preset carries, which ``EVIDENCE``,
     ``NOT_CLAIMED`` and ``docs/model.md``, 13.10, say. The steps that the
     A-scans read are longer than those of the plan, 2.25 um for 2.0 with
     a fine pixel of 2.5 um (13.5)
   - **The scans of that preset lie as far apart as the published pictures do.** Four articles
     show both pictures of one scan, and the settings of a scan were looked for with which the
     model comes nearest to each of these pairs by itself. How far these lie apart is what the
     preset holds: ``display_gain_sd`` is 0.377 for 0.063, and the preset brings
     ``speckle_sd`` 0.233 to the randomiser for 0.10 (``presets.RANDOMISER``). It brings the
     spread of the black as well, which the package computes from the black of the preset so
     that it falls below 0, where a scan has no black pixel, in one scan of a hundred
     (``docs/model.md``, 13.6). The scans of the other presets are what they were
   - **No drawn scan of that preset is far too dark, and they move less unequally.** A new
     number of the randomiser, ``display_gain_least``, is the least gain of a scan: the
     logarithm of a lower one is mirrored at it. The default is 0, which is none.
     ``plex_3mm_matched`` brings 0.85, the least of the gains of the four pairs, where a third
     of its scans had a lower one and nine in a hundred one below 0.6; their gains now lie 0.25
     apart, for the 0.377 before the mirror. And it brings ``motion_shape`` 3 for the 1 of the
     randomiser, by how far the rows of five published pictures lie aside of each other. So
     every drawn scan of this preset is another one at every ``amount`` above 0. A data set
     that was begun before that is not closed by this code: the closing step asks a run for
     every number of the randomiser and for what each preset brings to it
   - **One table of the forms** (``presets.FORMS``, with
     ``OFF_BY_DEFAULT`` and ``forms_of``), and one reading of displaced
     A-scans for the acquisition and the labels
     (``acquire.parts_to_lay_again``, ``cell_in_parts``)
   - **A measure** (``vnv/octa_measures.py``): ``line_wander``, how far
     the rows of a picture lie aside of the rows near them, as far as
     parts of a row that hold separate tissue have it in common
   - **Scans in which every line moved**, as a drift makes them: all
     parts of a label are drawn at once (``raster.Windows``), the same
     labels to the byte in a fifth of the time; a volume that is mostly
     displaced reads the whole fine grid once; and the README of a data
     set in which every scan moved has lines of code that read its labels
     and its truth through the shifts, where it ended in an
     ``IndexError``
   - **Mended beside them**: labels of a scan whose picture has fewer
     pixels than A-scans, where a displaced B-scan held the centre of no
     pixel; and the closing step of a data set whose ``run.json`` names a
     preset that the package does not have, which refuses it by the name
   - **What this entry did not change** (the first one did). The eye of a seed, its
     node table, the data sets of ``vessel_dataset`` and the two files of a run of
     the shipped specification. A field without side trees, byte for byte, but for its
     description, which names the parameters. The six presets that there
     were: their digests, pictures, maps and labels, not by a bit (the
     record of a shot has two entries more). The format versions
   - **Tests and documents.** 6508 tests, 2713 of them of the instrument and its measures.
     ``tests/test_retina_side_trees.py`` is written anew, ``tests/test_retina_lines.py``,
     ``tests/test_retina_crowns.py``, ``tests/test_retina_downhill.py``,
     ``tests/test_octa_forms.py`` and ``tests/test_octa_uneven.py`` are new, and the pin of the
     small field with side trees is measured again. ``docs/model.md``, 12.15, is written anew;
     ``CLAUDE.md`` is a tenth of what it was and names the sections that have the rest

 - Data sets say which of their networks were built with side trees, and
   the parameters of a field have a door

   - **What a data set says.** ``scans.parquet`` has the column
     ``side_trees``, a truth value beside ``flow_solved``, in every data
     set: whether the network of the scene was built with side trees, as
     its description says under the key ``side_trees``. The row of a scan
     holds that entry under ``network``, ``dataset.json`` counts the
     scenes (``networks.scenes_with_side_trees``), and the README says
     what side trees are, what a piece of one is to a label and to the
     truth in depth, whose numbers the run used and what is known of such
     networks. A data set without them has none of these sentences. A
     network of another maker that has side trees and no such key is not
     known as one
   - **The key counts only as what the capillary model writes under
     it**, a mapping that is not empty: a description whose key holds
     anything else is refused by the name of its network
   - **One eye is one retina.** The networks of one eye are built with
     side trees or without them, all of them. A run that is given an eye
     of both kinds is refused before anything is written, and the closing
     step refuses the scans of such an eye, since several commands may
     fill one directory
   - **A door for the parameters of a field.**
     ``capillaries.check_parameters(params)`` raises what a field raises
     for its parameters without an eye, in the same words, and builds
     nothing. ``octa_dataset`` asks it before an eye is grown, so that
     what it refuses leaves the directory as it was: a margin or a halo
     below 0, a longest piece that is no length, and what a field with
     side trees refuses
   - **What is made once for an eye** is kept with its plan
     (``EyePlan.kept``): the side trees of the eye serve all its fields.
     ``BedFields.set_side_trees`` takes the length of the trees off what
     the superficial bed is asked, the same number at a place in every
     box
   - These parts came with an earlier generator of side trees, which was
     in no release and which the entry above replaces

 - The gap of a seed candidate of a capillary bed has a greatest value,
   a new parameter of the beds, ``greatest_gap`` (0.5 mm): a candidate
   keeps others away no farther than that, however little is asked at
   its place. This can alter the network of a field whose built box
   holds a seed candidate with a gap above 0.5 mm, which is where a bed
   fades (in the eyes that were counted, the intermediate bed from
   about 4 mm from the fovea outward, and in five of the ten eyes 2001
   to 2008 and of the tests also 1 to 6 seeds of the superficial bed,
   the nearest 12.0 mm from a fovea), and alters no other. With
   ``greatest_gap`` 0 every field is, in its nodes, its segments and
   its layer file, the bytes that it was

   - **What was found.** A field away from the fovea did not save one
     network with every halo that holds it. This was found on one eye,
     eye 6001, outside the package and with the package as it stood,
     and every number of this point is of that eye. The seeds of a bed
     are chosen by a clash of candidates: a candidate keeps others away
     as far as its gap, 0.45 (``hard``) over the root of the seeds asked
     per mm^2 at its place, and one that can be no seed is sorted out
     only after the clash. The gap had no greatest value. One candidate
     of the intermediate bed at (-8.27, 1.27), where that bed does not
     stand, had a gap of 8.61 mm and took out candidates of lower rank
     up to 4.4 mm away, so that whether the built box of a field held
     that candidate decided seeds millimetres inside it. Built: the
     field of 3 mm at (-4.24, 4.24) saved 145 and 134 other pieces of
     80,800 with a halo of 2.5 mm than with 1.5 or 2.0 mm, and the
     field of 3 mm at (-4.5, -1.0) 1,401 and 1,327 other pieces of
     90,000 with the default halo than with 2.0 mm. Counted on the
     candidates and not built: of 653 fields of 3 mm on a grid of 0.5
     mm, 138 held, in what they save or within 0.3 mm of it, a seed
     that their box decided otherwise than the whole eye, and of 333
     fields of 6 mm, 129; no such seed lay nearer than 4.0 mm to the
     fovea
   - **The rule** (``retina/beds.py``, ``retina/bed_params.py``).
     ``seeds`` takes one argument more, ``greatest_gap`` (mm; 0 by
     default, for a gap that is not held), and holds the gap of every
     candidate at it where it is above 0; the clash is as it was.
     ``greatest_gap`` is a rule of a tip, one number for all beds
     (``GROW_NAMES`` has 53 names), 0.5 by default in
     ``bed_params.PARAMS``, which has 165 parameters (a model
     specification can set 407), and a bed hands it to ``seeds``. What
     is no finite number of 0 or more is refused by name, by ``seeds``
     and by the rules of a bed. The prototype of the pattern holds no
     gap: this is a rule of the package that the prototype did not
     have, and the documents name it as such beside those that they
     named before
   - **What it holds.** Two candidates that clash are nearer to each
     other than the greatest gap, and a candidate goes whether or not
     the one that takes it out stays. So the seeds of a box are those of
     every larger box as far as they lie farther inside the lattice of
     the box than the greatest gap: by construction, for every eye,
     every field and every halo, and the default halo is three times
     that gap. On eye 6001, counted with the gaps held, none of the 653
     and none of the 333 fields is left with such a seed, and built with
     the package as it is, the field at (-4.24, 4.24) saves one network
     with halos of 1.5, 2.0, 2.5 and 3.0 mm and the field at (-4.5,
     -1.0) one with 1.5 and 2.0 mm, to the lumen and the strand. What a
     build reads of its box beside the seeds stays measured and not
     proven: growth in rounds, the ways of a grown bed to its draining
     and from its feeding places, the removal of dead branches, the bed
     of the nerve fibre layer and two searches for a nearest neighbour
     without a bound on its distance (``docs/model.md``, 12.11)
   - **What changes.** The description of every network names the
     parameter. Beyond that, nothing of a field whose built box holds
     no seed candidate with a gap above 0.5 mm: that gap is reached
     where the superficial bed is asked for less than 6.1 mm per mm^2,
     the intermediate bed for less than 7.7 and the deep bed for less
     than 5.9. Where a gap is held, the clash takes fewer candidates:
     seeds stay that a wide gap took out, none goes, and more seeds
     stand there than are asked for, at the most 1.59 times as many,
     which is what ``seeds`` draws for a seed. Counted on the candidates
     of eye 6001 and not built: 20 seeds more of 1,130 in its
     intermediate bed, the nearest 4.0 mm from the fovea, and none
     fewer, with the seeds of the superficial and of the deep bed as
     they were. Built, under the default and with ``greatest_gap`` 0:
     the fields of 3 and of 6 mm at the fovea of that eye are the same
     bytes in their nodes, segments and layers, and its field of 3 mm
     at (-4.24, 4.24) differs in 471 and 506 pieces of 80,800, in the
     intermediate and the deep bed and between beds. Counted with the
     package on the candidates of the eyes 2001 to 2008 and of the two
     eyes of the tests: 3 to 12 seeds more of 705 to 3,033 in the
     intermediate bed, the nearest 4.9 mm from a fovea. Of the builds
     that the tests made before, one is another network by it: the scene
     on the nerve head of eye 2003 that ``tests/test_octa_dataset.py``
     writes at the largest pattern of a data set. Its field of 6 mm,
     built both ways, differs in 3 and 1 pieces of 408,800, pieces of
     the intermediate bed within 15 um of the border of its margin,
     outside the grid on which the scene is drawn; the test pins nothing
     of the network and counts the 344,292 pieces that can reach that
     grid as it did before
   - **What does not change.** With ``greatest_gap`` 0 no gap is held,
     which is the rule as the pattern of the beds was built: the field
     at (-4.24, 4.24) of eye 6001 then saves, with halos of 2.0 and of
     2.5 mm, the two networks that it saved before, piece for piece.
     ``tests/reference/params.json`` holds ``greatest_gap`` 0, and the
     package builds the three fields of the reference as it did; their
     seed candidates have gaps of 0.26 mm at the most, so the rule
     would not act there either. No pin was measured again. Counted in
     the tests before the change: every pinned bed and field and every
     case that runs the prototype and the package side by side has
     gaps below 0.5 mm, and of the four fields of the tests of the beds
     whose box holds a wider one, one has a candidate that the held gap
     decides otherwise, the temporal field of the eye of the tests,
     which saves the same pieces both ways (the field of the test of
     the greatest gap, below, is a fifth, built for such a candidate)
   - **Not measured again.** ``vnv_capillary_report`` was not run again.
     The tables of ``docs/validation.md``, section 3.9, stand as they
     were measured: no built box of the fields at the fovea of the eyes
     2001 to 2008 holds a candidate that the held gap decides otherwise
     (counted), and the fields away from the fovea of the eyes 2001 and
     2002 hold none either or, where they hold one, save the same pieces
     under the default as with ``greatest_gap`` 0, under both rules for
     what a network draws (counted, and those built both ways). Every
     other count, megabyte and second that the documents
     give of a field or of a scene of a grown eye away from the fovea
     is of a build before this change, which is the build of
     ``greatest_gap`` 0; ``docs/model.md``, 12.11, says in how many of
     such fields of the eyes 2001 to 2008 a seed is decided otherwise
   - **Not built.** Candidates that can be no seeds are still sorted out
     only after the clash, where they have kept others away as far as
     the greatest gap: sorting them out before would change the seeds
     of every bed, the pinned beds and the reference with them. And the
     seeds of a field are still those of its built box, not of one
     clash over the eye
   - **Tests.** 8 more (4773): 7 in ``tests/test_retina_beds.py``, which
     has 229, and one in ``tests/test_retina_capillaries_rules.py``,
     which has 22. On made-up tissue in which a bed fades: a candidate
     2 mm away takes a seed out that nothing else takes out, and does
     not with the gaps held; with a greatest gap the seeds of a box are
     those of a larger box as far as they lie farther inside its
     lattice than that gap, under the keys of five eyes, on two kinds
     of such tissue and for two pairs of boxes each, where without one
     five of those twenty cases have a seed that the larger box decides
     otherwise; ``greatest_gap`` 0 is the call without the argument, to
     the bit; what is no greatest gap is refused by name, by ``seeds``
     and by the rules of a bed; and each of the three beds asks for its
     seeds with the greatest gap of its rules, and has the places of
     its second wave, with their distances, the same whatever that gap
     is. The eyes of the tests have no field that shows the reach of a
     wide gap: counted on their candidates, no field of 0.5, 1.5 or
     3 mm on a grid of 0.25 mm holds a seed, in what it saves or within
     0.3 mm of it, that a wider halo decides otherwise than the default
     one (the widest gap of the eye of the tests is 1.97 mm), so no
     test builds such a field of those eyes. The one test of a field
     builds one of a third eye, which it grows for itself: the field of
     1.5 mm at (1.5, 5.2) of eye 2007, with the default halo and with
     one of 3.0 mm, whose box holds a candidate of the intermediate bed
     with a gap of 8.4 mm where that bed does not stand. Under the
     default the two halos save the same network, to the last bit, and
     with ``greatest_gap`` 0 they do not: counted once, on one machine,
     703 of the 36,912 pieces of the default halo and 867 of the 37,076
     of the wider one stand in the one alone, by their places and
     labels (844 and 1,008 as the test counts a piece, with its lumen),
     and the test holds a floor of 100 on each. The eye and the four
     builds are processes of their own (36 s for the five in one run),
     and nothing of them stands in the process of the tests

 - The labels of a scan of an OCTA data set are made with less memory, a
   run reads what a scan could show before the labels of the scan are
   made, and a scene that keeps much for a beam keeps nothing from one
   step of a scan to the next. No file of a data set changes by a byte.
   The scene of a grown eye at the largest pattern that the command
   takes, which took more than 2 GB (the entry below), stays under them
   in every scene that was measured, and a test holds one such scene

   - **The labels of a scan** (``octa/labels.py``). A map is let go
     where it was read for the last time, so that nothing of one depth
     cell stands beside the next one under the beam, and of the drawing
     of a slab only the nearest line of every pixel stays. What is the
     same for the sixteen fine pixels of an A-scan is held at the
     A-scans: the cells that a slab holds at a place, and the level that
     hides a vessel. The piece of every fine pixel of a slab is drawn
     only where a policy reads it. The record of a shot is held to its
     form before anything is drawn, with the refusals and the words that
     it had, and its maps are laid on the grid of the picture where they
     are entered. The cover of every kind and bed is drawn for the call
     and is no longer kept with the scene. ``labels.labels`` takes and
     returns what it did
   - **The cells of a volume with displaced A-scans**
     (``octa/acquire.py``, ``octa/truth.py``) are a copy of what the
     scene keeps. An acquisition, and the reading of what a scan could
     show, let go of that copy before the next volume is read
   - **The order within a scan** (``octa/dataset.py``). A run takes the
     acquisition, then what the scan could show (``truth.shown``), then
     the labels, where it made the labels second: what a scan could show
     is read from the cells that the acquisition had the scene keep for
     its beam, which the labels never read. The files of a scan are
     written in the order that they had, and the seconds ``shown`` and
     ``labels`` of ``times/`` are those of their steps, as before. One
     thing differs for a caller: a scan that both steps would refuse
     ends the run with the words of what it could show, where it had
     those of the labels. In both orders no file of such a scan is
     written
   - **What a scene keeps from one step to the next** (``octa/scene.py``, ``octa/dataset.py``).
     ``Scene.cached_nbytes`` says how many bytes a scene keeps for beams. A run asks it once
     for a scene, when the first of its scans is acquired: where the cells that the acquisition
     had the scene keep, those of every volume at
     the A-scans, take more than 192 MB, megabytes of 2^20 bytes, the
     scene lets go of all that it keeps for beams once what a scan could
     show is read, and again once the labels of the scan are made, for
     every scan. A scene at or below the bound keeps as before: its
     scans in focus are taken first, and it lets go before each of the
     others. The rule has no option of the command and no setting of
     ``run.json``, no file depends on it, and the format of a data set
     is what it was
   - **What a scene takes.** A megabyte is 2^20 bytes, and a number of
     megabytes is the most that the one process of a command held. The
     field of 6 mm on the nerve head of eye 2006 with one scan of
     ``angiovue_6mm_hd`` on 512 A-scans and pictures of 1,024 pixels, in
     focus and with no A-scan displaced, took 2,113 to 2,129 MB (four
     runs, the entry below), in the labels of its scan; it takes 1,525.4
     and 1,534.5 MB, in the files of its scene. Scans that are harder on
     memory were measured on the nerve heads of that eye and of eye 2003
     at that pattern: a scan out of focus, a scan in which A-scans are
     displaced in both volumes, the labels on the fine grid as well,
     four scans of a scene. Four such commands took 2,085.6 to 2,816.7
     MB with the code of before (one run each), the most in what a scan
     with displaced A-scans could show, and take 1,595.4 to 1,822.3 MB
     (seven runs). The field of 6 mm at the fovea of eye 2003 at that
     pattern takes 1,686.6 and 1,691.9 MB with four scans out of focus,
     and the nerve head of eye 2006 under ``plex_6mm`` on 512 A-scans
     with pictures of 512 pixels 1,550.0 and 1,601.6 MB with four scans,
     where it took 1,986.3 MB (one run). No run of the code of then on
     the machine of these measurements lies above 1,822.3 MB; on three
     machines of the build on GitHub the test of a grown scene reached
     1,739 to 1,861 MB (the last part of this entry). The stand-in of
     the test at the largest pattern, which has three scans now, reaches
     1,495 to 1,540 MB in thirteen runs of its test, eleven of them
     1,495 to 1,501 MB, where it reached 1,621 to 1,664 MB with two
     scans (eight runs)
   - **What it costs.** A scene that keeps nothing lays the cells of
     every scan again, and its labels work out again what the A-scans
     see. That costs seconds where a later scan would have found them
     kept, which is a scan in focus after the first: 36 to 46 s for such
     a scan where it took 11 to 20 s, and 9 to 16 % more for a run of
     four scans that has one, on the nerve head of eye 2006 under
     ``plex_6mm`` on 512 A-scans and on those of both eyes under
     ``angiovue_6mm_hd`` on its 400 A-scans; and on the nerve head of
     eye 2003 at the largest pattern 82.8 and 85.4 s where it took 25.1
     s, and 452 s for the run of four scans where it took 367 s (one run
     keeping). A scan that is the first of its beam, as every scan out
     of focus is, and a scene with one scan, which is the default of the
     command, cost the same both ways. Made to keep, that nerve head
     takes 2,211.0 MB (one run): the rule holds it under 2 GB as much as
     the labels do
   - **The number, and what it does not say.** 192 MB is the largest of
     448, 384, 320, 256, 192 and 128 with which every scene that was
     measured and then keeps stayed at or below 1,900 MB, in two runs
     each: with 448 the scene at the fovea of eye 2003 at the largest
     pattern keeps 234 MB of cells and took 1,931.0 and 1,951.8 MB. The
     megabytes of the cells do not say how near a scene comes to 2 GB:
     the nerve heads on 400 A-scans keep 348 and 370 MB and took 1,481.2
     to 1,530.1 MB while they kept them. So they pay the seconds for the
     scene at the fovea. And one field of one eye can take either way,
     by the fixation offset of its scene, which is drawn with the seed
     of the data set and the number of the preset; its files are the
     same either way
   - **No byte moves.** Ten commands were run with the code of before
     and with the code of now, on the eyes 2003 and 2006, one small
     scene under each of the three presets that carry a notice among
     them: every file but the seconds of the steps has the same SHA-256,
     and every array of every archive the same name, type, shape and
     bytes (381 files, and 2,367 arrays in 102 archives, 1,930 of them
     labels). Seven scenes were written in both ways of keeping, with
     the same bytes. And the numbers behind the labels, which a label
     does not show, were compared in two processes, the modules of
     before against those of now, on four scenes and 14 scans: 492
     results that five functions of the labels return (488 arrays and
     four single numbers), with the shots, what the scans could show
     and 1,239 labels, without a difference; the same comparison finds
     a change that is planted for it. The stored labels, shots and
     digests of the tests stand as they were
   - **What was not measured.** An eye other than 2003 and 2006 at the
     largest pattern; a nerve head that holds lumen in more than 102
     depth cells or whose truth needs more than 112 of the 128 (by a
     reckoning of about 9 MB a cell from the two nerve heads, one with
     lumen in 120 to 128 cells would reach 2,048 MB on the machine of
     these measurements, and the reckoning was held against no eye and
     on no other machine); a second machine, and another Python or
     numpy, but for what the two tests at the largest pattern took on
     the machines of the build on GitHub (the last part of this entry).
     So the bounds of 512 A-scans and of 1,024 pixels are not shown to
     keep every scene of every eye under 2 GB
   - **Tests.** Eight more (4596; 1944 of them of the instrument and its
     measures). One writes the scene of a grown eye at the largest
     pattern as the command does, in a process of its own, and holds it
     under 2,048 MB: the nerve head of eye 2003 under
     ``angiovue_6mm_hd`` with one scan of the clinic population that is
     out of focus and has 13,147 and 12,288 A-scans displaced in its two
     volumes, and with its labels on both grids (1,761 to 1,784 MB and
     172 to 193 s in eight runs). One holds that a scene which keeps
     nothing gives the files of one that keeps, with the order of the
     two steps of a scan and their seconds; one that the answer is given
     once for a scene, by the cells of its first acquisition; one that
     each step of a scan asks a scene to keep its own and nothing else;
     one that a scene says how many bytes it keeps for beams; two cases
     hold what the A-scans see under surfaces that are not level, bit
     for bit; and one holds that the piece of a fine pixel is found only
     for the slab of a policy that reads it. The test of the stand-in at
     the largest pattern follows the order of a run and has a third
     scan, in focus with A-scans displaced in both volumes (112 to 137 s
     in nine runs, where it took 113 to 142 s with two scans). Four
     tests that stood hold more: that a scan which its labels or what it
     could show refuse ends a run by its name and leaves no file of it,
     that nothing is drawn before a record of a shot is refused, that
     the level of an A-scan acts on the fine pixels of that A-scan and
     on no other, and that the vessels of a scene that lie through each
     other are counted on the graph of its network before its truth is
     drawn, while no array of a truth stands in memory. As the three
     processes of the documents the 4596 tests took 19.5 minutes and
     1,356 MB (the instrument and its measures), 6.5 minutes and 1,638
     MB (the other tests of ``vnv``) and 16.4 minutes and 1,619 MB (all
     others), 42 minutes together, in one run at ``nice -n 15`` on four
     cores that other jobs shared, at a load of 1.4 to 1.7 in the mean
     of a process, with the data of every test cached, and none failed
     or was skipped; the two tests at the largest pattern held 1,774 MB
     (the grown scene) and 1,506 MB (the stand-in) in it, and 1,712 and
     1,786 MB (the grown scene) and 1,501 and 1,496 MB (the stand-in) in
     two runs of the tests of the data set alone after it
   - **Documents.** ``CLAUDE.md``, ``README.rst``, ``docs/model.md``
     (11, 13.4, 13.5, 13.7, 13.8 and 13.11) and ``docs/validation.md``
     (7.5 and 7.6) say what a scene keeps, the order within a scan, the
     rule of keeping with its number and its cost, what the bounds of a
     pattern hold and what was not measured, with these megabytes and
     seconds and the number of their runs; the docstring of
     ``octa/__init__.py`` and the comments at the two bounds of
     ``octa/dataset.py`` say it in short. What the documents gave before
     stands where a sentence compares, and is said to be of before; the
     comment at the bounds of a pattern is shorter than it was, and the
     megabytes of before that it no longer gives stand in
     ``docs/model.md``, 13.8, and in ``CLAUDE.md``. Three things are
     said that the documents owed from before: of the table of the eight
     scenes of ``docs/model.md``, 13.11, which megabyte is which (10^6
     bytes for a file, 2^20 for what a process held); in its sections
     10, 13.7, 13.11 and 13.12 that one of those eight scenes, 6 mm at
     the fovea of eye 2006, is another network since a capillary of the
     nerve fibre layer on one node is none (the entry below on that
     capillary); and in ``docs/validation.md``, 7.5, that the scene of 6
     mm which a test holds at the largest pattern is a stand-in. The
     minutes and the megabytes that the documents give for the three
     processes are those of the one run above; what they keep of earlier
     runs is said to be of earlier runs
   - **On other machines, and of two scenes of before.** The two tests
     at the largest pattern print what they measure, and the build on
     GitHub runs them on three hosted machines, under Python 3.11, 3.12
     and 3.13. One run on each, at commit 7121f62, gave 1,556 to 1,560
     MB for the stand-in and 1,739, 1,861 and 1,815 MB for the grown
     scene, which is of another network there, because the eye and its
     beds are built in another numerical environment: 344,302 pieces can
     reach its fine grid, where 344,292 do on the machine of the other
     measurements, and how many of its pieces are others was not
     counted. And rows of scenes that were kept of runs of before show
     that the field of 6 mm on the nerve head of eye 2006 held a
     capillary on one node when the megabytes of the entry below were
     measured, the 2,113 to 2,129 MB that this entry takes from it among
     them: 23 pieces of 337,600 under ``angiovue_6mm_hd`` and of 334,958
     under ``plex_6mm``, which its networks no longer have.
     ``docs/model.md`` says the first in 13.8 and both in 13.11, and
     ``CLAUDE.md`` and ``docs/validation.md`` (7.6) the first

 - The numbers of the row of a scene of an OCTA data set are made with
   less memory and in less time: the measures of the truth in depth
   (``truth.measures``) draw every kind and every bed as its lumen alone.
   By the measures no number of a row, no array of ``tubes.shares`` and no
   byte of a data set changes. What was measured beside it at the bound of
   a pattern is said as well: the bounds were set on a stand-in, and one
   scene of a grown eye takes more than 2 GB at them

   - **The measures draw the lumen alone** (``octa/truth.py``,
     ``octa/tubes.py``). The numbers of the row of a scene draw the pieces
     of every kind, of every bed and of arteries and veins together again,
     each group by itself over the whole depth axis: nine drawings at the
     most. Each was a drawing of ``tubes.shares``, which lays five arrays
     on the voxels, the piece, the centre line, the kinds and the beds of
     a voxel beside its lumen (13 bytes a voxel at its return, 416 MB on
     128 depth cells of 512 x 512 A-scans), and the chords of every piece
     for those names. The measures read the lumen and the count of the
     pieces that no sample line meets, and nothing else of a drawing. They
     ask the rule for those two by ``tubes._lumen_alone``, a name of the
     rule's own that gives them for the arguments of ``shares``, to the
     byte, refuses what ``shares`` refuses and makes no other array over
     the voxels: 2 bytes a voxel, let go before the next drawing.
     ``tubes.shares`` gives what it gave, and its stored digests stand; no
     public name is added (163, as before) and no public function has a
     new argument. One name with an underscore more is taken by another
     module of the instrument, ``truth`` of ``tubes``, which the list of
     such names in ``tests/test_octa_package.py`` has
   - **What it takes.** A megabyte is 2^20 bytes, a number of megabytes is
     the most that a process held, and the runs with the measures of
     before were made beside those with the measures of now. On the
     stand-in of the tests at the largest pattern that a data set takes
     (``angiovue_6mm_hd`` on 512 A-scans with pictures of 1,024 pixels,
     430,000 pieces, 128 depth cells), the test that holds that scene with
     two scans under 2,048 MB reaches 1,621 to 1,664 MB in eight runs,
     where it reached 1,657 to 1,722 MB in eight runs before. In two runs
     of a script that takes the steps of that test the measures hold 1,368
     and 1,397 MB and take 15 and 21 s, where they were the largest step
     with 1,685 and 1,723 MB and took 36 and 32 s; the largest step is now
     the labels of the scan out of focus, with 1,622 and 1,674 MB. On a
     grown eye, a field of 6 mm on the nerve head of eye 2006 (112 depth
     cells) with one scan of ``plex_6mm`` on 512 A-scans and pictures of
     512 pixels takes 1,669 to 1,700 MB where it took 1,898 to 1,927 MB
     (four runs each), in the labels of its scan and no longer in the
     measures, which hold 1,423 to 1,476 MB and take 40 to 42 s where they
     took 136 to 146 s. On the standard axis of 64 cells the measures were
     not the largest step before: a scene of 3 mm at the fovea of that eye
     with ``plex_3mm`` takes 644 to 680 MB, as it did (642 to 689 MB; five
     runs each), and its measures take 2.0 to 2.7 s where they took 3.0 to
     3.5 s. One drawing that unites the chords by group would give the
     same numbers in less time still, and is not built
   - **By the measures nothing in a data set changes.** Every file but the
     seconds of the steps (``times/``) is the same bytes with the measures
     of before and with those of now: in runs of the command on seven
     scenes of eye 2006 (3 mm at the fovea as a left and as a right eye, 3
     mm on the nerve head, 6 mm at the fovea, and 6 mm on the nerve head
     on three patterns of two presets) and on one of eye 2003, and in the
     seven files of the stand-in scene on 128 and on 64 depth cells
   - **A sentence of the README of a data set** (``octa/dataset.py``). The
     section on the slabs said that every preset cuts its slabs between
     two surfaces of the layers "as the software of its device does". It
     now says that a cut is not everywhere the one that the software of
     the device of its preset makes, and that the evidence of a preset
     (``presets.<name>.evidence`` in ``dataset.json``, under
     ``slabs.<slab>.top`` and ``slabs.<slab>.bottom``) says of every bound
     whether it is the rule of that device, the rule of another device or
     an assumption, and what is not established about it; a test holds the
     sentence in the README of a run with every preset. No slab is cut
     otherwise and no entry of evidence changes: that sentence is the one
     thing in a data set that differs
   - **A run of the command is held to the most parts of the count on the
     graph.** The count of the vessels through each other
     (``truth.through_each_other``) refuses more vessel about a field than
     20 million parts of 2 um, which is 40 m. A run of the command that
     meets such a network ends in one sentence that names the scene, its
     network and the bound, and leaves what a run leaves that a scene
     stops; a test now holds that, with 4,100 capillaries of 9.9 mm about
     a field of 1 mm. The two lists of ``octa/dataset.py`` of what stops a
     scene name that bound
   - **What was measured at the bound of a pattern.** A data set takes a
     preset with at most 512 A-scans a side and pictures of at most 1,024
     pixels. The bounds were set on a stand-in, which a test holds under
     2,048 MB at them, and the documents said that the bounds keep a
     process within 2 GB. One scene of a grown eye takes more: the field
     of 6 mm on the nerve head of eye 2006 with one scan of
     ``angiovue_6mm_hd``, a device of two volumes, on 512 A-scans with
     pictures of 1,024 pixels took 2,113 to 2,129 MB in four runs, one
     with the measures of before and three with those of now, in the
     labels of its scan, which was in focus and in which no A-scan was
     displaced. With ``plex_6mm``, a device of one volume, on 512 A-scans
     and pictures of 512 pixels the same field stays under 2 GB (above).
     No bound, no label and no test is changed for it (which held until
     the entry above on the labels of a scan). The documents, the
     comment at the bound and the docstrings that said it now say what the
     bounds were set on and what was measured, and a run that needs more
     memory than a process may take ends with one sentence that names the
     preset and its pattern, as before. An eye whose nerve head needs more
     than 112 of the 128 depth cells was not measured
   - **Documents.** ``CLAUDE.md``, ``README.rst``, ``docs/model.md``
     (13.7, 13.8, 13.11 and 13.12) and ``docs/validation.md`` (7.5 and
     7.6) give these megabytes and seconds with their presets and the
     number of their runs, say by device which step of a scene is the
     largest, and say of the bound what was measured
   - **What else the documents say.** Section 7.8 of
     ``docs/validation.md`` names the rows of the one measurement of
     pictures of eyes of the model against real ones that are not near and
     stood in no table of the section, completes its sentence on the
     spectrum by what the measurement shows from 2 to 6 cycles per mm, and
     names the commit of that measurement by itself. Section 1 of that
     document gives the counts of the scans of AROMA, the real set of the
     PLEX Elite, by the folders of the set as it is downloaded and by
     Table 4 of its data paper, and says which is which. ``CLAUDE.md`` and
     ``docs/model.md`` (13.12) say that the stored digests of the truth in
     depth have since held on the machines of the build on GitHub, on
     three Python versions. And where ``CLAUDE.md`` and
     ``docs/validation.md`` (3.9) say that the seeds 9000 to 9023 are kept
     for the instrument, a clause names the one reading of the networks of
     the eyes 9000 to 9007, on which nothing was set
   - **Tests.** Three more (4588; 1936 of them of the instrument and its
     measures). One holds every number of a row to the last bit against
     nine drawings of ``tubes.shares`` over the whole depth axis, on axes
     of 64, 80, 96 and 128 cells, with more units of lumen in a group, in
     a layer and in the truth than 32 bits hold, and for the arrays of a
     left eye. One holds that the numbers of a row ask for less than 8
     bytes a voxel at one time beside the arrays that they are given, and
     that less than 1 byte a voxel of it stands when one of their nine
     drawings begins. And one holds the drawing of the lumen alone to the
     lumen of the shares and to their count of the pieces that no sample
     line meets, to the byte. ``tests/test_octa_dataset.py`` keeps its 214
     tests, with one case more in the test of the scenes that stop a run.
     As the three processes of the documents the 4588 tests took 19.4
     minutes and 1,306 MB (the instrument and its measures), 7.5 minutes
     and 1,619 MB (the other tests of ``vnv``) and 17.9 minutes and 1,639
     MB (all others), 45 minutes together, in one run at ``nice -n 15`` on
     four cores that other jobs shared, at a load of 1 to 2, with the data
     of every test cached; the documents give these in the place of the
     minutes and megabytes of an earlier run

 - What the documents and the tests say of the retina near the fovea.
   No number of the layer model changes and no output of the package:
   two comments, a passage of ``docs/model.md`` and four tests say what
   the retina of the model is there, and what it is not

   - **The two levels are assumed.** The comments of ``pit_floor`` and
     ``outer_centre`` in ``retina/layers.py`` named Shiihara et al. 2018
     for their numbers. That article stands for the relation alone, that
     a thick centre goes with a small avascular zone; it prints no
     thickness at the centre of the pit, and no article is known to
     print the first number of either parameter, 8 um of inner layers
     and 222 um of outer retina. The comments, the table of the traits
     in ``docs/model.md`` (12.2) and the text under it now say so
   - **What the retina of the model is near the fovea** (12.2, "Near the
     fovea"). On the eyes of the seeds 0 to 999, which were not grown,
     the whole retina is that of young white adults. It has 230.0 um at
     the centre point, where 76 white adults have 229 um with a standard
     deviation of 20 um (Ctori and Huntjens 2017, Table 2): an agreement
     that was found after the numbers were set. On the nasal meridian
     out to 1.09 mm it lies within 4.2 um of that group, whose means
     there are not printed: they were computed from the table of single
     subjects that the article publishes, with 0.288 mm taken for a
     degree and the nasal side assumed, and the document says so with
     every number of that table. At the last of these places the model
     lies 2.5 standard errors below the mean of the group, and the
     group is volunteers of one study, two thirds of them women: with
     its women and its men weighted alike, the model is up to 5.1 um
     from its means. In the central sector it has 280.3 um, where a
     cohort of white Spanish adults has 278.2 um in its 297 subjects of
     18 to 87 years and 277 um in the 56 of 18 to 33 years
     (Nieves-Moreno et al. 2017 and 2018), and in the means of the two
     rings it lies within 3.6 um of those 56; of their printed sectors
     it is 6 um thinner in the superior one of the inner ring and 12 um
     thicker in the inferior one of the outer ring
   - **What it is not** (section 10, item 13 of the capillary beds). The
     two parts of that whole are those of no measured group. In the
     central sector the model has 82.0 um of inner and 198.3 um of outer
     retina, where seven groups of three populations have 72.9 to
     99.3 um and 174.6 to 183.4 um by the map of the device of the
     source of the layers: the whole agrees with white eyes because the
     inner retina is thinner by about what the outer retina is thicker
     (against the white cohort 17.3 um thinner and 17.5 um thicker). At
     the centre point the nuclear layer has 131 um against 96 to 106 um
     in the three groups of the table of single subjects; at 1.09 mm
     the outer retina is 4.7 um thinner than in that of the three groups
     that has least; and the outer retina differs too little from eye to
     eye (a standard deviation of 4.55 um at 0.52 mm against 12.43 um in
     the white group). What this point gives of the groups of that table
     is computed from it as above, with the same scale and side assumed,
     and is not printed. None of this is mended. The beds do not read
     the outer retina; a slab that is cut at a distance from the surface
     of the pigment epithelium does
   - **Another eye, documented and not built.** ``outer_centre`` (213,
     9, 8) with ``outer_reach`` (0.39, 3.0) gives the central sector of
     the men of the source of the layers in its parts and the whole
     retina of South Asian eyes. The document has it as a setting of
     two parameters, with three faults that the defaults do not have:
     eyes that are thinner beside their centre than at it (34 of the
     19,976 eyes of the seeds 0 to 19,999 without the seeds 9000 to
     9023, which are kept for the instrument, by more than 0.5 um, and
     none with the defaults), a relation between the thickness at the
     centre and the rise beside it that is reversed (-0.48 where the
     model has +0.13 and the single subjects +0.20), and a deep bed
     that enters the deep slab of ``plex_3mm`` 0.169 and 0.186 mm
     nearer to the fovea
   - **Tests.** Four, in ``tests/test_retina_layers.py``, on the eyes of
     the seeds 0 to 999. No eye is thinner beside the centre of its pit
     than at it, where with a shorter reach of the outer retina more
     than four hundred are. The mean whole retina lies within 6 um of
     the white group at five places of the nasal meridian, and the test
     says that the numbers of the group are computed and their scale
     assumed. The central sector lies within 6 um of the two printed
     means of the Spanish cohort. And the mean deep bed enters the deep
     slab of ``plex_3mm`` 0.8583 mm from the fovea on the nasal and
     0.9235 mm on the temporal meridian, held to 0.002 mm, which pins
     the layer model and that slab rule together. No test holds the
     inner or the outer retina alone against a group

 - A capillary of the nerve fibre layer that closes on one node is none:
   the generator of that bed lays no capillary whose two ends are joined
   to one node, and the last step of a field takes closed strands of
   that bed. This alters the network of a field that held such a
   capillary or such a strand, and of no other; of eleven eyes of which
   fields were looked at, three held one, the second eye of the tests
   among them

   - **What was found.** A field of 6 mm about the fovea of eye 2006
     held one vessel on no way from a drawn artery to a drawn vein
     (``capillary_anatomy.without_a_way``, row H9): a radial capillary
     of the nerve fibre layer, 23 pieces and 0.26 mm, whose two ends
     were both joined to one node of the superficial bed. The rule of
     the two ends gives one end its node of the largest lean and the
     other its node of the least. Where every node in reach has one
     lean, each end takes its nearest node, and this capillary, cut
     short on both sides by the walls of two branches of an artery, had
     one node nearest to both its ends. The removal of dead branches
     takes no piece of that bed and lists none, and the last step of a
     field took blind ends only, so the network held it. The measure is
     right and is as it was
   - **The rule** (``retina/nerve_fibre.py``). A capillary whose two
     ends are joined to one and the same node is none, like one that
     lacks an end, and the record of the generator counts it with those
     (``without_an_end``). The rule of the two ends is as it was
   - **A second line in the field** (``retina/capillaries.py``). With
     what ends blind, the last step of a field takes a closed strand of
     pieces of the bed of the nerve fibre layer alone, one that begins
     and ends at one node or a ring without a junction, whatever
     generator laid it, and then looks for blind ends again. What it
     takes lies on no way whatever stands about it. It is no rule by
     which every vessel of that bed lies on a way: what is left of that
     bed on no way when no blind end and no such strand remains stays
     in the network and is listed nowhere. A test states two such forms
     as limits: a part of that bed with a junction of its own that hangs
     on one node, which no generator of the package lays, and a
     capillary of that bed on a dead branch that the removal leaves
     standing. The capillaries of the generator of the package have no
     junction of their own and can still meet in one, three or more at
     a node at which the removal takes every vessel of the bed below.
     The removal of dead branches is as it was: with that bed among
     what may go, the reach of the rules would have to be measured
     again
   - **What changes.** A field that held such a capillary or such a
     strand loses it and nothing else. Of the field of 0.2 mm at (1.953,
     -1.548) of eye 2006, 23 of 8,680 pieces and 22 of 8,430 nodes go,
     10 pieces get another strand number, because the two vessels that
     met at the node are one, and ``without_a_way`` reads 0 there where
     it read 1. Either of the two rules alone gives those bytes. The
     seven fields of the eye of the tests (seed 12), the pinned small
     field under both rules among them, are the bytes that they were,
     and so are the pinned bed of the nerve fibre layer and the
     candidates of its tile; the three builds of the reference hold no
     such capillary, and the reference test stands as it was. In three
     builds of tests that stood before, the rule of the generator acts:
     the second eye of the tests (seed 11) has such a capillary in what
     they build beyond what they save, and what they save is as it was
     (the next point)
   - **How rarely, as far as it was counted.** Before this change the
     capillary of eye 2006 was one of the 2,648 of that bed in a field
     of 12 mm at the fovea of that eye, under the default rule for what
     a network draws, and it stood in one of the eight scenes of 3 and
     6 mm of the eyes 2001 to 2008 that one run of ``octa_dataset``
     wrote (the entry below on the truth in depth of eyes that the
     command grows). For this change 49 fields of nine eyes were built
     before and after it, without their blood: the default eye as 3 mm
     at the fovea under both rules and as 6, 9 and 12 mm under the
     default one, and the 44 fields of the eyes 2001 to 2008 on which
     the reach of the rules was measured (3 mm at the fovea and 4 mm at
     (0.5, 0) of each, the three far fields of the eyes 2001 and 2002,
     under both rules). Their built boxes hold two capillaries
     with both ends on one node, that of eye 2006 under the default rule
     and one on the nerve head of eye 2003 with every row drawn, and
     one ring without a junction, in eye 2003 with every row drawn: two
     capillaries that were joined to the same two nodes of the
     superficial bed, at each of which the removal had taken its two
     vessels of that bed, 61 pieces and 0.75 mm. The rule of the
     generator lets such a ring be laid, and the last step takes it. 47
     of the 49 networks are the bytes that they were, every field of the
     default eye and every field of 3 mm at the fovea among them. Two
     fields of 4 mm at (0.5, 0) lose pieces: that of eye 2006 under the
     default rule 23 of 200,970, in the field proper, and that of eye
     2003 with every row drawn 31 of 250,844, the part of the ring that
     lay in its margin. On these two fields and on the two of 3 mm of
     the same eyes the reach of the rules from a halo of 0.6 mm is with
     the two rules what it was without them, and a halo of 2.0 mm saves
     what the default saves. With the two rules no piece of that bed
     lies on no way in what the 49 networks save, by the search of the
     measure run over field and margin, which does not find a dead
     branch that reaches the edge of what is saved. The two eyes of the
     tests are a tenth and an eleventh. Of the first (seed 12) the
     fields that the tests build hold no such capillary and no such
     ring. The second (seed 11 with the defaults) holds a capillary with
     both ends on one node under the default rule, 3.08 mm nasal and
     0.79 mm superior of its fovea: 9 points, its two ends 0.10 mm
     apart, the lean 0 at every node in reach of them and one node
     nearest to both. It lies in what three builds of the tests hold
     beyond what they save: the field of 3 mm at the fovea of that eye,
     built with a halo of 1.5 and of 2.0 mm
     (``tests/test_retina_capillaries_rules.py``), and its field of
     1.2 mm, built with a halo of 2.0 mm
     (``tests/test_vnv_capillary_report.py``). There the rule of the
     generator makes it none, and built before and after, without their
     blood, these three networks are the bytes that they were. A field
     of 6 mm at the fovea of that eye saved the capillary in its margin
     and loses 25 of 359,598 pieces and 24 of 344,891 nodes, and nothing
     else of it changes; with every row drawn the fields of 3 mm and of
     1.2 mm of that eye hold none. That is three eyes of eleven, two of
     them under the default rule and one with every row drawn: no more
     is known of how often a field holds one
   - **Not measured again.** The tables of ``docs/validation.md``,
     section 3.9, are of a run before this change; the pieces that the
     two fields of 4 mm lose lie outside the window in which the rows of
     that field are read. What the documents give of the eight scenes of
     the eyes 2001 to 2008 was counted with the capillary in the scene
     of 6 mm of eye 2006
   - **Documents.** ``CLAUDE.md`` and ``docs/model.md`` (12.9 to 12.11
     and 12.13) say what tests hold of vessels on no way, in which
     fields, and what a field does with the bed of the nerve fibre
     layer: the sentence that every vessel of a field lies on a way from
     a drawn artery to a drawn vein or is listed as left standing was
     not true of that bed, and is not made true by this. 12.9 gives the
     reason why that bed never goes at the removal, which is the
     prototype's, and 12.10 names a fault of the rule of the two ends
     that is not mended: under the default rule for what a network draws
     the lean is 0 at most nodes of the superficial bed, so that the
     rule decides nothing for most capillaries that are joined at both
     ends. ``docs/validation.md`` (3.9) says on which fields the row of
     vessels on no way was read
   - **Tests.** One test of the generator on made-up tissue, which fails
     without the rule: the same short capillary is none over one node
     half way between its ends and stands over two nodes of one lean;
     the rule as the tests state it a second time has the new sentence.
     Three tests of the field: graphs drawn by hand on which the last
     step takes a loop on a node of a way, two capillaries between such
     a node and a node of a dead branch, and a ring without a junction,
     and three on which it has to go on when a closed strand is gone,
     until nothing goes (a loop on a tail, a loop on a loop, a loop on a
     tail on a loop); a made-up generator behind the interface whose
     capillary on one node is not in the network of a field of seed 12,
     which is the network of that field with a bed of nothing; and the
     limits, as what they are

 - The slab rule of the PLEX Elite presets says where it comes from and
   what is not established of it, and the documents report the one
   measurement of pictures of eyes of the model against real pictures.
   No number of a preset changes: the six presets have the digests that
   they had

   - **The evidence of the rule** (``octa/presets.py``). The entries of
     the tops and the bottoms of the slabs ``superficial``, ``deep`` and
     ``all`` of ``plex_3mm`` and ``plex_6mm`` named the record of the
     AROMA data set for a rule that the record does not print. They now
     name what was held: the manual of the sister device, in which the
     maker prints the rule (CIRRUS HD-OCT User Manual, Models 500, 5000,
     2660021159751 Rev. A 2015-08, pages 7-25 to 7-28), and two articles
     that give it for the PLEX Elite 9000 under earlier software (Hong
     et al. 2020, Kleerekooper et al. 2020). And they say what is not
     established: the manual of the PLEX Elite 9000 was not seen; the
     real pictures behind the presets are slabs of a cloud algorithm of
     the maker, of which print says both, that it uses this rule (Garg
     et al. 2022) and that it has a multilayer segmentation (Aweidah et
     al. 2024); the record of the set gives its slabs by names of
     layers and prints neither number of the rule, nor how those layers
     are found; and how far the surface fitted to the pigment epithelium
     lies above Bruch's membrane is a share that the layer model
     assumes. The letter ``P`` of these entries holds for the two
     numbers of the rule, not for their use on those pictures. The
     bottom of the slab ``retina`` is an assumption now (``A``): no page
     that was seen ends a slab at the surface fitted to the pigment
     epithelium. The entries of the grid of ``plex_3mm`` say what was
     read on the files of the set (300 x 300 pixels) beside what its
     record and its data paper print (216 x 216 and 256 x 256). Of the
     84 numbers of ``plex_3mm`` 14 are published and 33 assumed, where
     15 and 32 were
   - **The 70 % are counted from the inner surface**
     (``octa/surfaces.py``). ``ZEISS_IPL`` lies below the inner surface
     by 0.7 of the thickness from ``ILM`` to ``ZEISS_OPL``, as the
     manual writes the rule, where the code had 0.7 of the depth of
     ``ZEISS_OPL``. It is a change of form that moves no picture of a
     network of the package: the layer grid of every field that the
     package builds has its inner surface at depth 0, and there the
     surface is the number that it was, to the last bit, which a test
     holds with the bounds of every slab and of every noise zone of the
     two presets. Where a network of another maker has an inner surface
     above depth 0, the cut lies higher than before by three tenths of
     that rise. Flat surfaces have ``ZEISS_IPL`` when they are given
     ``ILM`` and ``RPE``; given ``RPE`` alone they have ``ZEISS_OPL``,
     and no ``ZEISS_IPL`` any more
   - **One known miss more** (``octa/dataset.py``). ``KNOWN_MISSES`` has
     22 sentences, and the last is the first of eyes that the package
     grew: under ``plex_3mm`` the deep slab of such an eye has a wider
     dark middle than the real pictures that it was held against (the
     vessel nearest to the centre of that middle lies 801 um from it in
     the median of 24 rendered pictures of eight eyes, and 528 um in 79
     real scans of AROMA). By geometry alone, that is where the top of
     the deep slab by the rule of the preset lies against the deep bed
     of the model. Which rule cut the real pictures is not established,
     no number of a preset or of the model was changed for it, and no
     document says that the rule is right or wrong for those pictures.
     The README of every data set prints the sentence, and says that
     all its other points are findings on networks that stood in for
     those of a capillary model
   - **The first measurement against real pictures**
     (``docs/validation.md``, section 7.8). On 6 December 2026, outside
     the package, 24 nominal scans of eight eyes of the model under
     ``plex_3mm`` as it stands, in a field of 3 mm at the fovea, were
     measured by ``octa_measures.measure_scan`` and
     ``octa_continuity.continuity`` exactly as 79 real scans of the
     AROMA data set (doi:10.5281/zenodo.18258095, CC BY 4.0). Nothing
     was fitted on it, and the section says that many start values of
     the preset had been set before on statistics of pictures of the
     same set. The section reports it row by row, each row with both
     numbers, their distance in robust standard deviations of the real
     scans and the word of the rule of nearness; it says that its
     tables give a choice of the rows of the measurement, tells five
     rows at the border of the rule as such, makes no sum and no count
     of its rows, and lists what may not be said of the measurement. The
     documents that said that no picture of an eye of the model had
     been measured or held against a real one now say what was measured
     once, and what still holds: no preset is fitted, the package has
     no command and no test that makes the measurement, and no panel
     has seen a picture. The README of a data set of grown eyes said of
     its first known miss, slabs that hold more vessel than real ones,
     that it was not measured on networks of the capillary model: it
     now gives the share of vessel pixels that the measurement read in
     three slabs, for the rendered and for the real scans, and says
     that this was not measured on the networks of the data set

 - The truth in depth of every scene of an OCTA data set: for every
   voxel of a field how much of it is lumen, and of which vessel, drawn
   from the network as tubes in space. It is geometry: no picture in
   depth is built, and every number that the documents give for a truth
   volume so far is of a network that stood in for an eye, until the
   count on eight eyes of the entry that follows

   - **What it is, and what is not there.** An OCTA data set (the entry
     of the instrument below) now holds, for every scene (an eye, a
     field and a preset), the four files of its network and one truth
     volume, on the A-scans of the scene and on depth cells of 5 um: the
     lumen of every voxel, a hard label, and the piece, kind, bed and
     calibre of the widest vessel in it, with the crossings of arteries
     and veins as a table. Beside it, and never called truth, it holds
     what the depth cells of the instrument hold over the field and, for
     every scan, what that scan could show. Not there: a volume of
     signal, which the instrument does not make; and a measurement on
     eyes: the command writes the truth in depth of the eyes that it
     grows as of the networks that it is given, and one test holds such
     a run of one small field, but every number that the documents give
     for the truth is of planted tubes, of stand-in networks of the
     tests or of prototype networks, and says which, until the count on
     eight eyes of the entry that follows. The pictures and the labels
     of the instrument are the bytes they were, and no output of the
     model has changed
   - **The rule** (``octa/tubes.py``). A piece of vessel is every point
     within its lumen radius of the straight line between its two
     nodes, and the lumen of a network is the union of its pieces: a
     bend has no gap and no double count, a free end is round, and no
     piece is cut at the border of a field. ``shares(tubes, plane,
     top_um, step_um, count, use, shifts, band)`` draws that union on
     sample lines along the beam, at most 2.5 um apart (4 x 4 an A-scan
     up to a pitch of 10 um, 8 x 8 up to 20 um): the chord of a piece
     on a line is a closed form, its ends are rounded to whole steps of
     1/256 or 1/64 um, and the lumen of a voxel is a whole number of
     units, 20,480 to a voxel of 5 um. With it come the widest piece
     with lumen in a voxel, the widest piece whose axis passes through
     it (the centre line) and every kind and bed that is there. Nothing
     depends on the order of the pieces or on the bands of rows in
     which they are drawn. The module computes with five operations of
     64-bit numbers, imports numpy alone and knows no scene, no file
     and no table; ``check_tubes`` refuses by name, with the row, what
     cannot be drawn, and ``lines_inside`` says how many sample lines a
     lumen along the beam can have inside it: the least and the
     greatest over 256 x 256 places of its axis, which are the numbers
     of those places and no bounds. It refuses by name, before an array
     is made, a lumen of more than 400 um, the widest that the
     instrument reads, and one that is more than 320 of its sample
     lines wide (``MOST_LINES_ACROSS``). Text is no number for the
     rule, also where it spells one: a pitch, a diameter, a top or a
     depth step that is given as text is refused by its name, and so
     are ends or radii that hold text, truth values or objects
   - **The truth of a scene** (``octa/truth.py``). ``volume(nodes,
     segments, meta, layer_grid, centre_mm, field_mm, a_scans)`` gives
     the arrays of a truth file from the tables of a network and reads
     no preset: ``lumen``, the hard label ``vessel`` (at least half
     lumen, or on a centre line), ``piece``, ``kind``, ``bed``,
     ``calibre_um``, ``centreline``, ``kinds``, ``beds`` and ``layer``
     (among the eleven surfaces of the layer file), on a depth axis of
     64 cells from 20 um above the inner limiting membrane that grows
     in blocks of 16 only where a lumen needs it, with the place of
     every voxel in two arrays (``origin_mm``, ``step_mm``). ``check``
     holds that the arrays are of one mind, ``measures`` gives the
     numbers of the row of a scene, with every kind and every bed drawn
     by itself and the voxels with lumen in every layer by the vessel
     that has each, ``through_each_other`` counts on the graph of the
     network what a drawing does not tell from a junction (the pairs of
     pieces without a node in common whose lumens lie through each
     other where their axes cross, and the length of the vessels that
     are not drawn inside the lumen of a drawn artery or vein, by the
     two rules with which the capillary beds are measured), and
     ``crossings`` measures at every listed crossing of a drawn artery
     and a drawn vein which of the two is on top in the volume, where
     the description of a network gives the order that the eye planned:
     an end of a piece is part of it, so that a crossing on a node is
     found whichever way its quotient rounds, and where the two axes
     have one depth neither vessel is on top, which is counted apart.
     ``cells`` gives what the depth cells of the instrument hold, level
     tubes with the radius that a preset draws, ``against_cells``
     counts where the two rasters part, ``shown`` says where a scan
     could have shown flow (it could not where a blink took its B-scan
     or the reflectance took the flow to nothing), ``shown_beyond``
     counts the voxels in which it could have shown flow in depth cells
     that the axis of the truth does not hold, and ``displaced`` counts
     the A-scans that read another place. ``flipped`` gives the arrays
     of a file as an eye is written as a left eye and turns those of
     such a file back, ``digest`` gives their SHA-256, and ``VOLUMES``
     is the dictionary of the three volume files. ``volume`` takes the
     shifts of a displaced scan in the frame of the eye: those of the
     file of a left eye, which stand in the frame of its pictures, are
     turned back with ``flipped`` first. ``measures``, ``crossings``
     and ``flipped`` refuse by name what is no set of arrays of a
     volume file
   - **In a data set** (``octa/dataset.py``, format version 1, of which
     no data set has been passed on). A run of networks of the exchange
     format writes for every scene, before its first scan,
     ``networks/<prefix>...``, ``truth/<prefix>.npz``,
     ``cells/<prefix>.npz`` and ``scenes/<prefix>.json``, and for every
     scan ``shown/<id>.npz``; the closing step adds ``scenes.parquet``,
     ``crossings.parquet`` and ``volumes.json``. ``scans.parquet`` gains
     the columns ``scene``, ``a_scans_displaced``,
     ``a_scans_beside_field``, ``voxels_shown`` and
     ``voxels_shown_outside_axis`` (what a scan could have shown in
     depth cells that the volumes of its scene do not hold, 0 in nearly
     every scan), ``run.json`` says whether a run writes the truth
     (``settings.truth.written``), and ``dataset.json`` counts the
     scenes of every preset that carries a notice
     (``noncommercial_scenes``). **The option ``--keep-networks`` and
     the argument ``keep_networks`` are gone**: the network of a scene
     is always written, and a run of ``--legacy-networks`` writes none
     of the new files. A volume of an eye that is written as a left eye
     is flipped along its columns, as its pictures are; the files of a
     network never are. The same run gives the same bytes in every file
     of the truth, and a scene that was stopped is written again with
     them. ``TABLES`` (four tables now), ``NETWORK_TABLES`` (every
     column of the two tables of a network with its unit and meaning,
     and the keys of its description), ``PICTURES``, ``labels.LABELS``,
     ``truth.VOLUMES`` and ``other_files`` are the one source of the
     data dictionary, and ``check_dictionary`` holds every volume file
     against it by the names, types and shapes of its arrays. The
     closing step computes the digest of the arrays of every truth file
     and holds it against the row of its scene: a file that cannot be
     read or that holds other arrays is refused in one sentence that
     names it and says how it is written again. A data set that code of
     before began is not taken up and not closed
   - **The README of a data set** has a section "The truth in depth",
     every number of which is computed from the run: the rule and the
     sample lines of every preset, the voxel of each, how much of the
     lumen the hard label holds, the voxels of two kinds, what a truth
     volume is not (a picture or a volume of a device, a signal, curved
     as a retina is, wall or tissue, a grading, held against a real
     volume), where the truth and the cells of the instrument part, the
     faults of depth of the networks, which the truth shows and does
     not mend (the lumen that arteries and veins both hold, a table of
     beds by layers, the voxels that lie in layers in which their
     vessels do not belong, each with the vessel that has it, and the
     vessels that lie through each other, in pairs and in mm, each a
     column of ``scenes.parquet``: ``voxels_drawn_and_beds_by_layer``,
     ``pairs_through_each_other`` and ``length_mm_in_drawn_lumen`` are
     new), the crossings, in how many of them neither vessel is on top,
     and what a scan could show, which is a mask and no label: the
     truth as a scan that moved read it is in no file and is drawn from
     the shifts of its file, for an eye that is written as a left eye
     from the arrays turned back with ``truth.flipped``. It ends with
     the lines of code that read a truth volume, find the voxel of a
     node, make the lumen label of a slab from the cells and compute
     the digest of a truth file, which a test runs as they are written,
     for a left and for a right eye. Among the scans of the scenes
     whose pictures have one pixel an A-scan the lines take the first
     that did not move, whichever scene it is of, and stop only where
     the data set has none; the section says so, and what a strand is
   - **What is refused.** A preset whose A-scans lie more than 20 um
     apart is a usage error before a run begins, unless the run is of
     ``--legacy-networks``. So is one whose A-scans lie less than 0.075
     um apart: the README counts for every pitch the sample lines inside
     a lumen of 6 um, which ``tubes.lines_inside`` does for 320 lines
     across a lumen at the most, so that such a run would write its
     scans and could not be closed. A scene whose truth cannot be drawn
     ends a run by its name and leaves what was written: a field at the
     edge of its network (a truth needs the widest lumen radius and half
     the longest piece of the tables to spare beyond its field), lumens
     that need more than 128 depth cells, a network that the exchange
     format refuses, and pieces that lie on each other in more places
     than the count of the vessels through each other looks at (20
     million pairs of parts near enough to cross). A file of a scene or
     of a scan that cannot be written, as on a full disk, ends a run the
     same way, in one sentence that names the file: a part of it may be
     left, and the same command writes the scene or the scan without a
     row again
   - **What it costs, and what is known of its limits.** On stand-in
     networks, on four cores that other jobs shared: a scene of 3 mm on
     300 A-scans with its truth, the numbers of its row and its cells
     peaks at 530 to 537 MB, with 1.9 s of work for the truth and 4.1 to
     4.5 s for the draws by kind and bed (nine drawings, 2.0 to 2.4
     times the truth: one drawing that unites the chords by group would
     give the same numbers in less time and is not built); at the
     largest pattern that a data set takes (512 A-scans, 8 x 8 sample
     lines, 430,000 pieces) the truth takes 14 to 18 s and those draws
     29 to 37 s, and the scene with its truth, its files, two scans and
     their labels reaches 1,658 to 1,689 MB (three runs) on the 128
     depth cells that a volume may have at the most, which a test holds
     under 2,048 MB. A run takes the scans of a scene that are in focus
     first, by their numbers, and has the scene let go of what it keeps
     for beams before each of the others (``Scene.forget_beams``, a new
     method): before it did, the labels of a scan out of focus were made
     beside what the scene kept for the beam of the preset, 348 MB at
     that pattern, and the same reached 1,956 to 1,981 MB (ten runs, and
     1,960 to 1,967 MB in three more), and 1,916 to 1,935 MB on the
     standard axis of 64 cells. The order changes no byte of a file,
     which a test holds. The closing step reads every truth file for its
     digest: 0.34 s a scene of 3 mm on about 300 A-scans and 1.2 s for
     one of 6 mm on 500. A tube along the beam is counted by whole
     sample lines (a lumen of 6 um as 0.88 to 1.33 of its volume on
     lines 2.5 um apart), while the lumen of a bed is the volume of the
     union of its tubes within 1 %; a sum of ``lumen`` over the voxels
     of a bed is not the volume of that bed, because the wider vessel
     has a voxel; and the faults of depth of a network are shown and
     counted, not mended. The vessels through each other are counted on
     the graph of the network before the truth is drawn, in 0.4 to 0.5 s
     at 3 mm and 2.0 s at the largest pattern, and no peak moves.
     ``docs/model.md``, sections 13.7, 13.11 and 13.12, has the limits
     with their sizes and every cost
   - **Tests.** 29 tests of the rule on planted tubes
     (``tests/test_octa_tubes.py``), 38 of the truth of a scene
     (``tests/test_octa_truth.py``), 49 more of the data set
     (``tests/test_octa_dataset.py``, 211 now), one of the scene, one of
     what the truth and the measures of the capillary beds count alike
     and one of packaging: the truth in depth adds no requirement, no
     console script and no data file. Stored digests hold the arrays of
     one planted set of tubes and of the truth of a stand-in network, on
     three Python versions with two versions of numpy on one machine.
     The suite has 4563 tests with them, 1919 of them of the instrument
     and its measures; eight tests run a scene, its truth in depth, its
     scans or its labels in a process of their own, and the largest of
     those processes, a scene at the bound of a data set with its truth
     on the most depth cells, reaches 1.66 to 1.69 GB; and tests hold
     the 163 names that the thirteen modules of the instrument give to
     others

 - The truth in depth meets the capillary beds: a data set of eyes that
   ``octa_dataset`` grows holds the truth in depth of every scene, and
   that truth was measured once on eight eyes of the package. Nothing is
   fitted, calibrated or compared by this, and no fault of depth is
   mended

   - **A data set of grown eyes holds the truth in depth.** A run
     without ``--networks`` grows its eye, has the capillary model build
     the network of every scene and writes what the entry above
     describes for networks that are given: the four files of the
     network, its truth volume, the cells of the instrument, the row of
     the scene with its crossings and, for every scan, what that scan
     could show. The test that makes a run with the growth engine and
     the capillary model, one eye on a coarse plexus in a field of 1 mm,
     holds what such a data set has in depth: the files of its scene,
     the truth volume drawn again from the files of its network, the
     numbers of its row and the lines of code of its README. No second
     eye is grown for that. An eye that is grown is scanned without a
     solved flow, as before, and a truth volume holds no speed
   - **The truth reads a network of the format in force.** The exchange
     format has twelve roles (the entry of the beds below), and the
     truth reads a role through the tables of the format alone: a drawn
     vessel of the truth is a piece whose role is in
     ``interchange.TREE_ROLES``, a kept segment of the node table or a
     stem, and no code of the truth finds a role by its number or by its
     name. The data dictionary of a data set describes the two tables
     and the description of a network in the words of that format: the
     column ``pathway``, which a piece of the roles 1 to 6 may lack;
     ``bed``, ``tree_node`` and ``tree_segment``, because a short tie
     carries the label of its bed and a stem ends at a tip of its own;
     and the keys ``anat`` and ``flow``, which hold the caliber traits
     of the eye and a note on the flow. The stand-in eye in depth of the
     tests gives its capillaries the roles that the format has for them.
     No stored digest of a truth moved. A test holds that a stem is a
     drawn vessel of the truth as a kept segment is, on a network of the
     tests whose drawn vessels are stems, in each of the three places
     where the truth asks the role of a piece: the two pieces and the
     order of a crossing, the voxels of the drawn vessels by layer, and
     a capillary inside the lumen of a drawn vessel. The networks of the
     other tests draw every artery and vein with the first of the two
     roles, so that a truth which took a stem for no drawn vessel passed
     them all; the test of the run that grows its eye, whose network has
     both roles, now counts the voxels of the drawn vessels again from
     the roles of the files
   - **Three sentences of a README, made true of eyes that are grown.**
     The section on the truth said that a truth volume has nothing of
     the nerve head. A network of the package has the vessels of the
     nerve head, as tubes like any others, and the truth draws them
     where they lie, through each other in places: the section says that
     the truth is no model of the nerve head and that a label about the
     disc is not to be used as the truth of an eye there. It said that
     the row of bed 1 of its table of beds by layers holds every drawn
     artery and vein with the superficial capillaries: every row holds
     the capillaries, the arterioles and the venules that carry the
     label of its bed, and the row of bed 1 every drawn artery and vein
     as well, which the test of a grown eye holds of its network. And
     where the section counts the crossings at which two lumens lie
     through each other, it says what that count is: of the two lumens
     at the crossing point, along depth (``crossings_lumens_overlap``
     and ``gap_um``, whose meanings in the data dictionary say the same,
     and the docstring of ``truth.crossings``). Lumens that lie through
     each other beside a crossing point are not counted there, which a
     test holds on a vein that sinks steeply under an artery; the lumen
     that an artery and a vein both hold is counted wherever it lies. Of
     the files of a data set the README and the data dictionary change
     in these sentences, and no number
   - **Measured once on eyes of the package.** One run of the command
     without networks wrote eight scenes of the eyes 2001 to 2008 on one
     machine: 3 mm at the fovea of two eyes, on the nerve head of one
     and temporal of the fovea of one with ``plex_3mm``, and 6 mm at the
     fovea of two eyes with ``plex_6mm`` and of two with
     ``angiovue_6mm_hd``; 33 scans as the randomiser draws them, 15 of
     which moved and 5 of which hold a blink; six of the eyes written as
     left eyes. The lines of code of every README ran as they are
     written. A computation that asks every sample line point by point,
     and uses nothing of the code of the truth, met the files to the
     unit in 2,880 of 2,880 voxels. A scene with one scan is 12 to 20 MB
     at 3 mm and 44 to 55 MB at 6 mm, of which the network is the
     largest part, and the process of the command for a scene with its
     four or five scans peaked at 638 to 869 MB at 3 mm and at 1,171 to
     1,506 MB at 6 mm. The depth axis of 64 cells held every lumen of
     the 24 fields away from the nerve head that were drawn of these
     eyes, and no lumen rose above the inner limiting membrane; the
     eight fields of 3 mm on a nerve head need 96 or 112 cells. Of the
     566 crossings that the networks of the 32 fields list, 521 show the
     order that the eye planned and 45 the other, 37 of these on the
     nerve head. ``docs/model.md`` has the numbers (sections 10, 13.7,
     13.11 and 13.12), each as what it is: one run, eight eyes, one
     machine. Until then every number of a truth volume was of a network
     that stood in for an eye, as the entry above says, and the numbers
     of stand-ins that the tests hold stay beside the new ones, each
     named as what it is
   - **Known from it, counted and not mended.** The truth is no model of
     the nerve head: in fields of 3 mm on the nerve heads of the eight
     eyes 1.3 to 5.6 % of the voxels with lumen name an artery and a
     vein, and the lumens reach 433 to 510 um below the inner limiting
     membrane. In the temporal field of eye 2001 the lower wall of a
     drawn artery lies up to 3.55 um below the surface of the pigment
     epithelium of the layer model, in 94 voxels, where it passes under
     a vein in a thin retina; no other field that was drawn has lumen
     there, and no depth of a vessel is changed for it. In the six
     scenes at the fovea 14.5 to 22.6 % of the lumen of the bed of the
     nerve fibre layer lies below that layer. ``shown`` laid on the
     truth as a mask takes the lower part of every wide vessel, because
     an A-scan sees the first looks of blood and no more: of the voxels
     of the hard label a scan that did not move could not have shown 0.8
     to 13.6 % at the fovea, a third in the temporal field and half on
     the nerve head. A field of 6 mm on the nerve head of the eye whose
     lumens reach deepest (2006, 112 depth cells) took 1,823 MB on 500
     A-scans a side and 1,892 MB on 512, with one scan: the bound of 2
     GB is held by a test on a stand-in and was measured on these eight
     eyes, and an eye that needs more depth cells was not measured. Two
     presets of one field of one eye have other centres, because the
     fixation offset of a scene is drawn with the number of its preset:
     each has a network and a truth of its own. Not shown by any of
     this: what holds of another eye, or on a second machine. Nothing
     was held against a real volume
   - **The README of a data set, read by its lines alone.** The lines of
     code of the section on the truth stand in the order of what they
     need. Those that need no scan come first, the digest of the truth
     file among them, and with them new lines that read the crossings of
     a scene and what the volume holds in the A-scan of each: the lines
     stop with an ``IndexError`` only at the line that picks a scan that
     did not move, so a data set in which every scan moved checks its
     truth by its README as any other does. Where a scan of the data set
     moved, the section has two blocks of lines more, each with what it
     gives in words: lines of numpy and pandas that read where the
     A-scans of the first scan that moved read (``shift_px``), and lines
     that draw the truth as that scan read it with the package, from the
     four files of the network of its scene, with the arrays of the file
     of a left eye turned back with ``truth.flipped`` and what is drawn
     turned with it; they stop with the ``ValueError`` of
     ``truth.volume`` where the shifts reach beyond what the network
     holds beside the field, and the section says so. A data set in
     which no scan moved has neither block. The section gives the depth
     cells of the scenes that leave the standard axis and names no
     others where there are none, says of a data set of one scan that
     its one scan moved, says that ``shown`` laid on the truth as a mask
     takes the lower part of every wide vessel, because an A-scan sees
     no more looks of blood than ``looks_max`` of its preset, and gives
     the size of the largest array of a scene when it is unpacked, from
     its rows. A test runs every line as it is written, for a scan of a
     left eye and for one of a right eye, on data sets that the tests
     wrote before: no eye is grown for it. Of the files of a data set
     the README changes in these sentences and lines; no row, no array
     and no entry of the data dictionary does
   - **Documents.** The documents say what holds of the package with the
     truth and the beds in it: that a data set of grown eyes holds the
     truth in depth, what was measured of it and within which limits,
     and, as before, that no preset is fitted, no rule of a label
     calibrated, no picture of an eye of the model measured or held
     against a real one (which the entry above on the slab rule of the
     PLEX Elite presets brings up) and nothing seen by a panel; that the
     truth
     shows and counts the faults of depth and mends none; and that a
     truth volume is no picture of a device and no signal. Section 10 of
     ``docs/model.md`` names the lumen below the pigment epithelium and
     the nerve head among the known differences from real eyes. Three
     sentences that named ``--keep-networks``, which is gone, say what
     the command does. The counts that the documents state of the code
     were taken again from the tree, and ``tests/test_documents.py``
     holds those that it reads
   - **Tests.** 4566 tests, 1922 of them of the instrument and its
     measures (213 in ``tests/test_octa_dataset.py``, 39 in
     ``tests/test_octa_truth.py``). As the three processes of the entry
     below the 4564 tests that the suite had before the last two took 27
     minutes and 1,398 MB (the instrument and its measures), 11 minutes
     and 1,621 MB (the other tests of ``vnv``) and 25 minutes and 1,620
     MB (all others), in one run on four cores that other jobs shared.
     With nothing in the data directory 143 tests are skipped and the
     others pass; as one process, which is how the build on GitHub runs
     them, those 4564 tests held 2.4 GB at the peak in one run, in 44
     minutes

 - The capillary beds meet the OCTA instrument: ``octa_dataset`` grows
   the eyes of the scenes for which it is given no networks, and the
   instrument reads the exchange format as the beds write it. Nothing
   is fitted, calibrated or compared by this

   - **A run without networks grows its eyes.** The eye of a number is
     the eye of that seed: the growth engine grows it, its plan is made
     once, and the capillary model builds the field of every scene,
     whose side is the field of the preset and whose centre holds the
     fixation offset of the scene. ``write_dataset`` and ``scene_of``
     do the same without ``networks``. The option ``--networks`` stays.
     ``scene.legacy_network`` and the stand-in networks of the tests
     stay until the tests that read cached test networks have been
     measured again on networks of the package. A network that
     the command keeps (``--keep-networks``) says how its eye was made:
     the node table that the generator is handed carries its
     provenance. Of the files of a data set that changes the
     description of a kept network alone
   - **An eye that is grown is scanned without a solved flow.** The
     solve of the capillary model is a diagnostic of a build, and no
     picture, label or data set is made with its speeds: ``octa_dataset
     --flow`` without ``--networks``, and ``write_dataset`` and
     ``scene_of`` with ``flow=True`` and without networks, are refused
     before an eye is grown, the command with a usage error. Networks
     that carry a solved flow can still be given, and with them
     ``--flow`` is what it was
   - **The parameters of an eye are asked before a run begins.** The
     sections ``plexus``, ``geometry``, ``layers`` and ``capillaries``
     of the params are asked of the ``parameters`` of their modules: a
     name that a model does not have is a usage error and leaves
     nothing behind. A value that only a build refuses, as a halo below
     0, ends the run with one sentence that names the eye or the scene,
     and so does a value of another kind than a model takes, as text
     where a number stands, which the growth engine and the vessel
     geometry do not ask of their parameters
   - **The descriptions that the instrument writes are those of the
     format.** The exchange format is that of the entry of the beds
     below: twelve roles, and in every description the caliber traits
     of the eye and whether the flow was solved, with a note. The
     phantoms of the bench (``vnv/octa_measures.py``) and the stand-in
     networks of the tests say both. A phantom is of an eye of average
     caliber and says that no flow was solved, because the speed of its
     vessels is given (``PHANTOM_FLOW_NOTE``). A scene reads the speed
     of every piece whatever its description says of a solve, and its
     note counts the pieces without one. No flow weight, picture, label
     or stored digest of the instrument changes, no network of the
     generator, and no eye
   - **What is rendered, and what follows from it.** One test makes a
     run with the growth engine and the capillary model of the package:
     one eye on a coarse plexus, one scan of ``plex_3mm`` on a pattern
     of 100 A-scans over 1 mm. It holds that the network is one of the
     format, of that eye and in the field of the scene, that every slab
     has its picture and the scan its 59 labels, and what the data set
     says of where its eye comes from; it measures nothing else of a
     picture. No preset is fitted, no rule of a label is calibrated, no
     rendered picture has been seen by a panel, none was held against a
     target or a real picture until the one measurement of the entry
     above on the slab rule of the PLEX Elite presets, and nothing
     about realism follows
   - **Known, and left as built.** A piece of a network is to be at
     most 15 um long for the labels of the instrument, and the
     capillary model makes longer ones: 4,020 of the 122,240 pieces of
     a field of 3 mm at the fovea of one eye, up to 22.75 um in the
     plane and up to 45.9 um where a drawn vessel changes its depth.
     The instrument draws them as any other and counts them
     (``segments_over_15um``); which of the two splits a long piece is
     not settled. At a crossing of two wide vessels in a thin retina
     the vessel that passes below can leave the slabs of a preset whose
     cut follows the Zeiss rule, so that pictures and lumen labels show
     it with a gap, and the record counts lumen outside the slabs. A
     network with a solved flow has pieces without a speed, where a
     part of the beds reaches no vein in what is saved, and pieces at
     rest (283 and 1,400 in that field)
   - **What a data set says of itself.** The README of a data set of
     grown eyes says that the number of an eye is its seed, with which
     parameters the eyes and their networks were made, by which rule a
     network draws the arterioles and venules of its eye, and that the
     network of a scene is made about the centre that holds its
     fixation offset. It points to the documents of the package for
     what the model of the vessels is known to miss and for what its
     numbers rest on, and says of the numbers of the capillary beds
     what ``docs/model.md`` says of them and of test parts. Where it
     says that no vessel is dimmed for slow blood, it gives the first
     of the known misses, slabs that hold more vessel than real ones,
     as a finding on networks that stood in for those of a capillary
     model, which was not measured on the networks of the data set.
     Every README said of its 21 known misses that none was measured on
     a network of the capillary model of the package, until the entry
     above on the slab rule of the PLEX Elite presets, with which a
     README has 22 and says what was measured once on such networks.
     Every README counts the pieces
     of its scenes that are longer than 15 um, says of networks with a
     solved flow how many pieces have no speed and how many are at
     rest, says where the report of the capillary beds measured them,
     for a field away from the fovea, and says when two slabs of a
     preset that differ in their bottoms alone have one and the same
     picture. The data dictionary says that what a network says of its
     eye (``anat_<name>``, ``trait_<name>``) is in the units of the
     model that made the network, and names the modules that explain
     each name. Of the files of a data set these two documents change,
     and nothing else
   - **The evidence of a slab that is rendered.** The evidence of the
     slab ``retina`` of the two PLEX Elite presets was written before
     there was an acquisition and said that the slab was not rendered
     yet. The acquisition renders it, and ``dataset.json`` printed those
     words beside the pictures of the slab: they are gone from the three
     entries of each of the two presets. No number, form or digest of a
     preset changes
   - **Documents.** The block of Python with which ``README.rst`` shows
     a scan of the instrument uses ``plex_3mm``, a preset that carries
     no notice, and is run by a test as every block of the page is. The
     counts of tests that ``CLAUDE.md``, ``docs/model.md`` and
     ``docs/validation.md`` state, the total and file by file, are held
     against the suite by ``tests/test_documents.py``, as that of the
     README is, and the three commands with which the documents run the
     suite as three processes are collected as they are written: each
     runs the number of tests that is given for it, and together they
     run every test once. The documents say what holds of the package
     with the beds and the instrument in it: what ``octa_dataset`` does
     without networks; that one test renders one small field of an eye
     of the model (a second has since written the data set of a grown
     eye at the largest pattern that the command takes, for the memory
     of the run: the first entry above, on the labels of a scan), and
     that no picture of such an eye has been
     measured (which held until the measurement of the entry above on
     the slab rule of the PLEX Elite presets); what the first scenes of
     eyes of the model showed
     and is left as built; and what a data set of grown eyes says of
     itself, with the test that holds its sentences against
     ``docs/model.md`` and ``docs/validation.md``. What the documents
     of the beds say of the test parts of real label sets is said of
     the numbers of the beds, of which it is true; what the numbers of
     the instrument rest on stands where it stood. The terms of the
     hand tracings of Giarratano et al. 2020 are given as the article
     and the record of the data have them (the two licence files of
     the record were read on 5 December 2026). The seeds 9000 to 9023
     are kept for the fit and the calibration of the instrument, and no
     report, panel or check of the capillary model uses them
   - **Tests.** 4444 tests, 1801 of them of the instrument and its
     measures. On a machine where a process may take 2 GB they run as
     three processes, because the tests of the beds keep their fields
     for a whole session (the second names the two files of the measures
     of the instrument that it leaves out, because pytest runs a file
     that a command names whatever ``--ignore-glob`` says of it): the
     instrument and its measures (18 minutes, 1,483 MB), the other tests
     of ``vnv`` (10 minutes, 1,626 MB) and all others (21 minutes, 1,639
     MB), on four cores that other jobs shared; as one process the tests
     outside the instrument reached 2.8 GB. With nothing in the data
     directory 143 tests are skipped and the others pass. The far fields
     of ``vnv_capillary_report`` are built by a test under both rules
     for what a network draws
   - **The pin of a field, between machines.** The first build on
     GitHub's machines failed in three tests of the beds that the
     machine of the reference passes. The pin of the small field asked
     for its bytes wherever numpy computes its exponential, cosine and
     sine as on that machine; the geometry of an eye computes with the
     linear algebra of the machine as well, and with another of its
     kernels the node table has other last digits and the beds a few
     capillaries more or fewer. The pin now asks for its bytes only
     where the eye that is grown is also the pinned eye in every digit
     of its node table, and holds the field within tolerances
     everywhere else. Two tolerances are wider, each by what was
     measured: the length of a bed of the small field may move by 0.28
     mm whatever its size, and of its pieces with a partner three times
     the 15 of 38,910 of that build may have another lumen where numpy
     computes otherwise. No code of the package changed

 - A model of an OCT angiography (OCTA) instrument: device presets, the
   scene of a network, the chain of an acquisition, the labels of a
   shot, a command that writes scans with their labels as a data set,
   and the measures of a picture. It is under construction: no rule of a
   label is calibrated, and this entry brings no fitted preset and no
   reading of a picture beside a real one. The entries above have what
   came since: one preset fitted on scans of its device, one matched to
   published pictures, and the readings of both

   - **What is not there.** The fit of its six presets, the calibration of
     the labels, and a report that holds rendered pictures against real
     ones. Every number of these presets is therefore published, derived,
     assumed or a start value, as its entry in ``EVIDENCE`` says, and so
     is every number of the five rules by which labels imitate the
     graders of public label sets. The instrument takes a network in the
     exchange format of ``retina/interchange.py``. It was built and
     tested on networks made by hand and on test networks, which stood
     in for those of an eye; the capillary beds of the entry below make
     such a network of an eye, and the entry above says what
     ``octa_dataset`` does with them. Nothing here says how real a
     picture looks; the entries above do. No
     component and no model specification reads the new modules, no
     output of the model has changed, and the eye of seed 11 that the
     tests hold is the eye it was
   - **The measures of a picture** (``vnv/octa_measures.py``).
     ``measure_picture`` and ``measure_scan`` read an exported en face
     picture by one code for the export of a device and for a rendering:
     the plateau V of wide vessels, the vessel mask by one fixed rule
     with density, skeleton and the avascular zone, the widths, edges
     and grain of wide vessels, the brightness, width and beading of
     capillary ridges, texture, the relation of a deeper slab to the
     superficial one, and the lines that eye motion leaves.
     ``QUANTITIES`` names the 123 numbers of a scan: 118 of a
     superficial picture and 111 of a deeper slab. No function is told
     what kind of picture it reads, none opens a file, and the mask of
     the icon that an AngioVue stamps into its exports is chosen by
     whoever calls (``valid_mask``, which takes the name of a preset,
     refuses a name that it does not know and takes None for a picture
     of another device). What cannot be read is refused where it comes
     in, with a ``ValueError`` that names the argument: a picture that
     is no 2-D array, a size of a pixel that is not above 0, a mask of
     another shape, a scan without its superficial picture, a phantom
     without a vessel. ``spread``, ``near`` and ``rate_near`` are the
     one rule by which a rendered number is to be held against the real
     pictures of a set. With them: the measures of a vessel label, the
     plateau of wide vessels against their width, the lumen that a
     network has under a place of a rendering (``LumenLookup``), and a
     bench: phantoms of straight vessels as networks of the exchange
     format, the readings of four published bench and comparison
     studies, and their numbers with tolerances (``BENCH``, B1 to B8).
     The numbers are diagnostics; no score is made of them
   - **A capillary bed at equal length of line**
     (``vnv/octa_continuity.py``). How many closed cells a bed shows at
     a fixed share of the white of a picture is a switch on brightness:
     a picture whose capillaries are a little dimmer shows fewer lines
     at that cut. ``continuity(picture, pixel_um, valid,
     line_mm_per_mm2)`` follows the centre lines of everything line-like
     in a picture, whatever its brightness, and reads the picture at the
     cut that leaves a given length of line, 15 mm/mm2 unless another is
     asked for. ``QUANTITIES`` names its ten numbers: the white of the
     picture, the cut, the length of line at it, the share of the dark
     ground that lies in closed cells, the free ends per mm of line, the
     run along a strand that holds a random point of the visible line,
     the depth of a gap between two runs, the share of the largest
     connected piece, the level of the floor between the lines, and the
     beading along strands. ``parafovea`` is the region of a scan in
     which a bed is read, ``trace`` the line set at one cut and
     ``tracing_measures`` the measures of any drawing of lines, a hand
     tracing among them. As the measures of a picture they are not told
     what kind of picture they read and open no file; their doors refuse
     what they cannot read, pixels of more than 80 um among it and
     pixels so small that a filter would take memory without bound, and
     those of a drawing (``tracing_measures``, ``agreement``) what is no
     drawing: a grey picture, a size of a pixel that is not above 0, two
     drawings of two shapes; and they are diagnostics, of which no score
     is made and on which no number of the instrument is fitted
   - **Presets and surfaces** (``octa/presets.py``,
     ``octa/presets_noncommercial.py``, ``octa/surfaces.py``). A device,
     its scan pattern and its export software are a frozen record of 32
     fields, ``Preset``; ``PRESETS`` holds six (AngioVue, Triton and
     PLEX Elite at 3 and at 6 mm) and ``EVIDENCE`` says for every number
     of every preset where it comes from, in 488 entries: published,
     derived, fitted on real pictures or read from them, a start value
     from an experiment, or assumed. **No preset is fitted.** A preset
     has forms: rules of the chain between which the evidence has not
     decided, each a word or a number whose 0 means that the rule is
     off. They are the law of one look (``look_law``: log-normal, or the
     mean of ``speckle_pairs`` Weibull variates), the rule by which a
     lumen is given its looks (``looks_rule``), a speckle that is
     correlated along depth (``speckle_depth_um``), a weight of the tail
     that rises with the calibre of the vessel (``tail_by_calibre_um``)
     and a scale of the static noise that grows with the tissue
     (``scale_per_um`` of a noise zone). Every preset holds the forms
     with which its numbers were set; the other form of each is built
     and tested, and none is to be switched alone. ``preset(name,
     **changes)`` gives a preset with fields replaced and refuses, by
     the name of the entry, what a preset cannot hold, a second name
     among the changes too, and what is no name by its kind.
     ``digest(preset)`` is the SHA-256 of all fields of a preset, by
     which what was made for its pictures knows it again. ``looks_gain``
     and ``plateau_gain`` give the unit V of a picture (1.893 for
     ``angiovue_6mm_hd``, 1.479 for the two PLEX Elite presets)
     and ``overlap_b`` the overlap constant at a sampling
     step. ``rests_on_all_scans(name)`` gives the numbers of a preset
     that rest on all 39 scans of ROSE-1, its test folder among them,
     and ``NOT_CLAIMED`` holds 16 lines of what a preset must not be
     taken to claim, which whatever hands its pictures on prints. A
     preset may bring a number of the randomiser of its own
     (``RANDOMISER``, ``RANDOMISER_EVIDENCE``). ``Surfaces`` gives the
     depth of thirteen surfaces at any place, from the layer file of a
     network (``from_layer_grid``) or as constants (``flat``), and
     ``slab_bounds`` the top and the bottom of a slab by the rule of a
     preset. A preset holds no array and reads no file
   - **Three presets carry a notice of their own.** The numbers of
     ``angiovue_3mm``, ``triton_3mm`` and ``triton_6mm`` rest in part on
     pictures of two public data sets whose terms are for non-commercial
     use, OCTAGON and UT-FSOCTA. By a decision of the owner of the
     repository of 4 December 2026 these three presets, with their
     evidence and with what else rests on those pictures, are held in a
     module of their own, ``octa/presets_noncommercial.py``, whose first
     statement is a notice; the text file
     ``presets_noncommercial_notice.txt`` beside it holds the same words
     and is shipped with the package. ``presets.NONCOMMERCIAL`` names
     the three, ``presets.NOTICE`` has the words and
     ``presets.terms(name)`` gives them for a preset that carries them
     and None for the others. A data set in which one of the three
     rendered a scan holds the notice in its README and in
     ``dataset.json``, with the presets and the scans of each, and in
     ``meta.json`` of the harness folders of such a preset; the help of
     ``octa_dataset --presets`` marks the three with a star, and a run
     with one of them prints a line that names them and says where the
     notice stands. The package follows names: what is made of one of
     the three under another name is its maker's own to mark. No number
     of any preset changed with the move: the six digests are those of
     before, which a test holds. Outside that module and its text file
     no source of the package names one of the two sets, but for two
     lines of a list that hold no number, and among the tests the two
     files of the tests of the notice alone, of which one holds the
     numbers of the three presets a second time; and no file of the
     repository says the words of the notice a second time. Tests read
     the sources and the documents for both, a source as its letters and
     digits alone and by the string constants of its syntax tree, so
     that a name is found with an accent, with other hyphens and cut in
     two by quotes or by the end of a line. A number of a set that
     stands without its name is held by a reading of its own: outside
     the module and those two files of the tests, no line of a source,
     of a test or of a document holds a number of the three presets
     whose evidence names one of the two sets together with the name
     of its field, or, where its digits tell it from every other
     number of the instrument, with the name of its preset; what is
     beyond that reading the test lists, and review holds it. The
     scans of a preset that carries no notice draw nothing
     that was fitted on the two sets: the shape of the motion number of
     the randomiser, which had been fitted on one of them, is now 1.0
     and assumed, and the three presets bring the shape with which every
     scan was drawn before. So a scan that is drawn for one of them is
     the scan that it was, and one that is drawn for another preset has
     another motion than the same seed gave it before
   - **The raster** (``octa/raster.py``). ``occupancy`` draws the
     straight pieces of a network on a grid, with numpy alone: for every
     depth cell of 5 um the share of each pixel that lies over lumen,
     the same weighted by flow, and the looks of the lumen there, by the
     rule of the looks that it is given: one and one more for every 5 um
     of its height (``plus_one``, which every preset holds), or one for
     every 5 um and one at the least (``at_least_one``). ``coverage`` is
     the cover without depth by kind or bed, and ``lines`` and
     ``strokes`` are what the labels are made of. It is worked out for
     all pieces of a size at once, and its arithmetic is sums, products,
     quotients and square roots, which every processor rounds alike
   - **The scene** (``octa/scene.py``). ``build_scene`` makes, once for
     a network, its surfaces, a preset and a field, all of a picture
     that does not depend on a single scan: the A-scans, a fine grid of
     four fine pixels to an A-scan, depth cells that hold every lumen of
     the field, the slabs and the two noise zones of the preset at every
     A-scan, and the flow weight of every piece, ``1 - exp(-alpha t v /
     v_ref)`` with the speed of the red cells. ``check_network`` refuses
     by the name of the entry a network that the instrument cannot read,
     and a field that does not lie in its network with a border of 86 to
     161 um raises, where it would have given a picture of nothing
     without a word. A preset that cannot be laid out is refused by the
     name of the one field that is wrong (``check_preset`` is that
     refusal by itself), and a speed below 0 has no flow weight. A
     network that was made without a solve of its flow says so in its
     description and is rendered with the full signal of every vessel,
     which a note of the scene says. A scene keeps a copy of the
     description of its network that cannot be written to at any depth,
     so that the record of every shot says of the eye what the network
     said; it keeps only the pixels on which something lies and what was
     computed for the widths of two beams; and it carries for every
     piece the numbers of its two nodes, by which the labels find whole
     vessels. A role of the exchange format is read by what it is, never
     by its number or its name. ``legacy_network`` reads test networks
     of before the exchange format had a version, refuses a network of
     the format, which read as an old one would lose its roles and its
     strands and with them every label of a policy, and goes when the
     capillary model writes networks
   - **The settings of a scan** (``octa/randomise.py``). ``Acquisition``
     is a frozen record of fourteen settings; ``Acquisition()`` is the
     nominal scan and ``QUIET`` the scan that shows the noise-free
     signal. ``draw(preset, seed, amount, population, only, params)``
     gives the settings of the scan of a seed for training data: every
     random number is drawn before one is used, so a seed is the same
     scan at every amount and for both populations, only weaker or with
     fewer of its artifacts. Its 21 rates, spreads and ranges are
     ``PARAMS``, each with its evidence; ``parameters(params, preset)``
     gives the numbers with which the scans of a preset are drawn, what
     the preset brings in the place of the defaults and the entries of
     ``params`` in the place of both. ``STREAMS``, ``generator`` and
     ``checked_seed`` are the nine streams of random numbers of the
     whole instrument: a seed is a whole number from 0 up of any size,
     and 2^64 + 5 is a seed of its own
   - **The chain of an acquisition** (``octa/acquire.py``,
     ``octa/compose.py``, ``octa/motion.py``). ``acquire(scene, seed,
     acquisition, slabs)`` returns a ``Shot``: the exported picture of
     every slab, the same before the display curve in units of V, the
     noise-free signal, the picture before the removal of projections
     where a device removes them, and a record of what acted where. It
     takes every scan, the nominal scan of a device and every scan that
     the randomiser draws. Each step is a function that another can take
     the place of, in this order: the plan of the motion, which is drawn
     before a cell is read; the beam with its travel along the fast axis
     and the overlap law ``s = m / (B (1 - o) + o)`` in every depth
     cell; the reading at the A-scans, each at the place to which it is
     displaced; the first ``looks_max`` looks of blood that an A-scan
     sees, counted from the top; speckle as the largest of the looks of
     a cell, by the law of a look of the preset and from a generator of
     that cell; the projection of every slab, and a second one of the
     cells above a slab for the tail that the vessels above leave in it;
     the reflectance of the scan (signal strength, tilt, vignette, the
     shadows of floaters), which takes flow where it is low; dark lines
     and blinks; the mean of two volumes and a smoothing; the static
     noise of two depth zones that the slabs share, as the largest of K
     values of a family, K growing with the thickness of the zone (a
     zone that has no thickness at an A-scan, as the inner zone in a
     pit, gives its noise there only to a slab whose rule holds the rule
     of the zone, so the deep slab of a pit has the noise of the outer
     zone alone); the composition of a slab as the largest of its flow,
     its tail and its noise, with the removal of projections where a
     device has it; bright lines, which lift tissue and vessel towards
     free flow; and row offsets, local background, black and white, grey
     levels, resizing and JPEG. The movement of the eye is a plan
     (``motion.plan``, ``strips``): events that displace a few B-scans,
     with a bright line, a dark line or none, small raises of single
     B-scans, blinks, and strips of the merged picture of a device with
     two volumes. One convention holds for every displacement: an A-scan
     with the shift (sx, sy) reads the fine grid sx columns to the right
     of its place and sy rows above it (``motion.shifts``), and a shift
     is cut to the reach that the beam of the scan leaves it on the fine
     grid (``motion.reach_px``: 24 fine pixels in focus), which the
     record counts (``limited``). ``acquire`` checks what it is given,
     and the steps behind it trust their caller, but for what would give
     a wrong array without a word or take memory without bound: a filter
     with a sigma of more than 256 pixels, a speckle that is correlated
     over more than 500 um of depth, more than 1,000 floaters, and a
     scan with more events, strips or blinks than it has lines are
     refused by name. ``check_scan(preset, seed, acquisition, slabs)``
     is the door of ``acquire`` without a scene: it refuses what the
     chain would refuse of a preset and of the settings of a scan, in
     milliseconds and without a picture (with the six presets: with a
     speckle that is correlated in depth, ``speckle_depth_um`` above 0,
     which no preset has, the unit V is computed for every drawn scan,
     at about 0.6 to 0.7 s a scan), so that whoever makes many
     scans can ask it of each before the first is taken. A seed fixes
     every array, each random part from a generator of its own, so that
     a setting that switches one part off leaves the others as they
     were, and one slab asked for alone is the slab that it is with the
     others. On another export grid the maps before the display and of
     the noise-free signal are resized as the picture is and cut back to
     their range. The scans that the chain took before it had forms are
     the scans that it makes of the same settings now, which stored
     digests hold
   - **The labels of a shot** (``octa/labels.py``). ``labels(scene,
     shot, slabs, fine, policies)`` returns arrays on the grid of the
     exported picture, each drawn from the network and the record of the
     shot and never detected in the picture: the share of every pixel
     over lumen by slab, by kind of vessel and by bed, the calibre,
     centre lines thinned to one pixel, the avascular zone, where the
     scan left its marks (copies of the vessels above a slab before and
     after the removal, bright and dark lines, blinks, displaced and
     doubled A-scans, the reflectance), ``visible_<slab>`` and one label
     for every policy: 50 arrays for a preset of three slabs and 59 for
     a PLEX Elite preset. ``LABELS`` is their data dictionary. A label
     lies where the picture has what it marks: it follows the scan
     through displaced B-scans and strips by the shifts of the record.
     ``visible_<slab>`` **is the most that a scan can show**: the
     vessels whose expected ridge stands above the level that hides a
     vessel in this scan (the level that its static noise stays below in
     97.5 of 100 scans, not below one grey level above black over the
     display gain nor below 0.001 V, and what the removal of projections
     leaves of a tail), each as wide as its expected cross-section is at
     half height. It is never what a grader draws, who marks less. The
     labels that imitate a grader are the policies: a ``Policy`` is a
     frozen record of words and numbers that says which vessels the
     graders of one public label set mark and how they draw them, the
     code that draws reads the record and no function names a policy.
     ``POLICIES`` holds five (``policy_all``, ``policy_large``,
     ``policy_thick``, ``policy_thin``, ``policy_deep``), all tagged as
     start values, with ``POLICY_EVIDENCE``; ``CALIBRATIONS``, the
     calibrations of the large-vessel label that were run for pictures
     of this chain, is empty. Known limits: the bounds of a slab do not
     follow a displaced B-scan, in the labels as in the acquisition;
     lines, strokes and calibres are drawn as the first of two volumes
     read, and ``doubling_um`` says where the second read another place;
     the thinning can take the last pixel of a line that ends at a
     break; a policy that keeps or drops whole vessels draws a vessel
     through a dark line, the band of a blink or a shadow; the labels do
     not follow the bright lines of a scan or what the software of a
     device takes away after the composition; and five limits more,
     which ``docs/model.md``, section 13.7, states with their sizes: the
     ridge that the labels expect of a capillary is one number wherever
     it lies between the A-scans (0.93 to 1.19 of the ridge of the
     picture on ``angiovue_3mm``), a tail by the calibre is weighed
     after the smoothing where the chain weighs it before, the removal
     is an event of one scan (a deep label on about 0.4 % of the pixels
     of a deep picture that most scans do not show), under deep shadows
     of floaters part of ``visible`` is left, and the expected footprint
     is wider than a picture that is cut at the same level
   - **A command writes scans with their labels as a data set**
     (``octa_dataset``, ``octa/dataset.py``). ``octa_dataset OUT --eyes
     0-99 --presets angiovue_3mm,plex_3mm --fields fovea --networks
     DIR`` builds one scene for every eye, field of view and preset from
     the networks of ``DIR``, draws the scans of each with the
     randomiser and writes, for every scan, the picture of every slab,
     the picture before the removal of projections where there is one,
     one file with all labels and a row. The closing step (``--finish``,
     ``finish_dataset``) renders nothing and writes what the scans
     share: the tables, the data dictionary, folders in the layout of an
     evaluation harness with whole eyes on either side of its cut,
     ``dataset.json`` and, last, a README that is computed from the run.
     With the pictures and the labels a data set holds the network and
     the truth in depth of every scene, which the first entry of this
     list describes with its files, its tables and its part of the
     README. Several
     commands with eyes of their own may fill one directory, and a run
     that was stopped is taken up again. The seed of a scan depends on
     its eye, field, preset and number alone, so a scan does not depend
     on what else a command names. The centre of a scene lies off the
     centre of its field by a fixation offset, and half of the eyes are
     written as left eyes. The layout is format version 1
     (``dataset.FORMAT_VERSION``); ``TABLES``, ``PICTURES``,
     ``labels.LABELS``, ``truth.VOLUMES`` and ``other_files`` are the
     one source of its data dictionary, and a data set that they do not
     describe is refused and left without its README. The README says
     what the pictures are not, in the sentences of ``KNOWN_MISSES`` and
     of ``NOT_CLAIMED`` among others, which numbers behind the pictures
     have seen the test part of a label set, what each label rule rests
     on, which numbers of a preset and of the randomiser the params of
     the run replaced, the terms of every real set behind a number, and
     two things that follow from the run: that ``visible_<slab>`` is
     wider than what stands above the noise of a picture whose display
     subtracts, and that a label of whole vessels runs through dark
     lines, blinks and shadows, with the maps that mask them. The
     command reads the networks that it is given (``--networks``); what
     it does without them is in the entry above. What is
     wrong with an argument is a usage error before a table of a network
     is read or a file written, and so is what a run cannot be made
     with: a preset with more than 512 A-scans a side or a picture of
     more than 1,024 pixels, at which the scene, the scans and the labels
     of a stand-in field of 6 mm stay within 2 GB (1.7 to 1.9 GB at the
     bound before a scene had its truth in depth, 1.66 to 1.69 GB with
     it on the most depth cells, as the entry of the truth says, 2.1 GB
     with 640 A-scans); a preset or a drawn scan that the chain would
     refuse, asked of ``acquire.check_scan`` for every scan of the run;
     and networks that do not hold the scenes of the run, as far as the
     names of their files and their descriptions say (none or more than
     one for an eye and a field, the other kind than
     ``--legacy-networks`` says, a flow that is solved or not against
     ``--flow``). The directory is then as it was and takes the
     corrected command. A scene or a scan that runs out of memory all
     the same ends the command with one sentence that names the preset
     and its pattern
   - **A first check, a bench, and what was measured on the chain.** On
     a synthetic network of a capillary mesh and three wide vessels, as
     ``angiovue_3mm`` scans it with speckle and nothing else, the mean
     of four seeds has capillary ridges at 0.454 V, a beading of 0.168,
     a grain of wide vessels of 0.113 and widths of 18.3 and 63.6 um,
     each inside a window that a test holds; three test networks of
     capillary beds that are not part of the package pass the same check
     where they are cached (``octa_gate/`` in the cache directory). On
     phantoms the widening of a vessel by the reading of Mo et al. 2016
     is +6.9 um without speckle and +5.9 um with it (published +5.7),
     the channels of Su et al. 2016 read 0.71, 0.81, 0.92 and 0.95 of
     the widest without the smoothing of a preset (published 0.77, 0.84,
     0.93, 0.95), and a vessel whose red cells move at 0.1 mm/s gives
     0.54 of its full signal on an AngioVue. The mean of the background
     follows the signal strength of a scan along the line of Gao et al.
     2016, which is the rule of the chain read back. Not met: that the
     widening does not depend on the lumen (-0.14 um per um), the fall
     of the plateau with the sampling step (0.97 and 0.93 against 0.89
     and 0.84), the thin channels once a picture is smoothed, the
     widening by Otsu's threshold of Yao et al. 2021 as a PLEX Elite
     shows a picture (+2.2 um against +4.7), and the fall of the spread
     of the background against its mean with the signal strength (one
     number at every strength, where the published ones fall from 0.59
     to 0.31). Of the new steps: the static noise of a field without
     vessels has the mean, the spread and the share of black pixels of
     its law, within 0.5 %, on three presets; under a vessel of 60 um an
     empty deep slab of ``angiovue_3mm`` reads its tail weight in V
     before the removal of projections and that times the residue of the
     preset after it,
     the weight of the tail and its residue read back; and in a field
     of 6 mm of a test network the
     deep picture of ``angiovue_6mm_hd``, which removes nothing, reads
     0.63 V where the superficial one has a wide vessel.
     ``docs/validation.md``, section 7, has the tables. None of this
     says that a picture looks like the picture of a device
   - **Real pictures.** The numbers of the presets, of the randomiser
     and of the label rules that were fitted on, or read from, real
     exports and public labels carry the citation of their data set in
     their evidence, and a test holds that every entry that names a real
     set cites it. Those measured on all 39 scans of ROSE-1 (Ma et al.
     2021, doi:10.5281/zenodo.12775880), nine of which are its test
     folder, are marked as start values until they are measured again on
     its training folder, and so are four numbers of the label rules
     that rest on all pictures of their sets: until then a method that
     was trained on such pictures or labels has not left that test part
     unseen, and the README of every data set names the numbers of its
     run of which this holds. No picture of a real data set is in the
     repository, and three tests are safety nets for that: no file is a
     copy of a file of the cache directory, every file that is no Python
     source and no document is named in a list with what it holds,
     whatever its kind, and no source of the instrument holds a large
     array of numbers. The forms of a preset are named after what a raw
     volume of one research system shows of the law of a look; no number
     of a preset is a number of that volume. The registry entry of its
     record names the MIT License (DataCite, read on 5 December 2026)
   - **Documents.** ``docs/model.md``, section 13, describes the
     instrument as far as it is built, what it assumes and what a scan
     and its labels cost; ``docs/validation.md``, section 7, the
     measures, the bench and the tests, and its section 1 the real sets
     and their terms; ``README.rst`` has a section on licences
   - **Packaging.** The instrument adds one console script,
     ``octa_dataset``, one file that is no Python module, the text of
     the notice (``octa/presets_noncommercial_notice.txt``, in
     ``PACKAGE_DATA`` and in ``MANIFEST.in``), and no requirement.
     ``tests/test_packaging.py`` holds that the file is shipped beside
     its module and that the command is declared and starts, and fails
     for a file of the package that is no Python module and lies outside
     the data directories that it checks
   - **Tests.** 3163 tests when the instrument came in (1366 before),
     about 34 minutes on four cores that other jobs shared; 1792 of
     them are of the instrument
     and its measures and take 20 of those minutes. They run
     with numpy set to raise, as Vivarium sets it for a whole process.
     Eighteen read test networks from the cache directory and are
     skipped without them, and seven run a scene, its scans or its
     labels in a process of their own to hold time and memory, the
     largest pattern that a data set takes among them. What
     several test files share is in ``tests/octa_helpers.py`` and
     ``tests/octa_presets_noncommercial.py``, which are no test files,
     so that no test file of the instrument imports another. In one
     process a run of all those tests reached 2.0 GB where the real
     data are cached, in the label tests of
     ``tests/test_vnv_anatomy.py``; as two processes the tests of the
     instrument reached 1.4 GB and all others 1.8 GB. The
     numbers of the bench stand a second time in the tests, as those of
     the presets, of the randomiser and of the policies do, and tests
     hold the 128 names that the eleven modules give to others, type
     hints on every function of the instrument, that no call under
     ``src/`` leaves the law of a look to a default, and that no test
     file of the instrument loads another; these rules of the sources
     are run once more with a copy of the package outside the checkout,
     as an installed package lies. ``hemo.relative_viscosity`` gives its
     number for a lumen of many millimetres also where numpy is set to
     raise: an ``exp`` of the law is too small for a number there, which
     it now takes for 0 as the law does, and no value changes

 - The capillary beds of a field, and the depth of its vessels: on a
   finished eye the package builds the vessels of a square field in
   three dimensions, saves them in an exchange format and measures them

   - **What it does.** ``retina.capillaries.network(state, nodes,
     centre, side)`` builds the *network* of one square field of an
     eye: the arterioles and venules that the field draws of the node
     table, each at its depth, four capillary beds between them (of the
     nerve fibre layer, superficial, intermediate and deep) and the
     vessels that tie the beds to each other and to the trees, as
     nodes and straight pieces with lumens, kinds, bed labels and
     roles. ``retina.interchange.save`` writes it as four files. A
     field of 3 mm at the fovea of the default eye has 137,688 nodes
     and 144,819 pieces, 129,211 of them capillaries, takes 10 to 15
     seconds and fills 8.9 MB; one of 6 mm has 438,922 nodes and one
     of 12 mm 1,256,253 (58 s and 1.5 GB in a process of its own).
     A field is built on a finished eye only: one whose development is
     not complete, or was ended by the step limit of the engine, is
     refused, and ``capillaries.unfinished(state)`` says why
   - **What is not there.** A bed of the nerve fibre layer in sheets:
     the bed that is built is a first rule behind an interface, long
     parallel capillaries. A flow that is even: the solve forces the
     demand of the tissue through every arterial root, so its speeds
     and pressures are numbers of that treatment and not of an eye.
     Capillaries in the masks of ``vessel_dataset``. Nobody has
     judged a picture of these beds, and no panel has seen
     them. ``docs/model.md``, section 12.14, has the list, and its
     section 10 the known differences from real beds
   - **No output that the package had has changed.** The eye of a
     seed, its node table, its volume and a dataset are what they
     were: nothing that builds a bed draws from the generator of the
     engine, and a build reads a growth state and a node table without
     changing them. The two result files of a run of the shipped
     specification are the same bytes as before (the same SHA-256).
     The complete specification that Vivarium writes beside a run,
     ``model_specification.yaml``, lists two new sections and an empty
     list of fields and has 924 lines where it had 371
   - **A simulation writes the fields that its specification lists.**
     ``vessel_network_observer.capillary_fields`` is one flat list of
     numbers in threes, x and y of the centre of a field and its side
     in mm; it is empty in the shipped specification. For the k-th
     field, counted from 0, the observer writes
     ``capillaries_seed<seed>_field<k>_nodes.parquet``,
     ``_segments.parquet``, ``_layers.npz`` and ``.json``: once, when
     the simulation ends, of a finished eye only and without the blood
     (``flow``, ``speed`` and ``pressure`` are NaN). The sections
     ``retinal_vasculature.layers`` (77 parameters) and
     ``retinal_vasculature.capillaries`` (164) set how a field is
     built; the growth of the eye reads neither. A field that does not
     lie on the finely meshed part of the eye and a list that is not
     finite numbers in threes are refused at setup. A halo too small
     for a field beside the fovea, and parameters of the right form
     with which a rule of the beds says nothing, are found where the
     field is built and refused there, when the eye has been written.
     With one field of 3 mm the run of the default eye takes 35 s
     where it takes 21 without, and holds 0.65 GB at its peak where it
     holds 0.41; with one field of 12 mm it takes 83 s and 1.6 GB.
     Where fields are listed a seed can have 215
     digits, and 214 with eleven to a hundred fields, where it can
     have 228 without them and 219 with snapshots: the files of a
     field have the longest names
   - **The pattern** was built and measured with a generator outside
     the package, which the tests call the prototype, and was carried
     in rule for rule. Fed that generator's random numbers, the package
     builds its networks of three eyes (147,930, 137,179 and 132,259
     nodes) at every stage of the build and piece for piece, bit for
     bit where numpy computes as it did when they were made. The bed
     of a seed is the same on one machine and numerical library, in
     every field and every process. Another numerical environment
     that is handed the node table of the eye builds beds that differ
     in a few nodes of ten thousand: with numpy's AVX-512 code
     switched off a field of 140,000 nodes has 2 to 4 nodes more or
     fewer and 22 to 85 without a partner. One that grows the eye
     itself can grow a node table with a node more or fewer, and then
     a few nodes of a thousand have no partner (146 of 46,400 in one
     field that was measured). Beside the three eyes, the growth of a
     bed and a whole bed are run side by side with the generator's own
     functions on made-up tissue, 43 cases, bit for bit
   - **What is built about a field.** A field is built on its square,
     a margin of 0.4 mm that is saved with it and a halo of 1.5 mm
     beyond the margin that is built and not saved, so that the same
     place of an eye holds the same vessels in every field that saves
     it. That the halo is wide enough is measured and not proven:
     built with a halo of 0.6 mm, the fields of eight eyes differ as
     far as 1.08 mm from the edge of that smaller box, and the
     fields that were built with a halo of 2.0 mm save what the
     default saves, piece for piece
   - **What a field draws of the node table** has two rules
     (``retina/wiring.py``). ``drawn_table``, the default (``stems``
     1), keeps a segment whose lumen in an eye of average caliber is
     at least 23.5 um, the thinnest that a fundus photograph shows (15
     um within 0.8 mm of the fovea), and lets every thinner vessel
     that leaves a kept one end in a short stem, which hands its blood
     to the beds along its course. ``every_row`` (``stems`` 0) draws
     every row, which is what the pattern and its numbers were set on.
     Three numbers of the first rule are start values that have not
     been set on this pattern, and with it a field has fewer labelled
     vessels than graders label on angiograms
   - **The modules** of ``retina/``, each standing on those before it:
     ``tissue`` (randomness that is fixed in the tissue; see below),
     ``layers``, ``hemo``, ``interchange``, ``bed_params`` (the 164
     parameters of the beds, with ``parameters(params)``), ``beds``
     (the growth of one bed in a plane, from what it is told of the
     tissue: ``grow_bed`` and its steps), ``wiring`` (the plan of an
     eye: the drawn table, the terminals with their twigs, and a
     pathway for every terminal with the beds that it feeds or drains
     and its flow: ``eye_plan``), ``fields`` (what the beds read of an
     eye in one box: the drawn vessels in depth with their crossings
     and sleeves, and the length, the axis, the depth and the barriers
     of a bed: ``drawn``, ``BedFields``), ``nerve_fibre`` (the bed of
     the nerve fibre layer behind the interface through which it is
     exchanged: ``NerveFibreRequest``, ``NerveFibreBed``,
     ``radial_capillaries``), ``places`` (where the pathways meet the
     beds, the removal of what lies on no way from an artery to a
     vein, and the ties of bare terminals) and ``capillaries`` (one
     field: ``network``, ``check_field``, ``eye_layers``). None
     imports one that stands on it, which a test reads from their
     syntax trees, and ``plexus``, ``geometry``, ``network`` and
     ``dataset`` import none of them
   - **The blood of a field.** ``capillaries.network(..., flow=True)``
     solves the flow and the speed of every piece and the pressure of
     every node when the network stands; the network is the same with
     and without. The kept segments carry the flow and the pressure of
     their tree (62 mmHg at the arterial root, 18 at the venous); every
     other piece is solved by one ``hemo.solve``, in which an arterial
     root is given the demand of the tissue nearest to it and a venous
     root holds the pressure of its tree. Blood is kept at every node
     to 1e-7 of what passes through it (1e-5 at the ends of a piece
     shorter than 0.1 um). The flow is uneven, and the
     pressure that it needs at an arterial root can lie far above that
     of the tree: 124 mmHg at the highest root of the 3 mm field of
     the default eye, where the tree has 56 at most, and 586 mmHg with
     every row drawn. No picture, label or dataset is to be made with
     these speeds and pressures
   - **The engine interface** (``retina/plexus.py``).
     ``eye_anatomy(seed, params)`` gives the anatomy of the eye of a
     seed without its tissue and its vessels, in 0.7 ms: entry for entry
     and to the last bit what ``state["anat"]`` of the grown eye holds,
     which a test compares in twenty eyes of a coarse plexus.
     ``site_demand(state)`` gives what the tissue at every site asks of
     its vessels, in mm^2 of tissue supplied; the flow of a tree at a
     site is its sum over that site and the sites perfused through it.
     ``state["seed"]``, which the state held already, is a documented
     entry: with ``state["params"]`` it says which eye a state is. No
     eye changes: the eye of seed 11 that the tests hold is the eye it
     was
   - **Randomness that is fixed in the tissue** (``retina/tissue.py``).
     A random number of the beds is a hash of the eye, of a use and of
     whole numbers that name something in the tissue (a lattice cell at
     absolute coordinates, a tissue site, the number of a wave), folded
     with the finaliser of splitmix64. The module makes no generator.
     Nothing is therefore drawn from the generator of the engine, and
     two fields of one eye get the same numbers where they overlap. It
     has ``seed_key``, ``hash_u64``, ``hash01``, ``hash_normal`` and
     ``trait``; names that a hash made as the keys of further hashes
     (``rehash``, ``normal_of``), and the cell that names a place
     (``cell_names``); jittered lattices (``lattice``,
     ``square_lattice``) whose points come back from every box that
     holds them, to the last digit; and smooth noise, one or several in
     a stream (``waves``, ``noise``). ``STREAMS`` names the uses: 37,
     five of the layer model and 32 of the beds, under the numbers with
     which the pattern was built and measured. A stream that
     ``STREAMS`` does not have is refused unless ``any_stream=True``
     says that it is meant
   - **The layers of the retina** (``retina/layers.py``).
     ``Layers.of_seed(seed)`` gives the retina of one eye its depth, in
     two milliseconds and without growing the eye, and
     ``Layers.of_state(state)`` that of a growth state; ``Layers(seed,
     anat, engine_params, params)`` takes the three things that make an
     eye one by one and refuses an anatomy that is not that of the seed.
     A model has the thickness
     of six layers and the depth of ten surfaces at any place, a foveal
     pit that is as wide and as oval as the zone which the engine
     planned, the direction of the nerve fibres, the outline of the
     avascular zone of the capillaries, for each of four capillary beds
     where it is, how much of it is asked for and how deep it lies,
     what the growth of a bed reads of that (``inner_edge``, ``fall``,
     ``filled``, ``single_sheet``, ``blend``), and the depth at which a
     drawn vessel of a given caliber runs. An eye gets seventeen more
     traits, each a hash of its seed. The 77 parameters are
     ``LAYER_PARAMS``; the plateaus of the three grown beds are the
     lengths measured at 2 mm nasal of the fovea (26.9, 23.6 and 21.7
     mm per mm^2). The mean of forty eyes lies within
     3.7 um of the thickness measured in eyes under 30 years, in every
     sector of the two rings of the ETDRS grid and for each of the five
     inner layers (Najeeb et al. 2022; 1.5 um in the root mean square).
     In the central sector the model is thicker than the source: 85 um
     of inner retina against 73. From the external limiting membrane to
     Bruch's membrane it has 89.4, 81.7 and 77.2 um in the central
     sector and the two rings, where the source gives 89.2, 81.6 and
     77.4. The outline of the avascular zone has
     0.270 +/- 0.102 mm^2 in 300 eyes, where 350 real eyes have 0.278
     +/- 0.101 (Linderman et al. 2018), and 0.46 of the area of the zone
     that the engine plans, in the mean. The limits of the model are in
     ``docs/model.md``, section 12.2: among them that it has no edge
     and answers far outside the retina as well
   - **Blood** (``retina/hemo.py``). The viscosity of blood in a living
     microvessel by the in vivo law of Pries et al. (1994)
     (``relative_viscosity``), the conductance of a piece of vessel by
     Poiseuille's law (``conductance``), sums along a tree
     (``path_sum``) and the pressures of a network in which inflows and
     pressures are given, by one sparse direct solve (``solve``; 0.9 s
     for a mesh of 87,025 junctions). What blood cannot have (a lumen
     below 0, a haematocrit of 42 for 0.42) is refused by name. The
     solve of a field is its one reader: the flow of an eye is still
     tissue supplied
   - **The network of a field** (``retina/interchange.py``). The
     exchange format, version 1, of the three-dimensional vessels of one
     field of one eye: nodes and segments as parquet tables, the
     surfaces of the layers on a grid of 20 um and a description.
     ``save``, ``load`` and ``validate``: what breaks a rule is refused
     with a message that names the rule and the first row that breaks
     it, what is saved comes back bit for bit, and the same network
     gives the same bytes. A piece is in the files when its middle lies
     in field and margin, so a small field holds what a larger one holds
     there. A file that is missing or cannot be read is named, and
     nothing that a file holds is run. This version is not that of a
     dataset (``dataset.FORMAT_VERSION``). The format is fixed with the
     first release of the package that writes networks; until that
     release a change of it needs no new version number, and each
     change is listed in the unreleased part of the changelog. The OCTA
     instrument of the entry above takes its networks in this format
   - **Changes of the format** since it was first written down here,
     none with a new version number. The roles are twelve where they
     were thirteen, and are those of the beds as they are grown: a
     kept segment of the node table, a stem, an arteriole and a venule
     of a bed, an arteriole and a venule between beds, a collecting
     venule of the deep bed (with the label of that bed), a capillary
     of a bed, the terminal ring, an innermost capillary of a deeper
     bed, a radial capillary of the nerve fibre layer and a capillary
     between beds. A capillary is a piece of the roles 7 to 11 (9 to
     12 before), and the roles that can belong to a pathway are 1 to 6
     (1 to 8), of which a piece may belong to none. A node of a stem
     that lies inside a segment has no row of the node table
     (``tree_node`` -1). The anatomy of a description holds the traits
     of the eye under ``eye``, with ``caliber`` and ``vein_to_artery``
     as numbers above 0, and a description without them is refused. A
     description may say under ``drawn`` by which rule the drawn
     vessels were taken from the node table. Under ``flow`` a
     description says whether the flow was solved (``solved``) and has
     a ``note``; where the flow was solved it has ten further keys
     (``SOLVED_FLOW_KEYS``), every root of the solve seven
     (``ROOT_KEYS``) and what was not solved three
     (``UNSOLVED_KEYS``), and a description that says its flow was
     solved and lacks one of them is refused
   - **Measurements on a network** (``vnv/capillary_anatomy.py``).
     ``TARGETS`` lists 72 quantities with the value that each has in
     real eyes or that any network must have (24 name the source of
     their value, and ``kind`` says which of three kinds a value is) and
     the functions that measure it on a network: how much
     of each bed there is and how it is meshed, the beds about the fovea
     and in depth, the avascular zone, how the beds hang on the drawn
     vessels, flow, crossings, the capillary-free zone, the order of the
     capillaries of a bed, and what cannot be. A network is read by its
     roles or, as a reader who does not know them, by lumens and
     labels, and a function says which. They are diagnostics, and there
     is no sum of them. Two values were measured on the ROSE-O images
     and stand with the citation of the dataset. A place that a
     network does not hold, such as a window outside its field, is
     refused by name and not answered with 0
   - **A command measures the beds**: ``vnv_capillary_report``
     (``vnv/capillary_report.py``) grows eyes, builds fields of them
     under both rules and with their blood, measures every field, and
     writes what it found beside the value of each quantity, row by
     row, with pictures of two beds that are geometry and no images of
     an instrument. A row is read by itself: inside its tolerance, near
     it, outside, reported or not measured, with the number of single
     eyes outside. Nothing is added up and nothing is counted. On
     eight eyes (seeds 2001 to 2008, 75 minutes) the default rule
     draws fewer labelled vessels than graders label (2.71 mm per
     mm^2 where 4.4 were drawn), and the rows that read outside are,
     among others, the pathways per area, the closedness of the
     meshes, lumens that run through each other and the rows of the
     flow; ``docs/validation.md``, section 3.9, has every row. The
     command writes into ``vnv_capillary_report/`` unless it is told
     otherwise, and refuses before an eye is grown a field that does
     not lie on the fine mesh, a directory that cannot be written to
     and a directory that holds an earlier report, unless ``--resume``
     says to go on with it. A record that ``--resume`` reuses carries
     the SHA-256 of the source of the measuring modules and of the
     modules of ``retina/``: one of other code is built and measured
     again, and the run says so. The summary says where the version
     that it prints is not that of the code that ran
   - **Documents.** ``docs/model.md``, section 12, describes the beds
     rule by rule, what they were measured against and what is not
     there, and its section 10 the known differences from real beds;
     ``docs/validation.md``, section 3.9, the measurements and their
     results. ``README.rst`` has the lines that build, save and read a
     field, and a test runs them as they are written
   - **Tests.** 2634 tests when the beds came in (682 before the beds
     and their base), 48 minutes on four cores that other jobs share;
     with nothing in the
     data directory 124 of them were skipped and the others passed, in
     about 35 minutes. The reference of the beds (the modules of the
     prototype, three of its eyes, its networks and the records of its
     builds, 370 MB) is data and is not distributed: 104 tests read
     it, each file only after its bytes were held against a checksum in
     ``tests/reference/``. No test fails for want of AVX-512 or for
     another numpy: a test that asks for the bytes of a reference
     network is skipped outside the environment in which the reference
     was made. The reference can be made again from the thirteen
     source files of the generator, which are kept on a branch of the
     repository (``python -m reference.remake``, from ``tests``). The
     documents are held to the code: tests read the table of the
     parameters of the beds, the numbers of the layer model and the
     counts of the README and hold them against the dictionaries, the
     targets and the suite itself

 - A command writes eyes as a dataset for testing image-analysis
   algorithms: ``vessel_dataset``

   - **What it writes** (``retina/dataset.py``). ``vessel_dataset OUT
     --seeds 2001-2012`` grows one eye per seed and writes its graph as
     tables in mm and um (``nodes.csv``, ``segments.csv``), the outline
     of its planned avascular zone, the node table as the package writes
     it and, for each of four square fields of view (3 and 6 mm about
     the fovea, 4.5 mm about the optic disc, 12 mm of the posterior
     pole), eight images: vessels, arteries, veins, artery/vein labels,
     centrelines, lumen diameters, the planned avascular zone, and disc
     and cup. ``eyes.csv`` and ``windows.csv`` summarise eyes and
     fields. ``--fields`` chooses among the fields and ``--no-previews``
     leaves out the colour pictures. The directory must not exist yet or
     be empty, and what is wrong with the arguments is a usage error
     before an eye is grown: a directory that holds something (the
     refusal names it, a file that a file manager left as well), and one
     that cannot be made or written to, which the command finds out by
     putting a file into it first. A file that something else puts into
     the directory while the eyes are written does not stop the dataset:
     it is named in a note, where it would have left a run of hours
     without its README. An eye whose development the step limit of the
     engine ended (``max_steps``; only parameters reach that) is
     refused, because the engine calls it complete and a dataset says
     that its eyes are finished. ``write_dataset`` is the command from
     Python; it also takes parameters of the engine. Twelve eyes take
     109 s and 140 MB
   - **How a field is drawn.** By one rule, computed and not drawn with
     a graphics library. The lumen of a segment is all that lies within
     its radius of its axis. A pixel is vessel when the centres of at
     least 8 of its 4 x 4 sub-pixels lie in a lumen, or when it is a
     pixel of a centreline: the pixel of a node, or the one in which a
     segment crosses the middle of a column (of a row, if it runs more
     along y). The diameter image holds the widest lumen that touches a
     pixel. The images are computed from the node table at full
     precision, in a field about its centre at full precision. The
     tables hold numbers of 5 decimals (3 for the lumen diameters of the
     graph), the centre of a field in ``windows.csv`` among them, so the
     rule applied to the tables gives the images but for a few pixels:
     in eye 2009, 7 to 29 label pixels of a field, and the diameter of
     0.5 to 1.1 % of its vessel pixels by one unit. The tests compare
     what is drawn with the rule applied to one pixel after the other,
     on random vessels and on the files of a dataset
   - **What a dataset says of itself.** Its README is written from the
     run: every number in it (where the disc lies, how thin the thinnest
     vessels are, how many pixels of the planned zone a vessel enters)
     is computed from the tables. It says what the data are not: images
     of a device, a capillary bed, diseased eyes, the avascular zone of
     angiography, eyes that pass for real; and that the number of eyes
     is a choice. It claims no more than these limits leave: there is no
     image to segment, and the planned zone is given and cannot be found
     from the masks. It names the version of the package without the
     part that holds a commit in a build between releases, and only as
     far as it is the version of the code that ran: an installation in
     place records the version of the day it was made
     (``network.runs_as_installed``). And it says what makes the same
     files again: the same code and libraries on the same kind of
     processor. Twelve eyes were grown with three sets of instructions
     (AVX-512, AVX2, SSE4.2). What development leaves was the same to
     the last bit in all of them: tissue sites, trees and flows. The
     node table was not, because the numerical library computes some
     functions of the vessel geometry with other instructions: its
     coordinates and radii differed in their last digits in every eye,
     and in one (seed 4 of a coarse plexus) the path of a vein had a
     node more with AVX-512, and three nodes lay up to 0.1 um elsewhere.
     The data dictionary has one source in the code, and a dataset in
     which a table has a column or a directory a file that it does not
     describe, or the reverse, is refused and left without its README.
     The tests run the formulas and the lines of code of the README as
     they are written and read the codes, units and divisors of the
     dictionary from its sentences
   - **Against an example of twelve eyes that was made before the
     command.** Seeds 2001 to 2012 had been written with two scripts
     that are not in the package, and passed on. The command writes the
     same layout and, for those seeds, the same graph: ``nodes.csv``,
     ``segments.csv``, the outline of the zone and the native files are
     the same byte for byte, ``eyes.csv`` and ``windows.json`` value for
     value, and so are the geometry and the lengths of ``windows.csv``
     and every pixel of ``avascular_zone.png``. The images of the
     vessels are not the same, for two defects of the scripts.
     Centrelines lay half a pixel towards row 0 and column 0, because
     the line routine of the image library cuts coordinates off where
     the scripts took it to round: 46 % of the nodes of the graph lay in
     a centreline pixel of their type (all of them now) and 1.0 % in no
     vessel pixel of their type at all. And the lumen was drawn with the
     wide lines of the same library, whose width depends on their
     direction (a line of 5 sub-pixels is 3.5 wide at 45 degrees and 5.3
     at 75): of the pixels marked as lumen 4.0 % were less than half
     covered, some of them a quarter or less, and 3.8 % of the pixels
     that were at least half covered were not marked (seeds 2001 and
     2002). In the twelve eyes 8.9 % of the vessel pixels of
     ``vessels.png`` and 9.7 % of those of ``artery_vein_labels.png``
     differ (10.0 % of the latter in seeds 2001 and 2002: 3.1 % with the
     centrelines alone put right, the rest with the lumen), in all six
     images of vessels of every field, and in ``windows.csv`` the three
     area fractions (the vessel area 1.8 % smaller in the mean, from
     5.1 % smaller to 0.7 % larger) and the count of zone pixels that
     hold a vessel. A third defect is in ``disc_and_cup.png``: a cup
     whose circle reaches beyond the rim of the disc, as in 2.8 % of
     eyes, was drawn there with the value of the disc (232 pixels in the
     two fields of eye 2005 that show its disc; the other 46 files are
     the same). The PNG files are no longer written with the slow
     optimisation of the encoder, which made the masks a tenth smaller
     for a quarter of the run time, so their bytes differ also where
     their pixels do not. Both are format version 1; the README of a
     dataset of the command says how it differs from the example, which
     is known by its directory ``code/``
   - **The engine interface** (``retina/plexus.py``).
     ``avascular_zone_radius(state["anat"], theta)`` gives the outline
     of the planned avascular zone to code outside the engine, and
     ``state["anat"]["cup_center"]`` is a documented entry of the state.
     No eye changes: the state, the node table and the files of six eyes
     are the same to the last bit. One seed is now held by a test, on a
     coarse plexus and with the defaults: the outline in four
     directions, the landmarks, the tissue sites, the two trees and the
     forks and ends of the vessels exactly, the number of nodes to three
     and the length of the vessels to seven digits, which is as far as a
     node table is the same on every processor. A change that is not
     meant to alter the eyes is so seen to have altered them
   - **Tests.** 682 tests (575 before). Those of the dataset take
     half a minute, on eyes of a coarse plexus and on eyes made by hand

 - The terms of the ROSE datasets are written down

   - **Data use** (``README.rst``, ``CLAUDE.md``, ``docs/validation.md``
     section 1). The ROSE and ROSE-O datasets of OCT angiograms are
     released by their authors on request, for academic research use
     only. They may serve as a calibration target for simulated
     vascular data and as a test of methods that were trained on
     simulated images. No ROSE image or label goes into the
     repository, the package, a dataset made with the package or
     anything public; numbers measured on ROSE may be published with a
     citation of the dataset; network weights trained on ROSE are not
     distributed; commercial use needs the permission of the dataset's
     authors. ``.gitignore`` names the archives and their directories

 - Corrections to the model and to its validation: the end of
   development no longer cuts veins, the real eyes are measured as the
   networks are, and a command gives the same numbers on every machine

   - **The end of development** (``retina/plexus.py``). A venous vessel
     that still shared a plexus edge with an arterial vessel when
     development ended was cut back to capillary level with everything
     it drained. In about one default eye in a hundred (11 of 1,000
     seeds screened; seed 30086 is one) the edge lies on the nerve
     head, where a planned vessel cannot leave it: the eye lost 10 to
     48 % of its venous tree, in most cases a temporal arcade, and
     nothing said so. Now and then it is a thin vessel elsewhere, and
     the eye lost a twig (one of the 120 eyes of the calibration). Such
     a vessel now stays where it is. ``shared_edges_left`` in the state
     and in the description counts the edges (``shared_edges_cut`` is
     gone) and the simulation warns when it is not 0. Where the closing
     step moves a vein out of such an edge, the venous pressure of the
     state is the one of the rules of development again; it had been
     left as the resistance of that step made it. The vessels of every
     eye in which no vein had been cut are unchanged to the last digit,
     trees, flows and node table: the 30 eyes of the evaluation, the
     eyes of the figures and the eight eyes of the fourth panel among
     them. Of the state of such an eye only that venous pressure
     differs, and only where the step moved a vein: in one of the
     thirty (seed 103) and in none of the panel. In all else the engine
     is still the judged prototype in every number for such eyes (five
     comparison runs, no difference)
   - **Targets from the real labels** (``vnv/anatomy.py``). Four things
     were measured on the labels otherwise than on a network. A vessel
     that the artery/vein label leaves unassigned was counted as an
     artery and as a vein; it is now a vessel of the tree whose colour
     it joins, and half of each where the label does not say. The width
     of a labelled vessel was twice the distance transform, a lattice of
     values that never put a brush of exactly 6 or 10 px above the limit
     of its class; it is now the area of the stroke over its length, and
     where a circle or a station lies on more than one vessel (a branch
     that leaves its vessel along the curve, a junction) the width of
     the widest of them. A vessel was counted once for every run of a
     curve on it, and so twice where a pixel of background splits the
     run on a thin vein that is crossed at a shallow angle; runs on one
     pass of a vessel that are no more than 2 px apart are now one
     crossing. And the spacing of arteries and veins counted unassigned
     centreline as artery, at no distance from itself. Two dozen targets
     moved, by up to 0.6 tolerances: 11.2 arteries and 10.2 veins at the
     disc (11.7 and 11.0), 6.8 arteries wider than 52 um (6.3), widest
     artery and vein 118 +/- 16 and 154 +/- 18 um (122 +/- 23 and
     155 +/- 15), central equivalents 162 and 241 um (163 and 242),
     spacing 0.080 DFD (0.075), and no vessel wider than 40 um across
     the raphe in any real eye (one in one eye). The tests now draw
     unassigned vessels, vessels beside every class limit, twigs that
     leave a trunk at the circle and thin vessels that cross it at a
     shallow angle. What the reading still cannot tell is listed with
     it (``docs/validation.md``, section 3.1)
   - **The calibration of the caliber spread, read again**
     (``docs/validation.md``, section 3.7). The drawings of its two
     sets of 60 eyes were measured again with these corrections. The
     vessel area, on which ``eye_caliber_sd`` was calibrated, reads as
     it did: 0.95 and 0.97 times the spread of the real masks at 0.055,
     1.14 times in both sets at 0.07. The trunks read otherwise. The
     central arteriolar equivalent of the drawings differs 0.64 and
     0.65 times as much as that of the real labels and the venular one
     0.80 and 0.85 times, where the first reading had the venular
     trunks at 0.9 of the real spread and the arteriolar ones at 0.6;
     their ratio differs 1.00 and 1.10 times as much (0.92 and 1.10 by
     the first reading)
   - **One field of view** (``vnv/observation.py``). The field was the
     dataset's mask where that happened to be cached and its analytic
     form elsewhere, so the same command gave other last digits on
     another machine and the tests of the packaged references failed on
     a cache without field masks. The analytic field is the one
     default; the dataset's masks are used on request
     (``field="real"``). Both reference files were derived again under
     it and say so (``field_of_view``)
   - **Voids** (``vnv/structure.py``). The distance from tissue to the
     edge of the field did not see the straight cuts of the frame, so
     the largest bare patch of 12 of the 15 real eyes was the strip
     beside a cut. With the cuts as edges the real eyes have a largest
     void of 0.145 +/- 0.016 DFD (0.164 +/- 0.026) and a void
     heterogeneity of 2.80 +/- 0.12 (2.80 +/- 0.10; range 2.60 to
     2.98), and the model is outside that range in 1 of 30 eyes (7)
   - **The rim of the field** (``vnv/observation.py``). A vessel that
     is not let go before the rim was still cut at the round stop, so
     no drawing had a vessel in the orientation tab of the camera, where
     7 of the 15 masks have one. It is drawn as far as the field
     reaches. Of the eight drawings of the default report two gain a
     vessel there (26 and 34 working pixels) and six gain 0 to 2 pixels;
     with the rule as it was and the dataset's masks of the field, the
     package still draws the pictures of the fourth panel pixel for
     pixel
   - **Blind panels** (``vnv/panel.py``). The tool refuses two networks
     of one seed, with the same vessels or of the same growth (the flaw
     of the third panel) unless ``--same-eye-twice`` is given. One
     growth is known under any geometry, by its tissue sites and their
     flows or by the flow at the roots of its two trees, also from saved
     tables that do not name their seed; seeds are given for every
     specification and have no default (the old defaults were the seeds
     of the second panel); the key goes to ``blind_panel_key/``, away
     from the tiles, and records the seed and the model of every tile
     and the version of the package
   - **Report** (``vnv/report.py``). ``--seeds thirty`` evaluates the
     thirty seeds of ``docs/validation.md``, which were listed nowhere.
     The summary says how wide a draw of the caliber trait its eyes
     are: the default seeds 101 to 108 are a very wide one (1.5 times
     the spread of the model). Two tables of one name, a table without
     landmarks and an unknown frame are refused before an eye is grown
   - **Specifications** (``components/vasculature.py``). A seed that is
     not a whole number, an interval that is not one, a switch that is
     neither true nor false, a value of the engine of another kind than
     its default (a switch or a word for a number, a fraction for a
     count), a list of the wrong length, an empty
     ``geometry.couple_waves`` and a voxel block without voxels are
     refused at setup, with the name of the entry, instead of being
     rounded or failing during the run. A seed is the number that is
     written when it is written in digits, up to the 4,300 digits that
     Python converts between text and numbers; with a point or an
     exponent (``1e30``) a seed of 2^53 or more is refused, where
     the eye of the nearest floating-point number was grown, and so is a
     seed too long for the names of its result files (229 digits), where
     the run failed when it wrote them; ``geometry_interval`` 0 computes
     the geometry at the start and at the end only, which the validation
     commands now use when they grow eyes (``vnv_report`` takes a minute
     and a half for eight eyes, about two before); a geometry that fails
     before the first step ends the setup; ``retina.network.to_volume``
     refuses a block without voxels, and a table saved under another
     name names itself
   - **Where the model stands** (``docs/validation.md``). With the
     eight seeds of the report, 32 of 49 anatomical quantities within
     one tolerance of their target and 4 beyond two (32 and 4 with
     thirty seeds, the eight among them); the mean of all 31 image
     statistics inside the range of the real eyes, one of them only
     just: seeds 1 to 8 put two means outside it. A single simulated
     eye lies outside that range on 6.1 statistics with the eight seeds
     and on 3.6 with thirty; a real eye held out on 3.7. The two
     earlier states of the model were evaluated again in the same way
     (section 3.8)
   - **A difference that no scorecard shows** (``docs/model.md``,
     section 10; ``docs/validation.md``, section 3.6). The trunks that
     run nasally from the disc are a fifth to a quarter thinner than in
     the real labels: across a line 0.3 DFD nasal of the disc centre the
     widest artery is 73 um against 96 um and the widest vein 85 um
     against 113 um, in the node tables of the thirty eyes and in the
     labels of the 15 real eyes. No quantity of a scorecard is outside
     its tolerance or its range for it. The model is not changed
   - **Not changed.** Whether an edge of exactly 0.2 mm is cut into
     four or five pieces still hangs on the last binary digit of its
     length, so the number of nodes of an eye can differ by a few
     between numerical environments (by up to nine of some 60,000 in
     two eyes whose lengths were rounded otherwise in the last binary
     digit); a tolerance would have changed the tables of the judged
     engine. The documents say so and no longer quote the node count
     of a finished eye to the unit
   - **Tests.** 575 tests (472 before). The definitions of the image
     statistics and of the label measurements are pinned on pictures
     built by hand, so they hold without the downloaded data
   - **Documentation.** ``README.rst``, ``docs/model.md``,
     ``docs/validation.md`` and ``CLAUDE.md`` are corrected where they
     quoted these numbers: the headline counts name their seeds, ranges
     over eyes are given as the ranges of 30 seeds, the Python versions
     are those of the package metadata, and the judges of the panels
     are named as AI vision models wherever panels are described; the
     figures in ``docs/vnv/`` are drawn again

 - The spread of vessel calibers between eyes is calibrated on drawings:
   ``eye_caliber_sd`` is 0.055 (0.07 before)

   - **Why.** The caliber of an eye is one factor on every lumen
     diameter. Its spread between eyes had been set to the spread of
     trunk calibers between real eyes. The fourth blind panel and the
     scorecards then showed what the same factor does to the twigs at a
     labeller's visibility threshold: thin eyes were drawn sparse and
     wide eyes heavy. Two of the eight eyes of the panel were its
     sparsest tiles, and the vessel area of 30 drawings was 8.2 to
     14.1 % of the field, with 7 outside the 8.9 to 12.2 % of the 15
     real masks, and varied 1.4 times as much as between the masks
   - **What changed.** One default of ``retina/plexus.py``. With 0.055
     the vessel area differs between drawings of simulated eyes as it
     does between the real masks: 0.95 and 0.97 times as much in two
     sets of 60 eyes that are not the eyes of the scorecards (1.14 in
     both with 0.07). Of the drawings of 60 eyes by all 15 labellers,
     14 % lie
     outside the range of the masks (21 % with 0.07), where 2 of the 15
     real eyes lie outside the range of the other 14. The spreads of
     the other traits are unchanged. A seed is the same eye as before,
     tree, flows and landmarks, with every lumen diameter multiplied by
     one number; with ``eye_caliber_sd`` 0.07 it is exactly the eye
     that the fourth panel saw (since the first entry above also with the
     numbers that it names)
   - **What it costs and what remains.** Trunk calibers now differ less
     between eyes than real ones do: read on drawings as labels were
     read then (the entry above corrects the reading and these
     numbers), the venular equivalent 0.9 times and the arteriolar 0.6
     times as much as between the real labels (1.05 and 0.77 before).
     One factor on every diameter cannot give the real spread of vessel
     area and of trunk calibers at once. Sparse and heavy drawings are
     rarer, not gone: the 30 drawings cover 8.5 to 13.6 % of the field,
     5 of them outside the real range, and the two sparse eyes of the
     panel, drawn again, cover 8.5 and 8.2 % (8.2 and 7.9 % before; the
     real minimum is 8.9 %). What a label shows of the tree (centreline
     density, junctions, loops) still varies 1.6 to 2.0 times as much
     as between real masks, which the spread of a trait does not mend
   - **Where the model stood** with the scorecards as they were then
     (the entry above corrects them), for seeds 101 to 108: 33 of 49
     anatomical quantities within one tolerance of their target and 4
     beyond two (32 and 3 with the spread of 0.07); all 31 image
     statistics inside the range of the real eyes in the mean of eight
     eyes, while a single simulated eye lay outside that range on 6.2
     of them (6.6), and on 3.8 in a sample of thirty (4.3), where a
     real eye held out lies outside on 3.7
   - **Not judged.** The fourth blind panel saw the eyes with the spread
     of 0.07. The calibrated spread has not been judged by a panel
   - **Tests.** The test of the caliber traits also holds that their
     spreads change nothing else about an eye. 472 tests, as before
   - **Documentation.** ``docs/model.md``, ``docs/validation.md``,
     ``README.rst`` and ``CLAUDE.md`` describe the calibrated model; the
     figures in ``docs/vnv/`` are drawn from it

 - The plexus model of the next entry is refined before its release:
   every eye has traits of its own, the nerve head has a cup and a plan
   of its own, and every photograph has its labeller

   - **Why.** The third blind panel named what gave the first version of
     the model away (``docs/validation.md``, section 4.7): one trunk
     across the optic disc and the same disc in every eye, arteries and
     veins as parallel rails, a nasal side of forking trees, and eyes
     that differed from each other less than real eyes do. This is the
     answer to that list, and the fourth panel judged it
   - **Growth** (``retina/plexus.py``, 124 parameters, 87 before). A seed
     now gives an eye a cup of its nerve head, beside which the central
     artery and vein surface, and a plan of 25 to 35 vessels on the
     nerve head that differs from eye to eye; which of them become
     trunks is decided by flow. An eye has traits of its own: how wide
     its vessels are, how wide its veins are for its arteries, the size
     and outline of its avascular zone, the demand of its macula and how
     far its trunks run as couples. The demand of the tissue is graded
     (the nerve head has one, and it falls towards the periphery and
     nasal of the disc), and a template of directions lets vessels run
     radially out of the disc and towards the fovea. The vessels of the
     nerve head carry flow from day 0
   - **Vessel geometry** (``retina/geometry.py``, 42 parameters, 29
     before). Calibers are multiplied by the two caliber traits of the
     eye; forks of comparable daughters are opened; the gap between an
     artery and a vein that run side by side varies along their course;
     on the nerve head every trunk is a course of its own from where
     its central vessel surfaces
   - **Engine interface.** ``state["anat"]`` and the ``attrs["anat"]`` of
     every node table gain ``cup_radius`` and ``eye``, the traits of the
     eye as plain numbers, which ``save_network`` writes to the
     description file. A parameter name that the engine does not have
     and a negative seed now raise ``ValueError`` in ``plexus.init_state``,
     ``geometry.vessel_nodes`` and ``network.generate`` too, not only in
     a model specification. New: ``plexus.parameters``,
     ``geometry.parameters`` and ``geometry.landmarks``
   - **Components.** The plexus front advances 0.2 mm per day (0.225
     before), so the time step of ``model_spec.yaml`` is one day and its
     end day 320 (8/9 day and day 280 before); the default eye is
     complete on day 233. ``RetinalVasculature`` computes the vessel
     geometry at setup, so ``radius`` is defined before the first step,
     and then every 30 steps (20 before);
     ``vessel_nodes(latest=True)`` returns the table that was computed
     last
   - **Model of the labeller** (``vnv/observation.py``). A network is
     drawn as the labeller of its frame drew: each of the 15 photographs
     has its own visibility threshold (19 to 27 um), brushes and
     raggedness, measured on its mask. Vessels are lost in the cup of the
     nerve head and let go before the rim of the field, as in the real
     masks; the green patch at a crossing has the shape of the overlap;
     the stroke of a wide vessel wanders about the vessel by a pixel.
     New: ``pooled_labeller_params`` and ``field_circle``
   - **Where the model stood** as the fourth panel judged it, with the
     caliber spread of 0.07 (the entry above has the numbers after the
     calibration). 32 of 49 anatomical quantities within one tolerance
     of their target and 3 beyond two (34 and 4 before); all 31 image
     statistics inside the range of the real eyes in the mean of eight
     eyes (30 before), while a single simulated eye lay outside that
     range on 6.6 of them and a real eye held out on 3.7. The spread of
     a quantity between simulated eyes was 0.87 of its spread between
     real eyes in the median (0.61 before). By the scorecards the
     refinement is not an improvement; what it bought is eyes that
     differ about as much as real eyes do and 0.7 points of realism
     over its base in the fourth panel
   - **The fourth blind panel.** Every simulated eye was shown once and
     all 15 real eyes were shown. Realism out of 10, black-and-white /
     artery-vein tiles: expert masks of real eyes 7.3 / 8.4, this model
     as it then was, with the caliber spread of 0.07, 5.8 / 5.7, the
     growth model of the second panel with the path model of the third
     5.6 / 6.0, level with it, and the first version of this model
     5.0 / 5.0. One of the 24 ratings of this model said
     "real" (one judge, one artery/vein tile): the first such rating in
     four panels and the only one among 258, not a sign that the eyes
     pass for real. 14 of 45 ratings of real masks said "simulated"
     (third panel: none), so the judges separated real from simulated
     less well than before, in part because the repeated trees of the
     third panel had helped them; one judge still separated all 33 tiles
     correctly. The judges were AI vision models, not clinicians
   - **What still gives it away**, most damaging first: the optic disc
     (trunks that meet in one point as a star of straight spokes, where
     real trunks form a knot beside a hollow cup); a vessel that seems
     to link the superior and the inferior system temporal to the fovea,
     new with this version; a sunburst of twigs round the macula;
     vessels drawn as strokes of constant width; eyes at the thin end of
     the caliber trait that are too sparse, new with this version; and
     arteries and veins as rails in some eyes. Nothing but the spread
     of the caliber trait (the entry above) was changed in response to
     the fourth panel
   - **Tests.** 472 tests (447 before)
   - **Documentation.** ``docs/model.md``, ``docs/validation.md``,
     ``README.rst`` and ``CLAUDE.md`` describe this version, with the
     calibration of the entry above

 - The particle model is replaced by a model of a capillary plexus that
   flow remodels into an arteriole tree and a venule tree

   - **Why.** A review of the model of v0.33.0
     (``docs/comprehensive_review.md``, 107 findings) found the texture of
     its images close to a retina and its anatomy wrong: trunks looped,
     arteries crossed arteries, a first-order vein ran through the macula
     and calibers were unrelated to the tissue a vessel fed. The 33-term
     score that the model was tuned against could not see any of this:
     on its 19 image terms a real eye scored 26.4 +/- 20.2 leave-one-out
     and the model's own seed 31.9. The review concluded that the growth
     core had to be replaced, not tuned further
   - **Where the old model is.** In the history of the repository. The
     last revision that holds it complete is commit ``091564c``, the state
     that the entry v0.33.0 below describes; every entry below this one
     is about that model
   - **The model** (``vivarium_eye_vessels.retina``, which does not need
     Vivarium). ``plexus.py``: the retina is a planar mesh of about 11,900
     tissue sites. A capillary plexus spreads over it from prescribed
     vessels on the optic nerve head and goes round the macula before it
     enters it. Each vascular system is a tree through the plexus in which
     a channel conducts the better the more flow it carries, so the flow
     sorts itself into trunks, branches and twigs. Arteries and veins
     avoid each other, run as couples next to the disc and keep to a
     watershed of their own temporal to the fovea. ``geometry.py``: which
     channels are vessels, calibers as a function of flow, junctions
     placed where wall tensions balance, paths as elastic rods.
     ``network.py``: ``generate(seed)``, vessel segments, voxel volumes
     (``to_volume``) and files. One seed is one eye of about 61,000 vessel
     nodes and 3.4 m of vessel, grown in about 7 s (``docs/model.md``)
   - **Not carried over.** The model has one layer of vessels. The
     intermediate and deep capillary plexus, the capillary bed as vessels
     and the Poiseuille flow solve of the old model have no counterpart
   - **Components.** ``vasculature.RetinalVasculature`` (two vessel
     elements per tissue site, one step of the engine per time step),
     ``vasculature.VesselNetworkObserver`` (the network as parquet with a
     JSON description, optionally a voxel volume and snapshots) and
     ``vessel_visualizer.VesselVisualizer`` (a window on the developing
     retina, which switches itself off where there is no display).
     ``model_spec.yaml`` is now the specification of this model: a time
     step of one day, 320 days, ``population_size`` 0. ``simulate run``
     of it works with and without a display and takes about 12 s
   - **Validation.** New in ``vivarium_eye_vessels.vnv``: a model of the
     camera and the labeller, which draws a network as an expert would
     have labelled it in the frame of an HRF photograph, artery/vein
     labels included (``observation.py``); an anatomy scorecard of 49
     quantities whose targets are measured on the HRF labels by the
     definition used on the network (``anatomy.py``); 31 image statistics
     with five negative controls that must fail (``structure.py``); and
     the measurements of the 15 real eyes as package data. The image
     scale is 5.2 um per pixel of an HRF photograph, a 60 degree field
     (the old harness assumed 45 degrees). There is no composite score any
     more. Realism is judged by blind panels, of which four were run;
     the two entries above say where the model stands. The judges of the
     panels were AI vision models, not clinicians
   - **Commands.** New: ``vnv_report`` (the two scorecards for several
     seeds) and ``vnv_blind_panel`` (``tiles`` writes shuffled tiles of
     real and simulated eyes and their answer key, ``score`` scores the
     ratings). ``vnv_contact_sheet`` and ``vnv_growth_gif`` draw the new
     model and take the model specification as an optional argument.
     Removed: ``vnv_compare``, ``vnv_calibrate`` and ``make_artifacts``
   - **Removed with the old model.** The components ``particles.py``,
     ``boundaries.py``, ``flow.py``, ``plexus.py``, ``visualizer.py`` and
     ``observers.py``; the specifications ``basic_particles.yaml``,
     ``particles_only.yaml``, ``path_freezer_demo.yaml``, ``splits.yaml``
     and ``branches/scenarios.yaml``; ``vnv/metrics.py``,
     ``vnv/compare.py`` and ``vnv/calibrate.py``, with the readers of the
     ROSE data; ``scripts/sweep/``; 23 test files;
     ``docs/realism_roadmap.md``, ``docs/poiseuille_flow.md``,
     ``docs/vnv/metrics.json`` and the figures ``comparison.png``,
     ``macula.png``, ``plexus.png`` and ``artery_vein.png``; and the
     template scaffolding that the simulation never used (``constants/``,
     ``data/``, ``tools/``, ``utilities.py``)
   - **Packaging.** ``python_requires`` is set (``>=3.11,<3.14``, from
     ``python_versions.json``); pillow and pyarrow are declared and
     loguru is no longer a direct requirement; the extras are ``test``,
     ``lint`` and ``dev`` (``cluster`` and ``data`` are gone), with black
     and isort pinned; the model specification and the JSON reference
     data are package data; the build asks for setuptools 64 and
     setuptools_scm 8 in ``pyproject.toml`` and gives version 0.0.0 where
     there is no git metadata
   - **CI.** ``build.yml`` runs the formatting checks and the tests on
     every supported Python and, in a second job, builds the wheel,
     installs it without extras and runs the documented ``simulate run``
     of the shipped specification. The steps that looked for upstream
     branches of other repositories are gone
   - **Tests.** 472 tests in 12 files replace the 132 of v0.33.0. They
     build the shipped specification as written, check the invariants of
     the two trees and need neither a display nor downloaded data
   - **Python.** 3.11 to 3.13, now enforced by the package metadata
     (v0.1.0 checked the interpreter in ``setup.py`` only, so its wheel
     carried no limit); all three are tested
   - **Documentation.** ``README.rst`` and ``CLAUDE.md`` are rewritten for
     this model; ``docs/model.md`` and ``docs/validation.md`` are new;
     ``docs/comprehensive_review.md`` ends with what became of each of
     its findings

**v0.33.0 - 09/08/26**

 - Artery/vein balance, from the labels of the same eyes

   - **Reference.** Hemelings et al. (2019) labeled every vessel pixel of
     the HRF images as artery or vein, crossings in a third class, and
     published the labels as supplementary material; the 15 healthy eyes'
     labels partition the HRF healthy masks pixel for pixel, so the
     artery/vein targets are read on the very eyes the fundus targets come
     from (``reference_data.fetch_hrf_av_labels``, downloaded on first use)
   - **Measurement.** ``metrics.artery_vein_statistics`` reads the two
     trees of a fundus-sized image, each drawn alone: the artery share of
     skeleton length (HRF 0.50 +/- 0.01), the artery share of the thick
     (> 6 px) skeleton (0.23 +/- 0.05), the raster AVR -- top-decile
     skeleton-pixel diameters within the AVR zone, artery over vein (0.86
     +/- 0.04) -- the share of vessel pixels where the trees cross (0.061
     +/- 0.025) and the median distance from one tree's skeleton to the
     other's (0.31 +/- 0.03 mm), plus each tree's coverage of the imaged
     region (0.97) as an unscored vital. Five new scored targets; the
     particle-level trunk ratio ``artery_vein_caliber_ratio`` is reported
     but no longer scored against the clinical 0.67. Block averaging thins
     every vessel by the same fraction of a pixel and compresses the
     caliber ratio toward one on both sources alike: under the harness
     conventions the healthy eyes read 0.86, and the model, built to the
     clinical 0.67 at the roots, read 0.70 -- the clinical figure was the
     wrong target for a raster measurement
   - **What the labels showed.** On the v0.32 spec seed the artery tree ran
     44% of the length (z -4), carried 1% of the thick skeleton against 23%
     (z -4; artery roots of 0.67 x 0.017 units are 5.8 px, below the thick
     threshold by construction, so no artery could ever read thick), crossed
     veins in 2% of vessel pixels against 6%, and reached 84% of the imaged
     region within 0.7 mm against the vein tree's 94% and the eyes' 97%
   - **Model.** Three spec knobs, no new mechanism. Artery roots at 0.8 of
     the vein roots (``particles.artery_caliber_ratio``, was the clinical
     0.67): the raster AVR the labels ask for. The vein root at 0.016 units
     (was 0.017): with wider arteries the pooled thick share would otherwise
     run to 9%. Cross-type repulsion at 0.1 (``frozen_repulsion.
     cross_type_factor``, was 0.25): the artery tree reaches tissue the
     vein tree already holds. The comb thresholds and the artery dive
     caliber follow the ratio as before
   - **Results.** Eight seeds, objective with the five new terms: v0.32's
     spec scores 109.5 (52.9 without them); the shipped spec 52.3
     (36/43/47/59/48/73/52/61; 53.0 in the selection sweep before the chord
     guard below), so the model matches the labels about as well as it
     matched everything else before. Artery length share 0.48 (HRF 0.50),
     artery thick share 0.21 (0.23), raster AVR 0.85 (0.86), paired
     perfusion 0.97 (0.94 before), arterial supply 0.98. Unmet:
     crossings 2.3% of vessel pixels against 6% -- cross-type repulsion at
     0 raised them only to 2.7% while packing the trees too closely
     (spacing 0.26 mm vs 0.31), so crossings need the trees at different
     depths, not more tolerance in the same plane; and the pooled thick
     share, 7% against 4%, the vein arcades still running too wide too
     far. The sweep: ratio 0.75 leaves arteries thin (AVR 0.76, thick
     share 7%), 0.85 makes them venous (0.91, 32%); root 0.015 starves the
     field (skeleton 3.0%); cross-type 0 / 0.1 / 0.25 at the shipped roots
     score 66 / 53 / 73
   - **Held-out gate** (seeds 11/202/909/4242): 4/4 colonize 100%,
     arterial supply 0.96/0.93/0.95/0.98, artery length share
     0.43/0.43/0.49/0.52, raster AVR 0.97/0.89/0.90/0.80, macular clear
     radius 0.77/0.81/0.60/0.59 mm. Spec seed: total 47.8 (v0.32's network
     scores 97.2 under this objective, 43.2 under its own), artery length
     share 0.49, artery thick share 0.12, raster AVR 0.81, paired perfusion
     0.99, superficial window 71 um / 9.3 mm/mm2, DVC 72 / 9.1, FAZ clear
     radius 0.24 mm; 63.9k frozen particles, 8-9 minutes a seed
   - **One more chord.** Two anastomosis chords per run had survived the
     previous round's fixes: the freezer's KD-tree snapshot is refreshed
     every ``freeze_interval`` (2) steps, so on the step between, a
     capillary the bed had just regressed and re-sprouted elsewhere was
     still listed frozen at its old position under the same index, and a
     tip fusing onto the stale entry pointed its join at the new sprout
     across the field. ``PathAnastomosis`` now joins only targets the live
     population still backs: frozen, of target caliber, within
     ``capture_radius`` of the tip. The spec seed's network, three chords
     of 1.7-2.8 units without the guard, has no edge over 0.09 units with it
   - The contact sheet stamps each seed's artery length share and raster
     AVR beside its macular clear radius, and ``vnv_compare`` writes
     ``docs/vnv/artery_vein.png``: the two trees in the fundus window, red
     and blue, beside an HRF eye's labels

**v0.32.0 - 09/08/26**

 - Capillary morphology from ROSE, and a chord-drawing bug

   - **A bug that drew chords.** The flow remodeler prunes low-shear
     terminal segments and recycles their particles. With capillaries
     outside its graph it could no longer see that a capillary tip had
     fused onto an arteriole terminal, pruned it, and left the joiner's
     ``anastomosis_id`` pointing at a slot the next new vessel took --
     drawn as a straight chord across the field, 69 of them up to 2.9
     units long on the spec seed, some through the FAZ. Join targets are
     never pruned now, and every recycle path (pruning, regression, FAZ
     withdrawal) clears joins that pointed at the recycled particle. A
     second source was the bed's own step: regression recycled dead-end
     capillaries and sprouting then read the same population snapshot,
     so a new sprout could take a just-recycled capillary as its wall
     (445 such parent links on one seed); the population is re-read
     between the two. The chords had been read as capillaries: with them
     gone the beds measure half the ROSE density (superficial 125 um /
     4.9 mm/mm2 against 78 / 9.3 at the v0.31 spacing), and the "deep bed
     cliff" of the previous round was in part the chords vanishing
   - **Measurement.** ``metrics.capillary_morphology``: junction density
     (clusters of skeleton pixels with three or more neighbours, per
     mm2), median segment length between junctions, and mean segment
     arc-to-chord tortuosity, outside the FAZ. From the ROSE-1 SVC labels
     43 +/- 21 junctions/mm2, 120 +/- 21 um, 1.137 +/- 0.037; from the
     DVC angiograms with the SVC label/image correction 40, 111 um, 1.213
     (the deep plexus bends more). Six new scored targets
   - **Model.** ``particles.capillary_noise_factor``: capillary sprouts
     steer with a multiple of the random kick, the knob for their meander
   - **Results.** With the chords gone the lattices had to be re-mapped:
     the 0.04 lattices of v0.31 read 125 um / 4.9 mm/mm2 superficially
     and 163 / 4.2 in the DVC slab, half the ROSE density; 0.02 lattices
     in the superficial and deep beds read, on eight seeds, 71 um / 9.5
     mm/mm2 / 37 junctions / 127 um segments / tortuosity 1.11
     superficially (ROSE 78 / 9.3 / 43 / 120 / 1.14) and 77 / 8.9 / 28 /
     145 / 1.12 in the DVC slab (74 / 9.4 / 40 / 111 / 1.21), with the
     FAZ clear radius at 0.24 mm (0.29). Eight-seed mean 52.9
     (44/65/42/30/43/49/69/82) under an objective with six new terms;
     paired perfusion 0.94, the cost of the denser bed to the artery
     tree. The steering-noise factor (2, 3, 5) did not move the segment
     tortuosity (1.07-1.10), so the deep plexus's bend (1.21) stays the
     one morphology target out of reach; the lattice spacing sets
     everything else. Runs take 15-20 minutes a seed at 60,000 particles
   - **Held-out gate** (seeds 11/202/909/4242): 4/4 colonize 100%,
     arterial supply 1.00/1.00/0.93/1.00, macular clear radius
     1.24/0.57/0.56/0.57 mm. Spec seed: total 43.2 (v0.31's 43.8 under the
     old objective; 97 with the six morphology terms before the chord fix),
     superficial window 65 um / 10.5 mm/mm2, DVC 69 / 9.5, FAZ clear radius
     0.30 mm, macular clear radius 0.76 mm, paired perfusion 0.97

**v0.31.0 - 09/07/26**

 - The deep plexuses as capillary beds, over the whole field

   - **Speed first.** A whole-field bed ran three hours a seed. Profiling
     put 78% of a step in FrozenRepulsion's per-tip pandas loop and most
     of the rest in the anastomosis matcher's; both are now vectorized
     over (tip, neighbor) pairs, the force cache is keyed by (time,
     population size) instead of a tuple of every particle id, and the
     PerfusionDemand and CapillaryBed KD-trees are built once per step.
     Mid-growth steps went from 11.8 s to 0.64 s (18x); a bed-off run
     reproduces v0.29 to the particle. PathExtinction still judges tips on
     their post-move forces, as before, so the calibrated dynamics are
     untouched
   - **Mechanism.** A diving vessel becomes a capillary when it reaches
     its plane (``plexus_layers.arrival_caliber``): from then on it obeys
     the bed's rules, so the intermediate and deep plexuses are capillary
     beds hung from vertical connectors rather than arteriole trees that
     happened to dive. The FlowRemodeler no longer prunes a terminal that
     feeds a bed (the connector is what the bed hangs from). The bed's
     lattice spacing and perfusion radius take one value per plexus layer
     -- the intermediate and deep beds are read together as OCTA's deep
     vascular complex, so each is spaced for half the projected density --
     and the bed covers the whole field (``region_radius`` 0, 400 sprouts
     a round). Artery tips dive at 0.67x the vein dive caliber
     (``type_scaled_dive``, the clinical AVR): with one absolute threshold
     more artery than vein tips qualified, and since a diver is now lost
     to its tree for good the artery tree bled tips into the deep beds
     (arterial supply 0.58 on the spec seed). The dive probability is
     halved (0.04 -> 0.02) for the same reason, and the bed keeps the free
     particle pool at twice the active tips ahead of the freezer and the
     splitter. The deep-plexus targets graduate from pending to scored
   - **What the deep bed taught.** Its density is set by loop closure,
     not the lattice: a bed fills far denser than its sites (a 0.04 unit,
     180 um lattice reads 84 um / 9.3 mm/mm2 superficially and 62 / 13.7
     in the DVC slab) because sprouts overshoot and anastomose, and it has
     a cliff -- at a deep spacing of 0.045 the sprouts cannot find the
     other tree before they regress and the bed collapses to 4 mm/mm2,
     whatever the regression grace (5 and 10 days were tried). The
     intermediate plexus, spaced sparse as the anatomy has it, sits below
     that cliff and stays nearly empty. And the arterial-supply figures of
     v0.29 and v0.30 leaned on something unphysical: 12,600 arteriole-
     class artery particles in the deep layers, the diving arterioles
     that built the old coarse deep network, were doing much of the
     coverage. With divers becoming capillaries the superficial artery
     tree covers alone; it grew (2,000 -> 2,900 superficial particles on
     the spec seed) and with a viable deep bed to hang from it covers
     0.99 of columns, but where the deep bed collapses it reads 0.90
   - **Measurement.** Junction statistics compared against fundus
     literature (branch angles, obtuse share, Murray exponents) are read
     over fundus-visible vessels only: at least half a pixel wide at
     fundus scale (``metrics.FUNDUS_VISIBLE_RADIUS_UNITS``, 9 um radius),
     the same rule the fundus raster draws by. The deep-plexus mechanism
     leaves more thin arteriole-class tips in the superficial layer (they
     used to dive and keep growing below), and their splits at the caliber
     floor make wide angles: the obtuse share read 0.215 over every
     superficial junction and 0.077 over the visible ones, against 0.086
     and 0.061 the round before. The visible-only reading is the one the
     literature targets describe
   - **Results.** Eight seeds (7/42/909/2024/123456/31/77/5150): mean
     39.9 (28/32/48/43/44/29/51/45) against 53.9 for v0.30, with two
     terms added that v0.30 could not score (the DVC, 4.2 of the 39.9).
     The superficial window reads 76-93 um and 8.8-10.6 mm/mm2 (ROSE 78 /
     9.3); the deep vascular complex 55-72 um and 11.5-15.4 mm/mm2 (74 /
     9.4), a little dense; the FAZ clear radius 0.11-0.27 mm (0.29), the
     ring of deep-fed capillaries sitting closer than the arterioles did;
     paired perfusion 0.91-0.99; the macular clear radius 0.51-0.93 mm
     (0.53 +/- 0.09), its maximum-statistic swings damped now that the
     macula's visible vessels sit in a full bed. Every term the previous
     round scored improved or held except the arcade radial alignment
     (0.80-0.90 against 0.81, more radial than HRF) and the fractal
     dimension (1.35-1.40 against 1.35). Runs take 10-14 minutes a seed
   - Held-out seeds 11/202/909/4242 all colonize 100% of the tissue
     (4/4) with arterial supply 0.99/0.98/0.91/0.97 (0.99/0.98/0.93/1.00
     in v0.30); macular clear radii 0.86/0.58/0.54/0.51 mm. Spec seed
     95.8 -> 43.8: superficial window 78 um / 10.6 mm/mm2, DVC 72 / 11.5
     (40 / 21 before), arterial supply 0.997, and 26,000 frozen particles
     where v0.30 had 45,000 -- the coarse deep network is gone and what
     replaced it is drawn at capillary weight

**v0.30.0 - 09/06/26**

 - The capillary bed: capillary-scale hypoxia, sprouting from vessel walls

   - **Why.** The model's finest vessels were 18 um wide and about 0.7 mm
     apart (the arteriole-scale demand lattice declares tissue within
     0.68 mm of a vessel perfused); a real superficial plexus has 8 um
     capillaries 60-80 um apart. That one coarse scale sat behind the
     voids in the contact sheet, the empty perifovea of the previous
     round, and the deep plexus's coarseness. The ROSE-1 labels measure
     it: intervessel distance 79 +/- 20 um and skeleton density 9.3 +/-
     2.4 mm/mm2 in the 3 x 3 mm macular window (outside the FAZ),
     against the model's 330-400 um and 2.1-2.3 mm/mm2
   - **Measurement.** ``metrics.capillary_statistics`` (twice the mean
     distance from a non-vessel pixel to the nearest skeleton pixel, and
     skeleton length per area, both outside the FAZ) on the ROSE-1 SVC
     expert labels (``reference_data.fetch_rose_labels``) and on the
     model's OCTA window, which now draws every segment at least a pixel
     wide because OCTA images flow, not caliber. Two new targets,
     ``octa_intervessel_um`` and ``octa_skeleton_mm_per_mm2``, derived by
     ``--derive-targets``. The labels omit some perifoveal capillaries, so
     the reference spacing reads a little wide and the density a little
     low; the model is measured without that omission
   - **Model.** ``CapillaryBed``: inside a disk around the fovea (2.7 mm,
     the OCTA window with margin), for each plexus layer, a 90 um lattice
     of tissue sites; a site with no frozen vessel of its layer within
     90 um is hypoxic. Every 5 steps up to 40 hypoxic sites behind the
     developmental front recruit a sprout from the nearest vessel wall of
     their layer within 225 um: an 8 um tip aimed at the site (angiogenic
     sprouting from a wall, not tip splitting). Capillary tips are pulled
     toward their layer's hypoxic sites, tolerate three times the
     extinction force, and freeze where no hypoxic site remains within
     180 um. Loops close through PathAnastomosis; dead-end sprouts carry
     no flow and are pruned. Hooks so the rest of the model treats them
     as capillaries: they never split (a Murray split would hand them
     wider daughters), never dive to another layer, feel FrozenRepulsion
     only within 90 um instead of 540 um, and neither set a tree's median
     shear nor adapt their caliber in the FlowRemodeler. Capillaries are
     told from arterioles by caliber alone, so they sit strictly below the
     remodeler's adaptation floor (a cutoff at the arteriole floor, 0.002,
     also dropped the thinned arterioles and shrank the baseline network
     by a third). An 8 um vessel is
     below half a pixel at fundus scale, so the HRF comparison does not
     see them except through what they do to the arterioles
   - **Coupling, learned the hard way.** With the bed in, the macula's arterioles thinned to
     a third (spec seed: 1361 -> 374 arteriole-scale particles within 2.7 mm of the fovea)
     and the fundus-visible macular clear radius grew to 1.0 mm, because the rest of the
     model treated capillaries as vessels like any other. Three more hooks say what a
     capillary is not: it does not perfuse a PerfusionDemand site (a capillary carries blood
     only when an arteriole feeds it, so the coarse lattice keeps recruiting arterioles into
     tissue the bed has reached; ``perfusion_demand.min_radius``), it does not fence out an
     arteriole tip (FrozenRepulsion ignores frozen capillaries for wider tips), and it does
     not count as crowding at a PathSplitter branch point, and a precapillary tip does not
     end in it (PathAnastomosis fuses only capillary tips onto capillaries). The bed is also
     kept out of the FlowRemodeler's solve (``flow_remodeler.capillary_radius``): confined
     to the macula it was a local sink that stole flow from every other branch -- arteriole
     pruning rose a quarter and on seed 7 an arcade curled around the macula and closed on
     itself, leaving a 1.75 mm void. The bed regresses its own dead ends instead (a stopped
     sprout that closed no loop unwinds after 2.5 days, tip first). Junction statistics
     compared against fundus references skip capillary sprouts, as a fundus does
     (``metrics.CAPILLARY_RADIUS_UNITS``). Two more couplings surfaced on the seed set: the
     arteriole trees' re-sprouting (the tip floor in PathSplitter and the wave's stall
     response) picked frozen capillaries as walls to sprout from, and the bed's churn
     through the shared particle pool made the splitter skip split rounds -- capillary walls
     are now excluded and the bed tops the pool up ahead of both consumers
   - **Results.** The bed meets the capillary-scale targets on every
     seed: intervessel distance 66-71 um (ROSE 79 +/- 20) and skeleton
     density 9.7-10.7 mm/mm2 (9.3 +/- 2.4) in the OCTA window, with a
     capillary ring on the FAZ edge (clear radius 0.14-0.31 mm, target
     0.29 +/- 0.07; the foveal exclusion radius returns to 0.065 now that
     capillaries, not arterioles, define the zone). Eight seeds
     (7/42/909/2024/123456/31/77/5150): mean 53.9 (97/50/25/28/96/34/58/
     45) under an objective with two new terms the previous round could
     not score. Every term but one sums to 29.3 against 27.9 before; the
     one is the fundus-scale macular clear radius, 22 points of the mean
     on its own. It is the largest vessel-free disk within 1.5 mm of the
     window center, a maximum statistic that a single displaced arteriole
     moves by half a millimeter: the same seed reads 0.64 mm under one
     rule for withdrawing capillary tips from the FAZ and 1.30 mm under
     the other, with the macula's own arterioles unchanged (357 within
     2.7 mm of the fovea against 346 before the bed). Its eight-seed mean
     is 0.59 mm for v0.29, 0.69 for a bed-off control, 0.73 and 0.85 for
     the two bed runs (HRF 0.53 +/- 0.09), so the bed may open the
     macula's visible voids a little; the seed set cannot say. Paired
     perfusion dips below 0.9 on two seeds (42: 0.885, 5150: 0.879); the
     FAZ clear radius averages 0.23 mm (target 0.29). With the bed
     switched off every seed reproduces the previous round exactly. A
     control settles what the differences are worth: the bed off and only
     the particle pool changed from 500 to 501 -- which displaces the
     random draws the arteriole tree makes and nothing else -- scores
     45.0 on the terms v0.29 scored 29.9 on (per seed 33/50/52/27/56/52/
     62/28 against 44/18/42/19/25/26/29/36), paired perfusion 0.88-0.99,
     macular clear radius up to 0.91 mm. The eight-seed mean moves by 15
     points and single seeds by 30 under a change with no physics in it,
     so differences of that size between rounds are noise, and so was
     some of v0.29's fit. The seed set is large enough to find a 30-point
     collapse mode (the twentieth pass did), not a 6-point shift.
     A whole-field bed (``region_radius`` 0) runs about three hours a
     seed against 25 minutes for the macular one and is the natural next
     step once the flow solve can carry it
   - Held-out seeds 11/202/909/4242 all colonize 100% of the tissue
     (4/4) with arterial supply 1.00/0.99/0.93/1.00 (0.99/1.00/1.00/0.99
     in v0.29); their macular clear radii read 0.93/0.77/0.63/0.80 mm
     (1.07/0.56/0.62/0.98 before)
   - **Seeing the plexuses as OCTA does.** ``docs/vnv/plexus.png`` gains
     a second row: the superficial plexus on the 3 x 3 mm foveal window
     beside a ROSE-1 SVC angiogram, and the intermediate and deep
     plexuses together (the deep vascular complex, as OCTA slabs them)
     beside a ROSE-1 DVC angiogram, each titled with its intervessel
     distance and skeleton density. The growth animation draws by caliber
     and layer: capillary sprouts and the deeper plexuses as faint
     hairlines, so the superficial tree and the FAZ ring are what you see
     rather than a scribble of everything at one weight
   - **Deep-plexus targets, pending.** The DVC has no capillary labels, so
     its angiograms are read through ``metrics.angiogram_vessels``, a
     local threshold tuned on the SVC to reproduce the expert labels'
     skeleton density (9.25 vs 9.30 mm/mm2, per-image correlation 0.65)
     and corrected for the spacing it reads short by the SVC label/image
     ratio. The deep vascular complex then measures 74 +/- 22 um and
     9.4 +/- 2.5 mm/mm2 -- the same capillary scale as the superficial
     plexus, a little denser. Recorded in ``calibrate.PENDING_TARGETS``
     and reported by ``--derive-targets`` and ``scoring_stats``, not yet
     scored: the model's deep slab reads 40 um and 21 mm/mm2 on the spec
     seed (two coarse layers plus the bed's sprouts in each, stacked),
     and a term that far off would swamp every sweep until the deep
     layers become capillary beds. A pairing bug in the ROSE reference
     (both splits number their eyes from 01, so the nine test eyes were
     read with training labels) is fixed; the SVC targets move from 78.7
     to 77.8 um and 9.26 to 9.30 mm/mm2
   - **Eccentricity, checked and deferred.** Whether the eye's growth
     earns a round was tested on HRF: skeleton density falls from 5.0%
     within 1.5 mm of the disc to 2.8% at 4 mm and the temporal side is
     1.5x denser than the nasal, while the model is flat (3-4% at every
     distance) and symmetric (ratio 0.9-1.1). Both gaps are as consistent
     with the missing perifoveal supply as with non-uniform growth, so
     they are recorded as targets for later rather than attributed

**v0.29.0 - 09/05/26**

 - The fovea: OCTA targets, and an exclusion that did not exclude

   - **Data.** The ROSE OCTA dataset (Retinal OCT-Angiography vessel
     SEgmentation; registration-gated, so ``reference_data.
     fetch_rose_images`` reads it from the cache directory rather than
     downloading it). ROSE-1 has 39 fovea-centered 3 x 3 mm scans of the
     superficial vascular complex (304 px, 9.9 um/px) with expert labels
     for large vessels and capillary centerlines, from a mix of healthy
     and Alzheimer's eyes. The labels omit many perifoveal capillaries,
     so the FAZ is read from the angiograms themselves
   - **Scale.** One simulation unit is 4.5 mm (``metrics.MM_PER_UNIT``):
     the model's disc-to-fovea distance (1.05 units) is the anatomical
     4.76 mm, the root vein caliber then reads 153 um and the HRF field
     15 mm, consistent to ~5%. The fundus raster is 17.6 um/px
   - **Measurement.** Two macular targets, both the radius of the largest
     vessel-free disk near the fovea (``metrics.clear_radius_px``),
     because an inscribed disk cannot leak through a gap the way a region
     can. At fundus scale, ``macular_clear_radius_mm`` on the skeleton
     within 1.5 mm of the image center: HRF 0.53 +/- 0.09 mm, the macula
     a photograph shows clear because its capillaries are too fine to
     see. At OCTA scale, ``faz_radius_mm`` on the vascular signal (the
     en-face image smoothed at 40 um, thresholded at half its mean --
     the mean, so a sparse network drawn on black still has a threshold)
     within 0.3 mm of the fovea: ROSE-1 0.29 +/- 0.07 mm. The simulation
     is read the same way, its superficial plexus rasterized on a 3 x 3
     mm window at the fovea (``metrics.octa_window``). The avascular
     region's area, the OCTA literature's FAZ area, is kept as a
     diagnostic: read from label masks it leaks into the intercapillary
     spaces (0.9 mm2 against 0.37 from the images, no closing radius
     repairs it), and read from the model's sparse window it is
     meaningless (4.2 mm2 with a trunk through the fovea)
   - **Finding.** The model had no fovea. The exclusion cylinder (radius
     0.4 units = 1.8 mm, spring 3, and a ``height`` key the component
     never read, so it spanned every plexus) was porous: 950 frozen
     particles sat inside it, the network's density there was only 13%
     below the surround, and an arcade trunk ran straight through the
     foveal center. The macula's largest visible void was 0.93 mm in
     radius (HRF 0.53) and lay away from the fovea; the FAZ radius read
     0.33 mm only because a gap happened to sit beside the trunk. Spec
     seed under the new terms: 68.6, of which the two macular terms 53.5
   - **Model.** The exclusion made real and caliber-aware. ``cylinder_
     exclusion`` gains ``wide_radius`` / ``wide_min_radius``: tips at or
     above 0.0025 (arterioles and venules) are held out to 0.10 units
     (0.45 mm), capillary tips to ``radius`` 0.05 (0.23 mm), with a
     spring of 30 so a trunk under the arcade guidance and hypoxia pulls
     stops within 0.02 units of the boundary (at 10 it leaks: FAZ radius
     0.13 mm). The dead ``height`` key is gone from the spec. The demand
     lattice no longer has sites inside the capillary radius: the fovea
     is fed by the choroid, so no tip is recruited into it. Spec seed
     68.6 -> 24.9 (FAZ clear radius 0.33 mm, macular clear radius 0.67
     mm); ``vnv_compare`` now writes ``docs/vnv/macula.png``
   - Eight seeds (7/42/909/2024/123456/31/77/5150): mean 29.9 (per seed
     44/18/42/19/25/26/29/36); the non-macular terms sum to 25.0 against
     25.6 in the previous round, so the fovea costs the rest of the fit
     nothing. FAZ clear radius 0.39 mm on average (0.30-0.54: on two
     seeds the capillary annulus stays empty and the zone reads the wide
     radius), macular clear radius 0.59 mm (0.44-0.67), paired perfusion
     0.96 (seed 7 falls to 0.91 with a trunk that used to feed the macula
     now routed around it)
   - Swept and rejected on the spec seed unless noted: radii 0.065/0.118
     (8-seed mean 45; the annulus between the two radii stays empty and
     the FAZ reads the wide radius, 0.45 mm on average); 0.05/0.118
     (47.5: seed 77 collapses to 140 with a 1.2 mm macular void); a
     single radius for every caliber (74 at 0.05, 132 at 0.065: with
     nothing to stop them short of the zone the arcades route around
     the whole macula and leave a 0.9-1.4 mm void); spring 10 (41.5,
     FAZ 0.13 mm: leaks); radii 0.04/0.09 (81); a denser demand lattice
     to fill the perifovea (``perfusion_radius`` 0.12: 43, 0.10: 127 and
     with ``site_spacing`` 0.05: 226 -- more demand than the front can
     serve, paired perfusion 0.85). The macular clear radius is a
     maximum statistic and swings 0.5-1.2 mm between near-identical
     variants on one seed; it needs the full seed set to rank anything
   - Held-out seeds 11/202/909/4242 all colonize 100% of the tissue
     (4/4) with arterial supply 0.99/1.00/1.00/0.99 (0.96/0.98/0.96/
     1.00 before); their macular clear radii read 1.07/0.56/0.62/0.98
     mm -- the network's own voids, on two of four seeds larger than
     the fovea
   - ``vnv_compare`` writes ``docs/vnv/macula.png`` (the macula at both
     scales, simulation beside HRF and ROSE); the contact sheet stamps
     each seed's macular clear radius. ``scripts/sweep/sweep_slurm.sh``
     runs a job file as a Slurm array

**v0.28.0 - 09/04/26**

 - Arcade geometry: the front's demand gate curled the trunks

   - **Measurement.** Three fundus-scale statistics of the wide (> 4 px)
     skeleton, read identically on HRF masks and on a fundus-sized window
     of the simulated raster (``metrics.arcade_geometry``), relative to
     the optic disc estimated from the image itself as the point the wide
     vessels' tangent lines converge on (``metrics.disc_center``; on the
     disc in all 15 HRF masks, within ~40 px of the true disc on the
     simulation): ``arcade_radial_alignment``, the mean ``|cos|`` between a
     wide vessel's tangent and the direction from the disc (HRF 0.81 +/-
     0.03); ``arcade_reach_px``, the mean distance of wide skeleton from
     the disc (247 +/- 14 px); ``thick_share``, the share of skeleton
     length wider than 6 px (0.038 +/- 0.012). Branch-level tortuosity
     could not see the problem: the simulated arcades scored on target
     (wide q90 1.082 vs 1.089) while curling back on themselves over 100
     px -- at a 60-px step they turned 30 degrees per step against 15 in
     real eyes. On the spec seed the three terms read 0.58 / 171 px /
     0.119: 129 points of a 159-point score
   - **Finding.** The developmental wave exposes demand only in a thin
     annulus at the front, so a trunk that has caught up with the front
     feels no forward pull, only the sideways pull of the exposed sites
     beside it, and rides along the front: loops concentric with the disc,
     which stay 8-10 px thick because a trunk that circles sheds few
     teeth per unit of radial progress (908 skeleton pixels above 8 px in
     the window against 84 in a real eye)
   - **Model.** Three changes. ``developmental_wave.gate_caliber_max`` 0
     -> 0.006: tips of arcade caliber see the whole hypoxic field and
     head for the far tissue instead of the front's annulus (spec seed
     159 -> 32: alignment 0.58 -> 0.75, reach 171 -> 268 px, thick share
     0.119 -> 0.070, because a trunk that runs sheds teeth and tapers).
     The tenth pass rejected this exemption for breaking the front's
     discipline, under an objective that could not see what it fixes.
     ``boundaries.ArcadeGuidance`` (new component): the astrocyte
     template itself, a force of ``magnitude`` 0.2 pushing tips at or
     above ``min_radius`` 0.006 away from the disc in the plexus plane
     (alignment 0.75 -> 0.83). ``particles.root_radius`` 0.02 -> 0.017:
     trunks start at 8.7 px instead of 10.2 px, against HRF's 7.5-px top
     percentile (thick share 0.087 -> 0.055). Spec seed 159 -> 15
   - Swept and rejected on the spec seed (total vs 159 base): thinner
     roots alone (0.015: 1156, arterial supply 0.34 -- without the gate
     the artery tree starves); a caliber-attenuated hypoxia pull on wide
     tips (``perfusion_demand.caliber_exponent`` 1: 56); more flow per
     comb tooth (``side_branch_flow`` 0.25: 101); guidance alone at 0.3
     (96: straight but thick and short -- the push orients a trunk, the
     demand horizon makes it run); the gate at 0.008 (67, too few tips
     exempt). On top of gate and guidance: ``split_interval`` 21 (44),
     ``radius_taper`` 0.996 (38), ``side_branch_flow`` 0.2 (31),
     ``flow_remodeler.max_radius`` 0.014 (no effect: trunks are never
     adapted). On top of the full candidate: root 0.015 (63, skeleton
     density 2.9%), guidance 0.1 (27) and 0.3 (58, paired perfusion
     0.93: trunks pushed past the tissue)
   - Eight seeds (7/42/909/2024/123456 and 31/77/5150): mean score
     117.3 -> 25.6 (per seed 102/81/108/100/159/95/90/203 ->
     23/19/19/22/15/19/61/27); radial alignment 0.61 -> 0.82, reach 186
     -> 267 px, thick share 0.105 -> 0.063, junction spacing 16.9 -> 20.1
     px (target 20.7); paired perfusion 0.93 -> 0.96 with arterial supply
     >= 0.95 on every seed. Without the guidance force (gate and root
     alone) the mean is the same within noise (27.3) but arterial supply
     falls to 0.88-0.90 on three seeds, which is why the component ships.
     The seed-77 outlier (61) is a thick, far-reaching arcade set (thick
     share 0.095, reach 301 px), not a perfusion failure
   - Held-out seeds 11/202/909/4242 all colonize 100% of the tissue
     (4/4) with arterial supply 0.96/0.98/0.96/1.00 (0.82/0.94/0.99/
     1.00 before). Spec seed: score 159 -> 15.1 under the new objective
     (30.0 -> 15.1 under the old one, which could not see the loops);
     radial alignment 0.58 -> 0.85, reach 171 -> 263 px, thick share
     0.119 -> 0.055, paired perfusion 0.91 -> 0.99 (arterial 0.94 ->
     0.99), skeleton density 3.02% -> 3.69% (target 3.73%), junction
     spacing 16.5 -> 19.8 px (target 20.7), 31k -> 48k frozen particles.
     The residuals are branch tortuosity (1.093 vs 1.079, 3.7 points),
     fractal dimension (1.385 vs 1.349, 2.4) and a wide share below
     target (0.16 vs 0.22, 2.2)

**v0.27.0 - 09/04/26**

 - Paired perfusion: the periphery deficit, and the tip speed behind it

   - **Finding.** Scored as supply *and* drainage, the model perfused
     0.81 of the tissue on the calibration seeds (0.75-0.88) while
     colonizing 0.99 of it. The unsupplied sites were the far
     periphery: 59% of them lay more than 2.5 units from the disc (the
     field ends at 3.2), in the sectors facing away from it, with the
     nearest artery a median 0.27 away -- a tree that stopped short,
     not a hole in the field. Per-type time courses located the cause:
     artery tips died mid-field (median live-tip distance 1.0-1.6 from
     the disc) while vein tips reached the periphery by step 300, and
     both trees ended the run with ~7 live tips, most of them depth-4
     twigs that cannot split again
   - **Model.** Three spec knobs, no new code. ``particles.
     terminal_velocity`` 0.15 -> 0.18: faster tips reach the periphery
     before the mid-field extinction catches them (paired perfusion
     0.81 -> 0.90 on its own), at the price of over-filling the field
     (fractal dimension 1.36 -> 1.39, arcade junction spacing 17.6 ->
     15.0 px against HRF's 20.7). ``path_splitter.split_interval`` 15
     -> 18 and ``side_branch_probability`` 0.65 -> 0.5 pay that back
     with fewer, longer segments and a more open comb (FD 1.366,
     spacing 16.9 px, caliber-profile KS 0.09 -> 0.04) at paired
     perfusion 0.93 (arterial 0.97, venous 0.96). Eight-seed mean score
     103.7 -> 23.3, the paired term 79.8 -> 10.0; the five original
     calibration seeds read 147/126/48/132/67 -> 21/9/13/16/30 and
     three fresh ones 15/10/72 (seed 5150 drains only 0.84 -- the
     deficit can sit on either tree)
   - **Measurement.** ``metrics.arcade_caliber_ratio`` weights each
     depth-0 trunk once inside the zone, as CRAE/CRVE weights each
     vessel, rather than each particle: one sweep seed grew a vein
     trunk that coiled inside the zone while tapering to 1 px, put 147
     of its 526 vein-trunk particles there and read AVR 1.40 -- 210
     points of a 242-point score from one coil
   - Swept and rejected, mean score on 3-5 calibration seeds against a
     base of 103.7: per-type front advance 146 (brakes the healthy
     tree); ``max_depth`` 5 184 (arterial supply 0.66: more twigs
     compete for the same flow); type-scaled steering stiffness 160
     (reverted); ``min_active_tips`` 4 no change; ``cross_type_factor``
     0.1 106; ``influence_radius`` 3.0 83 and ``magnitude`` 0.45 84
     (arteries up, veins down; 80 vs 32 on the spec seed with the
     faster tips); terminal velocity 0.20 41.5 (the FD and spacing
     penalties double); ``side_branch_probability`` 0.4 collapses one
     seed's artery tree (supply 0.67); and a per-type re-sprouting
     watch for the developmental wave (re-sprout the lagging tree on
     its own deficit without holding the front for the other) -- 75.6
     alone, 41.8 with the faster tips against 48.9 without, but it
     collapsed one fresh seed under the shipped comb (154, arterial
     0.75) and seed 909 under all three knobs (104, venous 0.86), so it
     was reverted: which tree lags is a lottery, and forcing sprouts on
     the laggard starves the other
   - Held-out seeds 11/202/909/4242 all colonize 100% of the tissue
     (4/4) with arterial supply 0.82/0.94/0.99/1.00 (0.92/0.99/0.96/
     0.75 before). Spec seed: score 66.6 -> 30.0, paired perfusion
     0.84 -> 0.91 (arterial 0.85 -> 0.94, venous 0.99 -> 0.96),
     caliber-profile KS 0.10 -> 0.04, fractal dimension 1.386 -> 1.355
     (on target), skeleton density 3.33% -> 3.02% (now the largest term
     after perfusion, 5.2 points), branch tortuosity 1.085 -> 1.092
     (3.3 points), pruned particles 12.8k -> 6.2k

**v0.26.0 - 09/04/26**

 - The AVR term, and the starved artery tree behind it

   - **Measurement.** ``artery_vein_caliber_ratio`` is now read on the
     depth-0 arcades within ``metrics.AVR_ZONE`` (0.1-0.5 units) of the
     disc, the analog of the clinical measurement zone, instead of over
     every depth-0 particle. The whole-trunk mean mixed distance bands
     with different type composition and taper, so the ratio read
     0.63-0.85 on trees seeded at 0.67 (a seed lottery of how far each
     tapering trunk ran); in the zone it reads 0.66-0.71 on every seed.
     ``simulation.Geometry`` bundles the containment, perfusion lattice
     and disc position the metrics need (``get_geometry``)
   - **Finding.** The artery tree was 3-6x smaller than the vein tree
     (4,313 vs 26,601 frozen particles on the spec seed) and supplied
     only 59-64% of the tissue on two of three calibration seeds while
     veins drained 99%. Per-lineage bookkeeping traced it to the first
     100 steps: vein trunks spawned 50 new lineages to the arteries' 18,
     mostly second- and third-generation comb teeth. The comb threshold
     (``side_branch_radius`` 0.006) is absolute: vein teeth (0.0106)
     comb for the whole run, artery teeth (0.0071) taper out of comb mode
     after a fifth of it, and the lead then feeds itself (the smaller
     tree's twigs carry the same flow through thinner vessels, so its
     per-tree pruning median is 5x higher and 93% of its terminals fall
     below the pruning threshold against 44% for veins)
   - **Model.** ``path_splitter.type_scaled_comb`` (on): the comb
     threshold is judged on each tree's own caliber scale
     (arteries: ``side_branch_radius x artery_caliber_ratio``), since
     arterioles run at about two thirds of venule caliber at the same
     branching level. Arterial supply 0.64/0.59/0.91 -> 0.85/0.76/0.96 on
     the calibration seeds, artery tree 4.3k -> 10.6k particles, skeleton
     density 3.16 -> 3.33% on the spec seed; held-out seeds 11/202/909/
     4242 all colonize >= 99% of the tissue (4/4) with arterial supply
     0.92/0.99/0.96/0.75. The old-target score is unchanged within noise
     (3-seed mean 17.8 -> 19.7: more 1-px length than the caliber profile
     wants), so the knob is shipped for the arterial supply, not the score
   - **Scoring.** ``perfused_fraction`` now requires both supply and
     drainage: a demand site counts as perfused when it is within
     ``perfusion_radius`` of an artery *and* a vein
     (``metrics.paired_perfused_fraction``). The any-vessel fraction is
     kept as ``colonized_fraction`` (the growth-completeness vital and
     the contact sheet's reliability gate) alongside per-tree coverage.
     This is the honest perfusion and it costs the model on purpose: the
     paired fraction is 0.84 on the spec seed (colonized 0.999), so the
     spec-seed score reads 23.0 -> 66.6, of which 47.8 is this one term
     (the other terms sum to 18.8, down from 23.0 with the AVR term gone)
     -- the largest term in the score again, and it names the next target
   - Swept and rejected on the spec seed, all reverted: a
     supply-gated anastomosis (fuse only where the tip's own tree already
     supplies the tissue; A:V tree ratio 0.16 -> 0.12), a network-wide
     pruning reference instead of per-tree medians (0.16 -> 0.20),
     tissue pressure at the venous end (-0.5: 0.29, -0.7: 0.17),
     equal root calibers (0.14: the feedback, not the caliber, decides
     once a tree is behind), no anastomosis at all (0.64, by letting
     terminal tips run unchecked -- not a fix)

**v0.25.0 - 09/03/26**

 - Thin vessels: the adaptation cap was the 3-px class

   - The re-baselined measurement put 157 of 193 calibration points on
     the caliber profile: half a real eye's fundus-visible skeleton is
     1 px wide, the model's finest superficial vessels were 3 px. The
     cause is ``flow_remodeler.max_adapted_radius``: the shear-adaptation
     set point is each tree's median shear, which the ~20,000 deep-plexus
     capillaries dominate, so nearly every superficial segment reads as
     high-shear and is ground up to the cap -- 52% of superficial length
     sat exactly at 0.006 (3 px). Lowering the cap to 0.003 (1.5 px, a
     precapillary arteriole) moves that mass to the 1-2 px class the real
     eye carries: 3-seed mean 165 -> 27, caliber KS 0.34-0.41 -> 0.03-0.05
     (a real eye scores 0.05), junction spacing back on target, every
     seed still fully perfused
   - ``plexus_layers.dive_radius`` 0.004 -> 0.003: tips of 1.5-2 px are
     precapillary arterioles and venules, which real fundi show in the
     superficial plexus; keeping them there lifts superficial skeleton
     density 2.7% -> 3.1% (HRF 3.7%) and superficial perfusion 76% ->
     95%, 3-seed mean 27 -> 22.5 (23/20/25). Held-out seeds 11/202/909/
     4242 all fully perfused (4/4), superficial skeleton density
     2.3-3.0% -> 3.0-3.4%. Swept and rejected: cap
     0.0035 (32), dive probability 0.02 (37; keeps deep-plexus geometry
     superficial, obtuse share doubles), dive radius 0.0025 (36;
     overshoots the 1-px class), ``max_depth`` 5 (37), side-branch
     probability 0.8 (28)
   - Spec seed: 193.2 -> 23.0. Diameter composition by branch count is
     now 38/44/18% against HRF's 38/40/22%. What remains is spread thin:
     A:V ratio 8.3 (0.81 vs 0.67, a depth-0 arcade-length lottery),
     area density 4.0 (8.8% vs 10.8%), skeleton density 3.4 (3.16% vs
     3.73%), junction spacing 2.2
   - Measurement: ``branch_tortuosity_median`` -> ``branch_tortuosity_mean``
     (clipped at 2). Most branches are a few pixels long, so their
     tortuosity takes a handful of discrete values and the median was a
     lottery among them (13 distinct values across 15 masks; every
     simulation scored the same 1.0706) that no knob could move. The mean
     is continuous (HRF 1.0787 +/- 0.0073; re-derived with
     ``--derive-targets``)

**v0.24.0 - 09/03/26**

 - Re-baseline the V&V measurement: one pipeline for sim and HRF

   - The V&V audit found that much of the calibration score was
     measurement convention rather than model error. Every convention is
     now applied identically to both sources (``vnv.metrics`` module
     docstring): binarization is a majority vote (HRF block-average
     threshold 0.1 -> 0.5; the simulation is drawn by the exact
     pixel-center rule that is the limit of drawing fine and
     majority-downsampling, replacing dilation by a rounded integer
     radius); densities are per imaged pixel (convex hull of the vessel
     pixels) rather than per frame pixel; the skeleton is pruned of spurs
     shorter than a countable branch before anything is counted; branch
     length is the arc length of the pixel chain (diagonal steps sqrt 2,
     so a 45-degree line has tortuosity 1, not 0.71); box counting uses a
     fixed 2-128 px box range instead of one derived from the frame
   - The HRF-derived ``TARGETS`` are re-derived under the new conventions
     and reproducible with ``vnv_calibrate --derive-targets``. The two KS
     targets are now leave-one-out: target and scale are what one real
     eye scores against the other fourteen pooled (log-length 0.052 +/-
     0.028, caliber profile 0.049 +/- 0.029) instead of zero with a
     judgment scale. Branch tortuosity is 1.075 +/- 0.003 (was 1.000, a
     pixel-count artifact); capillary share 0.37 +/- 0.13 (was 0.065 --
     half the HRF skeleton is 1 px wide once thin vessels are no longer
     thickened); wide share 0.22 +/- 0.04 (was 0.345)
   - ``compare.py`` scores through ``calibrate.scoring_stats`` instead of
     its own copy of the statistics; ``image_stats`` measures a real mask
     and a simulated raster with the same function; the perfusion lattice
     parameters are read from the spec (``simulation.get_perfusion_params``)
     rather than hard-coded in three places; the superficial plexus's own
     perfused fraction and the imaged-region share are reported (unscored)
   - Spec-seed score 57.0 -> 193.2, reported plainly and decomposed in the
     roadmap's fifteenth pass: area density 19.1 -> 0.5 and fractal
     dimension 7.9 -> 2.0 were measurement; the skeleton-density gap is
     real (the field of view nets out); and the caliber profile now
     carries 157 points -- the model's finest superficial vessels are 3 px
     wide where half a real eye's skeleton is 1 px, which the old
     threshold had hidden. That is the next modeling target
   - New unit tests for every convention (majority raster widths,
     sub-half-pixel vessels vanishing, majority binarization, hull
     densities, spur pruning, diagonal tortuosity, padding-invariant
     fractal dimension)

**v0.23.0 - 09/03/26**

 - Bug hunt: four PathSplitter/PathFreezer defects fixed

   - A parallel-agent audit of the components, prompted by the seed
     lottery, turned up four bugs of the same species as that one --
     labels that silently change physics, and destructive writes that
     lose vessels without a trace. All four are fixed and unit-tested
     (``tests/test_split_pool.py``), and the healthy model is more
     robust for it: the 3-seed calibration mean holds (67.2 -> 64.8)
     while the per-seed spread tightens from 44-111 to 57-69, every
     seed fully perfused
   - **Free-pool double-claim (critical)**: ``split_paths`` carved the
     free-particle pool once, then let the active-split phase, the
     re-sprout phase, and the two vessel types within the re-sprout loop
     all draw from the same snapshot. When two phases fired in one round
     -- exactly the tree-collapse state the model fights -- they wrote
     new branches to overlapping particle slots, and the later phase's
     write silently overwrote the earlier's, amputating the healthy
     tree's continuations mid-rescue. The pool is now carved
     sequentially across every phase
   - **Shared sprout path id**: ``split_frozen`` never advanced
     ``next_path_id``, so every re-sprout in a round shared one path id
     (and collided with the next split's minor daughter), exempting
     unrelated vessels from ``FrozenRepulsion``'s same-path rule so they
     grew through each other. Each sprout now gets a fresh id
   - **Out-of-plane splits**: the split rotation axis (x_hat x heading)
     tilted out of the plexus plane for tips heading along +/-x,
     throwing daughters into z where the terminal-velocity clamp (z
     weighted heavily by the thin ellipsoid) stalled them; ~43% of tips
     were tilted more than 30 degrees. ``split_axis`` now rotates about
     the plexus normal projected perpendicular to the heading, keeping
     every split in-plane; identical to the old axis for in-plane tips
   - **Dropped OU steering state**: ``PathFreezer`` continuations did
     not carry ``wx/wy/wz``, capping the tortuosity persistence time
     (roadmap idea 7) at the freeze interval regardless of the
     configured value. Continuations now carry it; a no-op at the
     shipped white-noise default
   - Two existing tests held only because of the bugs and are restated:
     ``test_persistence_makes_curvature_coherent`` (was
     ``..._reduces_tortuosity``) asserts what roadmap idea 7 documents --
     persistent steering of fixed spread produces coherent curvature (new
     ``metrics.path_turning_coherence``, the lag-1 autocorrelation of the
     signed turning angle: 0.09 -> 0.54) and *raises* path tortuosity
     (1.010 -> 1.024); the old "straighter" assertion passed only while
     the freezer reset the steering every three steps. The plexus
     stratification test starts its roots on the
     superficial plane, so it measures how well vessels hold their layer
     rather than how fast the spring pulls an off-plane start onto it
     (the in-plane split axis removed the incidental z kicks that had
     been doing that job). In the shipped spec the intermediate and deep
     plexuses stratify better after the fixes (median ``|z error|`` 0.022 ->
     0.014 and 0.038 -> 0.034), the superficial slightly worse (0.011 ->
     0.013)

**v0.22.0 - 09/03/26**

 - Root trunks survive their first split: the seed lottery, found and
   fixed

   - Early-trajectory telemetry located the seed lottery: every seed
     has all six root arcades alive at step 25; by step 50 the fit seed
     keeps 5, seed 7 keeps 4, seed 909 keeps 3, and every downstream
     metric scales with the survivors. Two defects, both fixed
   - ``path_splitter.continuation_keeps_path`` (now on):
     ``split_unfrozen`` relabeled the continuing daughter with a new
     ``path_id``, so ``FrozenRepulsion``'s same-path delay exemption no
     longer covered the trail it had just laid -- a dozen springs pushed
     it from behind at full strength and the stacked force crossed the
     extinction threshold at the first split rounds (steps 15-45). The
     continuation now keeps its parent's path. False reproduces legacy
     bit-for-bit, including its quirk that both sisters shared one new id
   - ``PathFreezer.freeze_particles`` froze every tip even when the free
     pool could not supply continuations -- a silent end of the whole
     front. It now tops the pool up and skips the round. This surfaced
     only once trunks survived (faster growth drained the pool): with a
     2000-particle pool seed 7 kept 5 trunks to step 175 and reached
     13.2k particles by step 300 against 3.0k
   - Calibration seeds (incumbent 51.0 / 168.5 / 125.4, mean 115.0):
     44.6 / 111.4 / 45.6, mean 67.2, every seed fully perfused -- the fit
     seed's best score yet, and seed 909, the chronic collapser, now
     matches it. The freezer fix alone (51.0 / 80.5 / 126.7, mean 86.1)
     rescues seed 7 by itself -- the silent mass freeze was hitting it
     under legacy dynamics too -- while the path fix is what lifts the
     fit seed and 909
   - Held-out contact sheet (seeds 11/202/909/4242): perfusion
     0.88 / 1.00 / 0.99 / 0.87 -> 1.00 / 1.00 / 1.00 / 1.00, reliability
     2/4 -> 4/4, mean score 255.3 -> 68.4 (the freezer fix alone reaches
     3/4 at 208.8 / 181.7 / 126.7 / 326.8). For the first time every
     seed the project tracks builds a complete network
   - The bifurcation-angle metric no longer depends on path labels:
     ``true_bifurcations`` recognized a freezer continuation by its
     shared ``path_id``; it now recognizes it by caliber (the one child
     keeping at least 98% of the parent's radius), the structural
     definition, unchanged for legacy trees
   - Falsified on the way: the twelfth pass's radial-emergence
     hypothesis (roots already emerge radially and deterministically),
     and a wider disc circle (radius 0.15 lifts the fit seed to 47.7 but
     leaves seed 909 with no trunks alive by step 100)

**v0.21.0 - 09/02/26**

 - Hypoxic survival relief: an extinction-threshold pipeline (negative
   result, default-off)

   - ``PathExtinction`` now reads its per-tip threshold from a
     ``particle.extinction_threshold`` value pipeline (base
     ``force_threshold``), and ``PerfusionDemand`` registers a modifier
     that raises it by ``perfusion_demand.survival_factor`` for tips
     within ``perfusion_radius`` of a hypoxic site of their own type --
     hypoxia-driven VEGF is a survival signal for tip cells as well as a
     chemoattractant. This is the extinction-side lever the eleventh
     pass pointed at: a sprout born beside a dense frozen frontier gets
     a new ``path_id``, so the frontier's repulsion hits it at full
     strength from step one and pushes it over the threshold before it
     can escape into the tissue that recruited it. The pipeline wiring
     avoids an import cycle and keeps the mechanism with the demand
     field it depends on. 1.0 is bit-for-bit legacy; two unit tests
   - It ships OFF. Sweeping 1.5/2/3 on the calibration seeds: the fit
     seed is bit-identical across all three (51.0 -> 61.8, still fully
     perfused -- the relief is effectively binary, the same tips are
     saved at every factor), seed 7 improves enormously (168.5 -> 70.1 /
     67.0 / 67.0 at full perfusion) and seed 909 collapses at every
     factor (125.4 -> 967.2 / 884.2 / 884.2, perfusion 0.99 -> 0.44 /
     0.47; 3-seed means 366.3 / 337.7 / 337.7 against 115.0). Saved tips
     on 909 do not build usable vessel: the network shrinks 11098 ->
     3240-4035 particles
   - Third lever in a row -- after the ninth pass's growth gates and
     the eleventh's prune grace -- on a third subsystem to show the same
     seed-7-vs-909 trade. The roadmap's twelfth pass draws the
     conclusion: post-hoc per-tip relief cannot fix a trajectory decided
     early, and the remaining seed variance most plausibly sits in the
     random initial root headings; a radially-outward disc emergence (as
     real arcades do) is the next candidate

**v0.20.0 - 09/02/26**

 - Prune grace period (a negative result, default-off) and a DRY pass
   over the stacked increments

   - ``flow_remodeler.prune_grace_days``: terminal segments frozen less
     than this long ago are not pruned, so a young sprout gets time to
     connect and earn its shear before regression judges it. Built to
     close the tenth pass's remaining gap (two held-out seeds settle at
     ~0.88 perfusion because pruning consumes what the held wave front
     builds). Age-based sparing was chosen over a position band around
     the front: one knob, no cross-component coupling, and it also
     protects the wave's behind-front re-sprouts. Unit-tested
   - It ships OFF. Sweeping 2.5/5/10 days on the calibration seeds: 2.5
     is worse on every seed (fit 51.0 -> 60.1, seed 7 168.5 -> 241.7,
     seed 909 125.4 -> 154.8); 5 and 10 rescue seed 7 spectacularly
     (-> 80.3 / 86.0 at full perfusion, 22-26k particles) but halve the
     fit seed's network (-> 121.5 / 126.6, perfusion 0.87-0.89,
     ``capillary_share`` 0.10 -> 0.35) and collapse seed 909 (125.4 ->
     580.0 / 641.4, perfusion 0.59 / 0.55); 3-seed means 152.2 / 260.6 /
     284.7 against the incumbent 115.0. Mechanism: pruning declutters
     as well as remodels -- a spared dead-end stub stays frozen and acts
     as a repulsion source that chokes the tips around it; whether the
     stubs become vessels or clutter is seed-specific. The same per-seed
     reshuffle signature as the ninth pass's local rules, so the wave's
     0.87-1.00 band stands as the shipping state
   - Behavior-preserving consolidation, verified bit-for-bit over 150
     steps: ``PathSplitter.eligible``/``commit`` replace three copies of
     the depth-ceiling + crowding-gate + write sequence;
     ``PerfusionDemand.vessel_distances`` replaces the nearest-vessel
     KDTree query duplicated in ``hypoxic_sites`` and the wave's
     ``served_fraction`` (the wave drops its own freezer handle);
     ``DevelopmentalWave.disc_distance`` replaces two inline norms;
     ``vnv.simulation.with_seed``/``build_from_spec`` replace the
     seed-override and write-then-build boilerplate in ``vnv_calibrate``
     and ``vnv_contact_sheet``. ``docs/vnv`` is unchanged because the
     spec's dynamics are unchanged

**v0.19.0 - 09/02/26**

 - Developmental wave: a closed-loop growth front, on by default

   - New ``DevelopmentalWave`` component: vascularization advances as a
     wave from the optic disc, as in real retinal development.
     ``PerfusionDemand`` exposes only the demand sites within
     ``radius + lookahead`` of the disc, so every tip chases the same
     expanding ring; the front advances by ``wave_speed`` per step only
     while the tissue behind it is served (``advance_threshold``); and a
     front held ``hold_resprout_steps`` re-sprouts the stalled tree from
     the frozen vessels nearest its unserved sites -- growth pressure
     applied exactly where growth is missing, which is what the ninth
     pass's untargeted tip floor lacked. The control variable is the
     goal itself (perfusion behind the front), not a local proxy
   - First mechanism in the project to improve every calibration seed
     at once: 3-seed mean 581.4 -> 115.0 (fit seed 47.0 -> 51.0 at full
     perfusion; seed 7 375.8 -> 168.5; chronic collapser seed 909
     1321.4 -> 125.4 at 0.99 perfusion). A ten-config sweep set the
     values: ``advance_rule: combined`` (per-type advance brakes healthy
     seeds on the artery tree's ~0.85 mid-field service ceiling and
     pruning grinds the held network), threshold 0.85 (0.75 outruns
     weak seeds, 0.95 makes strong seeds wait), and no wide-tip
     exemption (it breaks the front discipline)
   - Held-out contact sheet: the catastrophic collapse mode is gone --
     min perfusion across the four held-out seeds rises 0.40 -> 0.87,
     mean 0.83 -> 0.94, mean score 574.7 -> 255.3. The honest trade:
     strict >=95% reliability stays 2/4 because two previously-fast
     seeds settle at a stable ~0.87-0.88-perfused equilibrium (verified
     out to step 1200: the wave-front demand and shear pruning balance
     just below the bar) -- a complete connected network rather than
     legacy's collapse, but not full perfusion. The wave trades
     legacy's bimodal outcomes (0.99 or 0.40) for a compressed 0.87-1.00
     band; decoupling pruning from held-front regions is the natural
     follow-up
   - ``vnv_compare``/``vnv_contact_sheet`` artifacts regenerated under
     the new default; ``resprout_at`` on ``PathSplitter`` gives the
     wave its targeted re-sprout entry point; four new unit tests
     (74 total)

**v0.18.0 - 09/02/26**

 - Growth reliability: mechanisms, a held-out-seed V&V artifact, and an
   honest negative result

   - A field study on four fresh seeds (11/202/909/4242) found two of
     four networks stall mid-growth -- the collapse the roadmap's
     percolation analysis predicted. Three candidate fixes are now
     implemented and unit-tested; all three ship default-off, because
     every configuration that improved the calibration seeds hurt the
     held-out seeds (details below and in the roadmap's ninth pass)
   - Crowding gate (``path_splitter.max_crowding`` within
     ``crowding_radius``): skip a dichotomous split when the tip already
     has that many frozen neighbors, keeping branching at the growth
     front where daughters can survive; comb teeth are exempt (a
     trunk's own frozen trail dominates its neighbor count)
   - Self-healing growth front (``path_splitter.min_active_tips``,
     gated by new ``path_splitter.resprout_established_size``): a tree
     whose active-tip count thins below the floor re-sprouts from its
     own frozen vessels, but only once it is established -- early on,
     few tips is the natural state and topping up just crowds the disc
   - Balanced arterial inflow (``flow_remodeler.balanced_arterial_inflow``):
     split the total arterial inflow equally across artery roots as
     current sources instead of fixing every root pressure, so no
     arcade can starve its siblings (the rich-get-richer failure:
     the widest arcade takes the flow, shear adaptation amplifies it)
   - The negative result, on record so it is not re-litigated: the best
     multi-seed sweep config (gate 30 + tip floor 8, established at
     200) improved the 3-seed calibration mean 581.4 -> 431.8, but
     held-out reliability fell from 2/4 seeds perfused to 0/4.
     Attribution probes: the tip floor alone drops seed 11 from 0.996
     to 0.76 perfused and seed 4242 from 0.928 to 0.54; the gate at 30
     drops seed 202 from 0.987 to 0.79 (healthy interiors run 30-44
     frozen neighbors, so any gate low enough to fire also caps normal
     filling -- a gate of 60 never fires at all, bit-for-bit). The
     growth front is near-critical: these knobs reshuffle which seeds
     fill rather than making every seed viable
   - New ``vnv_contact_sheet`` CLI renders held-out-seed simulations
     (11/202/909/4242, none used in calibration) beside HRF expert
     masks, stamping each panel with perfusion and skeleton density and
     a [STALLED] flag; ``docs/vnv/contact_sheet.json`` records the
     seed-reliability fraction so reliability is tracked across
     versions like every other metric -- this artifact is what caught
     the non-generalization above

**v0.17.0 - 09/01/26**

 - Sub-teeth: extend the comb one caliber class down, with the
   robustness trade on record

   - Visual review still read the mid vessels as too long and meandering
     between branch points. Diagnosis: comb teeth ran ~90 px between
     splits (cadence damping) where HRF mid vessels branch every
     30-50 px, and artery teeth sat just below ``side_branch_radius``
     so they never combed. ``side_branch_radius`` 0.008 -> 0.006 lets
     teeth grow sub-teeth -- the hierarchical texture real mid-vessels
     show -- and the fit-seed network now pairs it with near-target
     skeleton density (2.9%) and full perfusion
   - The robustness trade is deliberate and documented: the 3-seed mean
     regresses (67.4 -> 165) because one seed in three stalls mid-growth
     under the denser branching. Nine stabilizer configs were swept
     multi-seed (extinction thresholds, repulsion radii, developmental
     gating, self-healing growth fronts, bigger particle pools -- the
     pool hypothesis was falsified bit-for-bit); none kept the sub-teeth
     look while protecting every seed. The growth front is
     percolation-like, and the roadmap names this the central open
     problem for the healthy model
   - Three new mechanism knobs from the investigation, all
     default-legacy and unit-tested: ``path_anastomosis.min_layer``
     (restrict capillary fusion to deeper plexuses),
     ``path_splitter.min_active_tips`` (a tree whose growth front thins
     re-sprouts to top itself up; 1 = legacy bootstrap-only), and
     ``path_splitter.side_branch_start_time`` (combs form after the
     arcades establish, as in retinal development)

**v0.16.0 - 08/31/26**

 - Match the length-weighted caliber profile ("length x width")

   - New metric ``skeleton_pixel_diameters``: the local (2 x EDT)
     diameter at every skeleton pixel, so its distribution is skeleton
     length by width with no binning into strata. The comparison figure
     replaces the branch-diameter histogram with this caliber profile,
     and ``ks_caliber_profile`` (KS between the sim's superficial
     profile and the pooled HRF profile) joins the calibration targets
   - The profile located the residual mismatch precisely: an excess at
     ~2.8 px -- vessels piling up exactly at ``max_adapted_radius`` --
     and a 3x deficit in the 5.5-7 px band real fundi carry. Vein comb
     teeth are born at 4.8 px wanting to thicken (their shear sits above
     the tree median), but the cap only lets them shrink: 76% of depth-1
     particles had been ground to <= 3.2 px, median exactly at the cap
   - Fit (multi-seed): ``adaptation_deadband`` 1.0 -> 2.0 (moderate-
     shear segments keep their born caliber instead of being ground
     toward the cap) plus ``side_branch_flow`` 0.1 -> 0.15 (teeth carry
     15% of trunk flow, so vein teeth are born at ~5.4 px, inside the
     missing band). 3-seed mean 79.7 -> 67.4, caliber-profile KS
     improves on every seed, obtuse-angle share halves. Raising the cap
     itself (0.006 -> 0.010, with or without the deadband) re-triggers
     the shortcut runaway (means 244 / 161) and stays rejected.
     Deadband-alone edges the aggregate mean (64.2) by winning back
     seed-42 density terms, but loses the caliber profile and angle
     terms this pass targets; the trade is recorded here deliberately

**v0.15.0 - 08/31/26**

 - Unimodal bifurcation angles: measure fundus-visible junction geometry
   and pin it with targets

   - The bifurcation-angle histogram was bimodal (a peak near 75 degrees
     plus a second mode at 100-150). Decomposing junctions by provenance
     showed the second mode is almost entirely deep-plexus capillary
     junctions (layer-2 share of obtuse angles: 0.80; superficial: 0.08)
     -- polygonal-mesh T-junctions that fundus photographs cannot see,
     and that real deep plexuses genuinely have. The visible (arcade and
     comb) junctions were already unimodal at ~76 degrees with zero
     obtuse share
   - The comparison figure's angle panel and Murray-exponent inset now
     measure the superficial tree only, consistent with the raster
     (``metrics.json`` keeps the all-layer summary alongside)
   - Two new literature targets on the superficial tree:
     ``bifurcation_angle_median`` (77 +/- 5 degrees) and one-sided
     ``bifurcation_obtuse_share`` (>100 degrees; target 0.05). The
     current spec sits at median 75-79 and obtuse 0.09-0.14 across the
     three calibration seeds
   - New ``perfusion_demand.caliber_reference/_exponent`` knob
     (default off, tested): attenuates hypoxia chemotaxis on wide tips.
     Probed as a mechanism for the residual visible splay and REJECTED
     by the multi-seed objective -- the pull on wide tips is what drives
     the arcades outward, and attenuating it stalls colonization
     (3-seed mean 72.3 -> 2563 at exponent 1.0). The knob stays for
     disease-phenotype work

**v0.14.0 - 08/31/26**

 - Multi-seed calibration objective, and a multi-seed refit

   - ``vnv_calibrate`` gains ``--seeds A,B,C``: the objective becomes
     the MEAN score across the listed seeds (one simulation per seed
     per evaluation, per-seed breakdowns logged), so a config that
     collapses on any seed loses to one that is merely mediocre
     everywhere -- the robustness the single-seed fits kept missing
   - The comb-era candidates were re-judged on seeds 123456/7/42:
     every config has exactly one weak seed, and the single-seed
     winner's weak seed was hiding real fragility. The best 3-seed
     mean is ``plexus_layers.dive_probability`` 0.05 -> 0.04
     (mean 114.1 -> 70.6; per-seed 47/74/221 -> 42/121/49), which
     also improves the fit seed itself
   - Two new tests: the multi-seed objective is the per-component mean,
     and a config that collapses on one seed loses to a steady one

**v0.13.0 - 08/31/26**

 - Comb-like side branching off the arcades (monopodial branching), with
   a branch-spacing calibration target

   - Visual review showed the branches off the arcades far too sparse:
     real arcades are monopodial -- a trunk that keeps nearly its own
     caliber and sheds small side branches at short, regular intervals
     -- while the splitter only did near-symmetric dichotomous forks,
     and the caliber cadence made wide tips branch *rarely*
   - New metric ``wide_junction_spacing_px``: skeleton distance between
     branch points along wide (>4 px) vessels, counting connected
     junction clusters once; measured identically on simulated rasters
     and HRF masks. HRF: a branch point every 22.7 px of wide skeleton
     (sd 1.77); the previous model: every 38.6 px. New calibration
     target with the across-mask sd as scale
   - New ``PathSplitter`` comb mode (``side_branch_flow``,
     ``side_branch_radius``, ``side_branch_probability``; off by
     default): parents wider than the reference split at their own
     emission probability -- exempt from the cadence damping -- and
     asymmetrically: the trunk continues at ~96% of its caliber while
     the tooth takes the Murray caliber for a ~10% flow fraction,
     leaving near-perpendicularly on a random side (both consequences
     of the minimum-work bifurcation relations already in the code)
   - The comb initially collapsed the network: teeth spawn inside the
     frozen-repulsion field of their own trunk and neighbours (radius
     0.15 units = 38 px, wider than the comb spacing itself) and the
     stacked forces drove every tip extinct. Real vessels pack a branch
     every ~23 px, so ``frozen_repulsion.interaction_radius`` drops to
     0.12; the extinction threshold is untouched
   - Fit: emission 0.65 per split round gives spacing 26.0 px (HRF 22.7)
     and calibration total 47.3, vs 135.7 for the previous spec under
     the corrected objective (the spacing term alone was 80.7); 0.8
     packs tighter (19.9 px, 50.5) but collapses a held-out seed, while
     0.65 holds on both held-out seeds
   - Three new tests: cadence exemption for side-branching trunks,
     asymmetric near-perpendicular tooth geometry, and the spacing
     metric on a synthetic comb

**v0.12.0 - 08/31/26**

 - Straighten the large vessels (caliber-dependent steering stiffness,
   an adaptation growth cap, and a fundus-faithful comparison)

   - Visual review showed the wide vessels meandering and curling at the
     zoomed-out scale, unlike the smooth HRF arcades. Two mechanisms were
     responsible: caliber-blind steering (arcade tips took the same
     random kicks as capillary tips, so their heading random-walked) and
     an anastomosis-shortcut runaway in the flow remodeler (an
     artery-vein capillary bridge sees enormous shear, thickens, gains
     conductance as r^4, draws more flow, and runs away to arcade
     caliber -- promoting curly capillary paths into fat vessels; on the
     fit seed only 376 of 2,516 wide particles were true arcades, and
     191 sat in the capillary-only deep plexuses)
   - New ``particles.noise_caliber_reference/_exponent``: tips wider
     than the reference caliber have their random steering attenuated by
     ``(reference/radius)^exponent`` (spec: 0.004 and 1.5), so arcades
     hold their heading while capillaries wander; exponent 0 is the
     legacy caliber-blind steering, and the OU disease dial composes
     with the attenuation unchanged
   - New ``flow_remodeler.max_adapted_radius`` (spec 0.006): shear-driven
     thickening saturates at venule caliber; segments born wider (Murray
     splits off the arcades) are untouched and can only taper. The
     default equals ``max_radius``, preserving the previous behavior
   - The HRF comparison now rasterizes the superficial (layer 0)
     projection only: fundus photographs do not see the deep
     capillary-only plexuses (OCTA does -- ``docs/vnv/plexus.png``), so
     scoring them against fundus masks inflated the capillary share.
     Tree- and graph-based metrics still use the full 3D network
   - ``initial_circle.n_vessels`` 4 -> 6: with the runaway capped, the
     missing wide-vessel mass was real arcade mass; three artery/vein
     pairs at the disc close most of the superficial density gap
   - New ``wide_tortuosity_q90`` calibration target (HRF 1.11, one-sided)
     guards against meandering wide vessels, though skeleton-branch
     tortuosity only weakly sees the long-wavelength curl (branches are
     chopped at junctions); the steering exponent and adaptation cap are
     therefore pinned during refits rather than left to the score
   - Two new tests: adaptation growth never exceeds the cap;
     a caliber-stiffened run lays straighter arcades than exponent 0

**v0.11.0 - 08/31/26**

 - Surface the diameter composition and fit it toward the HRF fractions

   - The comparison figure gains a fourth row: a per-branch diameter
     histogram (sim vs HRF, log-x) and grouped composition bars for the
     <=2 px / 2-4 px / >4 px strata, by branch count and by skeleton
     length, with the shares printed on the stratified panels;
     ``metrics.json`` records the diameter summaries and per-stratum
     length shares
   - The wide (>4 px) branch share joined the calibration targets;
     together with the capillary share this pins the whole three-bin
     composition (HRF: 6/59/35% capillary/mid/wide)
   - New ``flow_remodeler.adaptation_deadband``: segments whose shear is
     within this factor of their tree's median don't adapt (default 1.0
     = previous behavior). Motivated by the per-target calibration logs:
     shear adaptation polarizes calibers away from the median --
     below-median twigs thin to the floor while above-median vessels
     thicken -- hollowing out the mid-caliber stratum that dominates
     real networks
   - Composition fit: ``adaptation_rate`` 0.10 -> 0.05,
     ``shear_threshold_fraction`` 0.5 -> 0.65,
     ``capture_radius`` 0.045 -> 0.035 moves the composition
     19/15/66% -> 21/21/58% and the score 40.2 -> 34.8 (scores now
     include the wide-share target, so they are not comparable to
     v0.10.0's 24.7); on the fit seed reverting any single knob of the
     trio is worse, and the trio also wins on a held-out healthy seed
     (54.8 -> 40.5) but amplifies the pre-existing degeneracy of seed 42
     (165 -> 326), keeping the multi-seed objective on the roadmap
   - The residual composition gap to HRF is structural -- Murray
     bifurcations plus geometric taper transit the mid-caliber band in a
     couple of generations -- and is called out as mechanism work in the
     roadmap

**v0.10.0 - 08/31/26**

 - Calibrate the healthy model against real-data targets (realism roadmap
   idea 8, healthy fit)

   - New ``vnv_calibrate`` CLI: a formal objective over eight validation
     targets (HRF-derived skeleton/area density, fractal dimension, and
     tortuosity; KS distance to the HRF segment-length distribution;
     capillary branch share; clinical A:V ratio; one-sided full
     perfusion), each a squared z-like deviation, fitted by coordinate
     descent over the eight most influential knobs with every 800-step
     evaluation logged
   - ``metrics.json`` now records the calibration score of every standard
     run (``calibration`` block + figure headline), tracked across model
     versions like every other metric
   - The first fit (22 evaluations) moved three knobs
     (``caliber_cadence_exponent`` 0.6 -> 0.75, ``adaptation_rate``
     0.15 -> 0.10, ``perfusion_demand.magnitude`` 0.3 -> 0.35) and cut
     the score 38.7 -> 24.7: KS to the HRF length distribution
     0.171 -> 0.074, capillary share 22.5% -> 19.1%, fractal dimension
     1.43 -> 1.41, area density 14.2% -> 13.6%, A:V ratio and tortuosity
     holding; skeleton density traded back 2.69% -> 2.43%

**v0.9.0 - 08/30/26**

 - Smooth, controllable tortuosity via Ornstein-Uhlenbeck steering
   (realism roadmap idea 7)

   - New ``wx/wy/wz`` particle columns: the autocorrelated random
     component of each tip's steering, updated as an AR(1) with
     correlation time ``particles.noise_persistence_time`` (days) and the
     same stationary spread as the legacy uniform kick, so the process
     degenerates exactly to white noise at one-step persistence and
     ``noise_persistence_time: 0`` preserves the legacy behavior
     bit-for-bit
   - The healthy spec keeps ``noise_persistence_time: 0``: the sweep
     showed healthy tortuosity was already at the HRF target (branch
     median 1.004 vs 1.000), and any persistence raises tortuosity
     (1.011 -> 1.049 path median at 0.25 days) as a package with
     capillary dropout and hypoperfusion -- a DR-like disease dial, not
     a healthy-network knob

**v0.8.0 - 08/30/26**

 - Layered plexuses (realism roadmap idea 6)

   - New ``layer_id`` particle column: each vessel's home plexus,
     inherited through freezing, splitting, and DLA
   - New ``PlexusLayers`` component: a damped Hookean spring holds each
     active tip near its layer's z-plane (undamped, tips oscillate,
     saturate the terminal-velocity clamp, and go extinct), and
     capillary-caliber tips dive one layer deeper with
     ``dive_probability`` — the frozen transit trail is the diving
     vessel; wide vessels never dive, so deeper plexuses are
     capillary-only
   - Force rebalance for planar crowding: ``path_extinction``
     ``force_threshold`` 1.2 -> 2.0, anastomosis ``capture_radius``
     0.03 -> 0.045 (reaches across a plexus gap)
   - V&V: new ``docs/vnv/plexus.png`` with OCTA-style en-face slabs per
     layer plus an x-z cross-section; ``plexus_layers`` block in
     ``metrics.json`` (per-layer counts, calibers, z-adherence, diving
     vessels)
   - At the standard 800-step run: plexuses hold 5,079 / 931 / 1,624
     segments with 173 diving vessels; headline metrics intact (97.9%
     perfused, skeleton density 2.69%, area density 14.2%, fractal
     dimension 1.43, arcade A:V ratio 0.68) and anastomosis loops rose
     from 21 to 39

**v0.7.0 - 08/30/26**

 - Flow-based remodeling and pruning (realism roadmap idea 5)

   - New ``FlowRemodeler`` component: solves Poiseuille flow on the frozen
     graph as a resistor network (conductance r^4/L per segment and
     anastomosis bridge, artery/vein roots as fixed-pressure terminals, a
     per-node tissue leak) via one sparse Kirchhoff solve per
     ``remodel_interval``
   - Wall shear ``|Q|/r^3`` drives remodeling: low-shear *terminal* segments
     (degree-1 graph ends, so the network is never cut mid-branch) are
     pruned and recycled into the free particle pool, stamping the
     previously unused ``unfreeze_time`` column; every caliber drifts by
     ``adaptation_rate`` toward the median-shear radius (trunks thicken,
     twigs thin)
   - New ``docs/poiseuille_flow.md``: the physics from first principles —
     the Hagen-Poiseuille law, the r^4 punchline, the Ohm/Kirchhoff
     circuit analogy, wall shear as the vessel's own sensor, and how
     Murray's law emerges from uniform shear
   - V&V: ``n_pruned`` and ``wall_shear`` summaries in ``metrics.json``,
     pruned count in the figure headline
   - Shear targets are per tree (arteries genuinely run at higher wall
     shear than veins) and the depth-0 arcades are exempt from adaptation
     (their calibers are upstream boundary conditions); both were needed
     to keep the clinical A:V caliber ratio, which holds at 0.66
   - At the standard 800-step run: 3,281 segments pruned, capillary-scale
     branch share 66% -> 27% (HRF 6.5%), vessel area density 7.2% -> 15.1%
     (HRF 11.9%), fractal dimension 1.49 -> 1.43 (HRF 1.35), tissue 98.9%
     perfused; the junction exponent becomes emergent (median k ~ 2.2,
     close to measured human values) instead of the imposed 3.0, and the
     aggregate length median drifts to 29 px (HRF 22) as clutter is
     removed

**v0.6.0 - 08/30/26**

 - Anastomosis: capillary loops between the trees (realism roadmap idea 4)

   - New ``PathAnastomosis`` component: an active capillary-caliber tip
     that comes within ``capture_radius`` of the *other* tree's
     capillary-caliber frozen segments fuses onto it (with a per-step
     ``probability``), freezing the tip and recording the join in a new
     ``anastomosis_id`` particle column — capillaries join capillaries,
     tips don't fuse into trunks
   - ``tree_edges``, the rasterizer, the visualizer, and the growth GIF
     draw the bridges (violet), so the network is rendered and measured
     as the perfusable graph it now is
   - New ``graph_cycles`` V&V metric (E - N + C over parent and
     anastomosis edges) counts independent loops, plus ``n_anastomoses``
     in ``metrics.json``; both were structurally zero for the tree-only
     model
   - Enables flow-based remodeling (roadmap idea 5): Poiseuille flow now
     has closed circuits to solve on
   - ``metrics.json`` now records wall-clock runtime (setup, simulation,
     steps/second) so speed regressions are tracked alongside the network
     metrics

**v0.5.0 - 08/30/26**

 - Caliber-dependent branching cadence (realism roadmap idea 1b)

   - ``PathSplitter`` scales each tip's split probability by
     ``(min_radius / radius) ** caliber_cadence_exponent``, so wide trunks
     run long between branch points while capillary-caliber twigs branch at
     the full ``split_probability`` (exponent 0 restores the old
     caliber-independent cadence)
   - ``model_spec.yaml`` pairs exponent 0.6 with a faster base cadence
     (``split_interval`` 15, was 30) so twigs branch more densely while
     trunks branch less
   - Targets the segment-length distribution — the clearest visual gap
     against the HRF reference: at 800 steps the KS distance to the HRF
     log-length distribution fell from 0.099 to 0.053, the median matches
     HRF exactly (22 px), the shortest-length spike dropped from 2.0x to
     1.6x the HRF density, and skeleton density rose from 3.03% to 3.39%
     (HRF: 3.21%)
   - New tree-based ``tree_segment_length`` metric in ``metrics.json``:
     inter-branch-point distances in simulation units, independent of
     rasterization
   - New diameter-stratified segment lengths: per-branch diameter is
     recovered from the distance transform along the skeleton (so real
     masks without explicit calibers are measured the same way as the
     sim), and lengths are compared within capillary / mid / wide strata —
     a new figure row and ``branch_length_by_diameter`` in ``metrics.json``
   - Side benefit: the arcade A:V caliber ratio moved from 0.84 to 0.67,
     matching the clinical target

**v0.4.0 - 08/30/26**

 - Paired arterial and venous trees (realism roadmap idea 3)

   - New ``vessel_type`` particle column: alternating artery/vein roots at
     the seed circle (arteries at ``particles.artery_caliber_ratio`` of the
     vein caliber), inherited through freezing, splitting, and DLA
   - ``FrozenRepulsion`` scales artery-vein repulsion by
     ``cross_type_factor`` so the trees interdigitate
   - ``PerfusionDemand`` is type-aware: tissue needs arterial supply and
     venous drainage separately, keeping the trees in balance
   - ``PathSplitter`` re-sprouts any tree whose active tips all died,
     instead of only when every tip in the simulation was gone
   - Visualizer and growth GIF color arteries red and veins blue
   - V&V: per-tree coverage fractions and the arcade A:V caliber ratio in
     metrics.json; bifurcation angles and junction exponents now measure
     only true bifurcations (continuation children excluded)

**v0.3.0 - 08/30/26**

 - Hypoxia-driven growth via space colonization (realism roadmap idea 2)

   - New ``PerfusionDemand`` force component: a lattice of tissue demand
     sites inside the ellipsoid; hypoxic sites (no frozen vessel within
     ``perfusion_radius``) each recruit their nearest growth tip, pulling
     tips toward unperfused territory until the tissue is colonized
   - ``model_spec.yaml`` enables it (``magnitude`` 0.3), deepens branching
     (``max_depth`` 4), and raises ``path_extinction.force_threshold`` to
     1.2 so tips survive long enough to colonize distant tissue
   - New ``perfused_fraction`` V&V metric; at 800 steps coverage rose from
     68.8% to 97.5%, vessel area density from 3.93% to 7.81%, and skeleton
     fractal dimension from 1.21 to 1.41 (HRF reference: 1.35 +/- 0.02)
   - Replace deprecated ``skimage.morphology.binary_dilation`` usage

**v0.2.0 - 08/29/26**

 - Vessel calibers via Murray's law (realism roadmap idea 1)

   - New ``radius`` particle column: roots seeded from
     ``particles.root_radius``, continuations tapered by
     ``path_freezer.radius_taper``, DLA attachments given
     ``path_dla.attach_radius``
   - ``PathSplitter`` assigns daughter calibers by Murray's law and derives
     branch angles from the radii via the minimum-work principle
     (``murray_exponent``, ``flow_asymmetry``, ``min_radius``)
   - Visualizer, growth GIF, and V&V rasterization draw true calibers
   - New V&V metrics: vessel area density and fitted junction exponents;
     caliber diagnostics overwrite ``docs/vnv/`` in place

**v0.1.1 - 08/29/26**

 - Consolidate V&V outputs into a single ``docs/vnv/`` folder that each
   model change overwrites in place, so pull requests show before/after
   image diffs; ``vnv_growth_gif`` and ``vnv_compare`` now default to
   writing there

**v0.1.0 - 08/29/26**

 - Port simulation to the modern vivarium suite (vivarium 4.x, pandas 3.x)

   - Register particle columns via ``builder.population.register_initializer``
   - Route all particle state writes through ``Particle3D.update_particles``
     (vivarium 4 restricts column writes to the component that created them)
   - Use explicit attribute lists for all population view reads
   - Replace removed ``requires_columns``/``requires_values`` arguments with
     ``required_resources``
   - Fix force-cache index alignment so forces are attributed to the correct
     particles once some particles are frozen
   - Fix ``PathFreezer.get_population`` to look up KDTree neighbors positionally
   - Skip the end-of-simulation visualizer event loop in headless runs
   - Require Python 3.11+ (pandas 3); move unused GBD artifact tooling
     dependencies to the ``data`` extra

**v0.0.0 - mm/dd/yy**

 - Initial release
