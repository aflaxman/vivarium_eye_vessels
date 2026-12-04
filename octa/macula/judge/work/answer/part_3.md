## 4. The rules, by running the prototypes

`code/build_any.py` builds a field by a prototype's own `assemble.make` in a fresh process (hash seed, halo and
`flow` as given); `code/compare_fields.py` compares two networks with the anatomy judge's `same_tissue.compare`
(unchanged: a piece is the same when both ends agree to 1 nm; lumen to 1e-9 mm, kind, bed and role apart) over
the field proper and over field and margin, and byte for byte. Records: `out/rules_6001.json`,
`out/rules_6103.json`, `out/rules_6101.json`.

| | as specified | dissolve | branches |
|---|---|---|---|
| **The same bytes from two fresh processes** (eye 6001: hash seed random and 0; eye 6103: random and 3): node, segment and layer file | the same | the same | the same |
| **The same tissue in two fields, eye 6001**: 3 mm at the fovea in 4 mm about (0.5, 0); 3 mm about (0.137, -0.291) in that 4 mm field; the two 3 mm fields against each other (hash seeds 0, 4242, 11). Pieces without the same piece, with another lumen, with another label | 0, 0, 0 in the field proper (95,883 pieces) and over field and margin (155,155) | 0, 0, 0 (93,733; 153,065) | 0, 0, 0 (96,050; 155,912) |
| **Concentric, eye 6001**: both 3 mm fields inside 6 mm at the fovea (hash seed 77) | not built (the generator's own judge has it) | 0, 0, 0, field proper and field and margin | 0, 0, 0 |
| **An eye neither builder used, 6103**: the same three fields (hash seeds 3, 97, 1234) | - | 0, 0, 0 (75,859; 124,107) | 0, 0, 0 (74,536; 123,382) |
| **Eye 6101, where the builder of branches reports 4 pieces of the nerve fibre bed without a partner in one margin** | 0, 0, 0 in the field proper (72,814 pieces) and over field and margin (117,062), in all three comparisons (hash seeds 0, 4242, 11) | 0, 0, 0 in the field proper (75,728 pieces) and over field and margin (123,308), in all three comparisons | field proper: 0, 0, 0 (77,655 pieces). **Field and margin: 4 pieces of the nerve fibre bed of the 3 mm field at the fovea that neither the 4 mm field nor the other 3 mm field has** (of 126,587; at 1.87 to 1.90 mm nasal, 2 to 28 um inside the edge of what is saved); no other lumen or label. The builder's finding, reproduced |
| **Reach, by a smaller halo** (the halo beyond the margin is 1.0 mm by default; eye 6001, 3 mm at the fovea): halo 0.5 mm against 1.0 mm | field proper the same; of field and margin 28 and 30 pieces without a partner (either way), 52 other lumens, 3 other labels | field proper the same; 65 and 108 pieces, 36 lumens (deep bed 53 and 80: its landings) | field proper the same; 55 and 89 pieces, 15 lumens (nerve fibre bed 35 and 60) |
| halo 0.25 mm against 1.0 mm | field proper the same; margin 728 and 862 pieces, 307 lumens | field proper the same; margin 1,056 and 1,093 pieces, 318 lumens | **field proper: 1 and 14 pieces without a partner (nerve fibre bed and deep bed, up to 72 um inside the field) and 9 other lumens**; margin 1,149 and 1,181 pieces, 317 lumens, 12 labels |
| **Anything from a flow solve of one field**: built with the prototype's own solve (`flow=True`) against without | same pieces, lumens, labels (the tables then carry flow) | the same | the same |
| **Crossings of a drawn vessel with a drawn vessel of its kind** (my own exact count over field and margin, six eyes, `out/own_extra.json`) | 0 in every eye | 0 in every eye | 0 in every eye (about 5,000 pieces per kind and eye) |
| **Seconds and memory per 3 mm field** (one core at a load of 5 to 7; my 18 builds and the rule fields) | 12 to 21 s, 0.37 to 0.46 GB | 12 to 23 s, 0.37 to 0.45 GB (the drawn table about 1 s per eye) | 14 to 32 s, 0.40 to 0.49 GB (the plan 3 to 6 s in every process); 4 mm 32 to 45 s; 6 mm 34 s and 0.68 GB (dissolve 40 s, 0.64 GB) |

What this says, and what it does not:

- **Both candidates are the same tissue in the field proper of every field that was built, in fresh processes
  with other hash seeds, on an eye that neither builder had used as well.** Over field and margin dissolve is
  the same in every comparison too (three eyes); branches is not in one eye of three (6101: four pieces of the
  nerve fibre bed at the very edge of what is saved, where the generator alone has none): its branches move
  what the generator's bed of the nerve fibre layer does beyond the halo, as the smaller halo shows below. Three
  or four fields per eye are a demonstration, not a proof of a bounded reach (the harness says so of itself).
- **The reach of what is saved is the generator's, and it is larger than half a millimetre**: with half the halo
  pieces up to 0.12 to 0.27 mm inside the edge of what is saved change in all three builders. Dissolve changes two to three times as
  many pieces there as the generator alone, all in the deep bed (its six landings per pathway), branches in the
  nerve fibre bed; and with a quarter of the halo branches alone reaches into the field proper. With the default
  halo nothing differs. The note of 18:47 says the second version of the generator bounds its removal of vessels
  on no way at 0.5 mm: both layers have to be measured again there, with this test.
- **Reach of the layers themselves.** Dissolve: the drawn table is made per eye from the node table alone; a kept
  row needs its ancestors, a stem the rows along its own course (the longest stem is 202 um in the three eyes I
  measured, `out/own_extra.json`); read in `dissolve.apply`, not testable by fields. Branches: the plan of eye
  6103 made with ends within 7.5 mm and within 5.0 mm of the fovea (`code/reach_branches.py`): the 6,111 rows within
  2 mm and the 13,265 within 3 mm are the same; within 4 mm 10 of 23,906 have no partner and 118 another lumen.
  So what stands 2 mm away changes nothing and what stands 1 mm away changes lumens: the builder's own finding
  (eyes 6001 and 6101), reproduced on an eye it did not use. The reach is one to two millimetres, argued and not
  bounded.
- **Nothing is taken from a solve of a field** in either layer (run, and read: dissolve sizes a stem by the flows
  of the node table, branches by the demand of the tissue sites nearest its ends).
- **Names.** Dissolve uses no random number. But the kind of a venous pathway is drawn by the generator
  (`plan.eye_plan`) with a key that is the tissue site of the tip row or, where a tip has none, `terminals % sites`:
  the row number of the table modulo the number of sites. A stem that ends inside a segment of the node table has
  no site, so its kind hangs on its row number in the drawn table: the same in every field of an eye, but no name
  of anything the tissue has, and it changes with every parameter that changes the order of rows. Section 5.2
  has to name a stem's tip by the row of the node table on whose segment it lies. Branches names everything by
  lattice cells; it inherits the generator's one rule that asks venules in an order (deep cover).
- **A lattice is left in the ends of the branches** (`code/lattice.py`, `out/lattice.json`): the structure factor
  of the tips of one kind at the wave vectors of the chessboard is 0.50 to 0.67 of that of a perfect lattice in
  four eyes (all tips together: 0.30 to 0.38), where the tips of the node table and of dissolve give 0.0002 to
  0.03 and points without order 0.002 to 0.008. It is the period that section 5.1 of the specification already
  carries as its risk 20 for its lattice of places (0.45 to 0.59 there); here it sits in the ends of drawn
  vessels. Nobody has looked whether a picture shows it.

## 5. The fundus picture

`code/fundus.py`, `out/fundus.json`; the node table is the one I grew, not one a prototype holds. "23.5 um" is
the average lumen (2000 x radius over the calibre trait, a vein's also over vein-to-artery): a flow of 0.485 mm2,
the anchor `twig` of the engine's law of calibre.

| | dissolve | branches |
|---|---|---|
| Rows of 23.5 um and more of the whole eye that are in the design's plan with the same place, radius and type (bit for bit) and hang on the row of their parent; six eyes | all: 26,016 / 25,628 / 25,735 / 26,149 / 25,786 / 25,810 | all (the same six numbers); 1,289 to 1,380 of them are cut where a branch leaves, the point on the straight row to 9e-16 mm, the lumen the row's |
| The node table before and after the plan (checksum of x, y, parent, radius, vtype, flow, site) | the same | the same |
| Written networks, six eyes at 3 mm and eye 6001 at 6 mm: pieces of role 0 of 23.5 um and more that lie on no such row, or have another radius | 0 and 0 (2,748 to 3,432 pieces per 3 mm field; 10,962 in the 6 mm field) | 0 and 0 |
| Such rows wholly inside field and margin that are not covered over their whole length | 0 of 736 to 941 (3,013 in the 6 mm field) | 0 |
| Pieces of the design's own role of 23.5 um and more; the widest | 0; 23.1 um (a stem never begins at the cut or above) | 0; 18.0 um |
| What else of the node table is drawn (role 0 under 23.5 um, 3 mm field) | 0.34 to 0.61 mm/mm2: the rows of 15 to 23.5 um inside 1.2 mm | none |

**A drawing at the scale of the fundus picture** (`sheets/fundus_scale_eye6001.png`; 5.2 um per pixel, a pixel
is vessel when its centre lies in a lumen; eye 6001, 3 x 3 mm): the node table's rows of 23.5 um and more and
each network's drawn vessels of that calibre are the same picture, **0 of 18,760 vessel pixels differ, in all
three networks**. Drawn with every drawn vessel, the network as specified is the node table (41,817 pixels);
dissolve lacks 15,548 of those pixels and adds none (its stems lie on the node table's rows and are never
wider); branches lacks 20,771 and adds 14,847 that the node table does not have (its branches run where no row
of the node table runs). So the fundus picture of an eye, which a labeller draws from 23.5 um up, is untouched
by both; a drawing that went below that calibre would show stubs for dissolve and other small vessels than the
node table's for branches.
