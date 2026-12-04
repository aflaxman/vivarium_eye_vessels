## Where a network does not hold what a measurement needs, and how the judge read it

- **Layer borders.** 'mesh' and 'units' write them beside each network on a grid
  (`PREFIX_layers.npz`). 'growth' does not deliver them with a network: the judge used an unchanged
  copy of its layer model (`layers.py`) with the landmarks of the eye, grown by the judge. The
  layer model of 'growth' does not return the thickening under wide vessels that its beds have
  (node column `lowered`); where that matters the lowering is taken off and the row says so.
- **Which vessel connects beds.** 'mesh' and 'units' label connecting vessels 4. 'growth' cuts a
  vessel between two beds in its middle and labels each half with its bed (only collecting
  venules are 4). The judge therefore reads a vessel between two junctions whose pieces carry
  two bed labels as a connecting vessel, the middle 70 % of its step in depth as the
  connecting part (`wiring.py`), in all three designs alike.
- **Pressure.** 'mesh' and 'growth' give a pressure at every node of the design. 'units' gives
  one at 12 to 15 % of the capillary nodes, so "does blood run down the pressure" could be
  checked on 38 to 111 vessels of 'units' only, against 40,000 to 340,000 in the others.
  The venous pressures of 'units' are 0 to 6 mmHg: its pressures are relative to its drains.
- **Flow of the drawn vessels.** 'growth': the flows of the node table, scaled. 'mesh': arteries
  as the node table, veins solved with the beds. 'units': the terminal twigs solved, the rest
  the node table's flow moved to the terminals. None is in balance with its beds (section 7).
- **Pathways.** No network marks what An 2020 counts (an arteriole or venule of the third
  order with what hangs on it). The judge counts the parts of the drawn trees thinner than
  20 um where they leave a vessel of 20 um or more: 6.6 ± 0.9 feeding and 7.2 ± 1.0 draining
  per mm2 in the parafoveal ring of the eight node tables. With a threshold of 15 um they are
  8.0 ± 0.5 and 8.4 ± 0.9, with 24 um 5.0 ± 1.1 and 5.3 ± 1.5 (11 and 9 to 10 are measured),
  so by no threshold does the node table hold too many pathways: it holds too many thin twigs
  per pathway. The lists of pathways in the descriptions of the networks were not used.
- **Collecting venule.** A place where blood of the deep bed leaves it through a vessel labelled
  vein of 10 um or more. The designers' own lists were not used; the counts agree with what
  they report to about a tenth.
- **Chan's field.** Its size is not in the source (0.64 mm in sister papers, 0.5 mm by another
  reading). A window of 1.0 mm is used for the table because loops that touch the border are
  lost and a small window loses the large ones; the 0.64 mm window is in `m1.json` and
  `many.json`. Chan measured 6 to 9 loops per specimen chosen by eye; the judge measures all.
- **Depth of a bed.** By label, and without labels as the source found it (maxima of the depth
  profile). Lavia's depths are of a device, in steps of 6 um, and carry 10 to 20 um of error.
- **Nerve fibre layer under 27 um** does not occur in the disc field of any design, so the
  threshold of 17.9 um cannot be tested there; the temporal-superior field of 'mesh' has a layer
  of 26 to 29 um and holds some of the bed, that of 'units' 9 to 11 um and none, that of
  'growth' 12 to 23 um and some at 4.5 to 5 mm.
- **What a grader sees.** No network holds it. The rows of section 8 give counts by lumen:
  on the ROSE-O labels nine in ten marks lie on a vessel drawn 3 pixels (30 um) wide or more,
  and the labelled vessels of that width have 4.4 mm of length per mm2, which is what the node
  tables have in vessels of about 15 um and more (3.4 to 4.5 mm/mm2 in eyes 57 and 2001).
- **Many eyes.** The zone statistics of 300 eyes ('mesh', 'units') and 60 eyes ('growth') were
  made with each design's generator without growing the eyes (as the designers did) and
  measured by the judge; the landmarks taken without growth were checked against the grown
  eyes 2001 and 57 and are the same. 'mesh' measured 208 grown eyes; that was not repeated.
- **The judge's copies of the prototypes** rebuild the delivered 3 mm network of eye 2001
  number for number in all three designs (`m9b.json`), so the fields of the further eyes of
  'mesh' and 'units' are what the designers would have delivered.
- **Limits of this judging.** Two delivered eyes and six more; one field per place. Nothing here
  was looked at through an instrument, so nothing is said about how a slab looks. The flow
  columns were taken as given and checked for balance and direction, not solved again.
- **Flow per capillary** is given per vessel between two junctions (mean over its pieces),
  for capillaries by calibre outside connecting vessels. The source's "flow" is red-cell speed
  times the cross-section of the cell column, so flow and red-cell speed are one measurement;
  both are given.
