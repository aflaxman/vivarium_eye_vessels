## 1. What decides how many vessels run toward the macula, how wide, how branched, how straight

Read in `plexus.py` and `geometry.py` of the pinned engine and in `docs/model.md`; every statement about an
effect is a probe on the eyes 6001 to 6008 (`variants/NAME.json`, `work/scan/NAME.json`; the table of the
probes is section 2.1). "Rows" are rows of the node table; lumens are the lumens the eyes have.

**The eyes as they are** (the unchanged copy; equal to the verified numbers of the thin-twigs experiment):
23.4 vessels of 20 um and more run into the 3 mm field (cross the 1.5 mm circle inwards), 12.0 of them
arterial, 27 um wide there in the median and 15 um after 1.2 mm of their course; they give off 2.86 side
branches per mm (13 um in the median) and fall by 1.12 Strahler orders, from 2.2 at the entry. Rows across the
circles of 0.6 / 0.8 / 1.0 / 1.2 mm: 15.4 / 31.5 / 37.5 / 48.0; of 15 um and more 4.5 / 11.6 / 21.0 / 25.4;
of 20 um and more 1.9 / 4.9 / 12.0 / 16.9; of 25 um and more on the outer circle 9.2. Of the 48 rows on the
outer circle 14.9 are straight over 200 um and aimed at the fovea (within 20 degrees of the radius; a real
picture has 4.0 such lines there by the spoke counter), 10.5 of them of 15 um and more. The rows lie 4.6 um
(under 15 um), 3.6 um (15 to 20 um), 3.3 um (20 to 25 um) and 2.7 um (25 um and more) rms off a straight line
over 200 um. Arteries carry 9.9 mm2 across the outer circle.

**Five things decide it, in this order of weight.**

1. **The tree of the macula is a tree of shortest ways, because the adaptation to flow has no grip there.**
   A channel's pressure gradient is `(1 + flow / q0) ** -alpha` with `q0` = 6.93 mm2: 0.99 at 0.07 mm2, 0.93
   at 0.485 mm2 (the thinnest vessel a photograph shows), 0.78 at 2 mm2. The twigs of the macula carry 0.07 to
   2 mm2, so a site gains nothing by joining a channel that already carries blood: it keeps its own way
   outward, and the blood of the macula (2.9 times the demand of the mid-periphery, `h_macula` 0.118 mm)
   leaves by as many parallel ways as the mesh has. That is why there are many vessels of middle width and
   few branches: a trunk passes 8.5 tissue sites per mm and 2.9 of their neighbours hang on it. `q0` = 3
   changes nothing here (rows on 1.2 mm 46.6, supplying vessels 24.4): the law is one power law for the
   whole eye and cannot be given a grip at 0.2 mm2 without changing every trunk.
2. **The foveal template aims the ways at the fovea and makes them straight.** `foveal_gain` 0.45 within
   `foveal_reach` (1.5 mm, fading to 2.4 mm): an edge towards the fovea has 0.64 of its hydraulic length, an
   edge round it 1.57 times, a ratio of 2.46. Without it (`fg0`) the straight rows aimed at the fovea on the
   1.2 mm circle fall from 14.9 to 8.5 and the rows of 15 to 20 um lie 4.4 um off a line instead of 3.6;
   turned (`fgneg`, -0.45) they fall to 2.8. The template also makes branching dearer: with it, a site joins
   a trunk beside it only when the hop is shorter than 0.06 of its way out; without it 0.15 (my arithmetic
   from the two factors and the gradients above).
3. **The demand sets how much blood, not how it is gathered.** With tissue sites 0.14 mm apart (`h_mac14`)
   7.1 mm2 cross the 1.2 mm circle instead of 9.9: supplying vessels 17.6, rows of 20 um and more on 1.2 mm
   11.1, and the side branches per mm fall to 2.5: fewer and thinner vessels, not fewer and wider ones.
4. **The order and the timing of the core matter little.** The foveal core fills last and from all sides
   (`macula_wave`), so every site first hangs outward; its channels settle after 1.3 mm of front advance in
   the median (`plastic_age_macula`). Three times that time (`pam4`) leaves the counts (rows on 1.2 mm 47.4,
   supplying 22.4): there is nothing better to select under rule 1. A core that opens at once (`wave0`)
   ends development on day 201 instead of 230 and puts more wide vessel at the zone (1.1 rows of 25 um and
   more on the 0.45 mm circle against 0.8).
5. **Width follows from flow alone, and straightness from the way on the plexus.** `geometry.diameter_um`:
   6 um at 0.035 mm2, 23.5 um at 0.485 mm2 (exponent 1/1.93 between them), then 1/3.69 for arteries and
   1/3.25 for veins, times the two calibre traits of the eye. In the macula a site stands for 0.0346 mm2, so
   a row of the table (`q_min` 0.07 mm2) has at least 3 sites (10.6 um in an eye of average calibre), 15 um
   are 6 sites, 20 um 10 sites, 25 um about 17. A vessel of 20 um has a bending length of 0.036 mm
   (`bend_100um` 0.40 mm, `bend_exponent` 1.5) and a straightening length of 0.08 mm
   (`straighten_diameters` 4): it keeps the corners of the plexus and is only pulled a little straighter.
   Halving the straightening (`geo_slack`, geometry only, the trees unchanged) moves the thin rows by 0.5 to
   1.0 um rms (15 to 20 um: 3.6 to 4.3 um) and leaves the straight rows aimed at the fovea at 13.6.

Two more rules act on what the labels count. The two systems avoid each other from `q_vessel` = 0.485 mm2
up, so thin twigs cross a vessel of the other system only where they had settled before it was a vessel:
of the 20.8 artery-vein crossings of a 3 mm field at the label cut of 15 um, 4.0 are left at a cut of 20 um.
And the look-ahead sweeps, which let a small trunk join a larger one, start at 0.5 mm2 (`carry_levels`):
below that nothing merges (not probed).

**What the node table cannot hold, whatever the rules**: a row is three tissue sites or more, and the sites
of the macula are 0.118 mm apart. Its thinnest rows (10.6 um) are the second order of histology (10.9 um
arterial, An 2020); the first order (8.4 um) and the capillaries are single sites and are not rows. A
supplying arteriole of the fourth order (31.5 um) can therefore have the order 3 in the table and drop two
orders at most along its course; "3.5 orders within 1.2 mm" (Yu 2010, abstract, counted up from the
capillaries by one reading) is out of reach of this mesh by one order and a half. And a trunk passes 8.5
sites per mm: about ten forks per 1.2 mm, the published number, are within reach of the mesh only if nearly
every site of a trunk bears a branch of three sites or more.
