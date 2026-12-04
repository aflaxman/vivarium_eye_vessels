# The three capillary designs, measured by one judge with one code

Written 2026-12-03 by the anatomy judge. Every number below was measured by the judge's own code
(`anatomy_code/`) on the networks that the three designers delivered, the same code for all three.
No measuring script of a designer was used and no number of a designer is repeated here as a
measurement; where a designer's own number is quoted it is marked as a claim. A running log of
what was tried, in order, is in `anatomy_log.md`; all numbers per network and per eye are in
`anatomy_work/*.json` and the rows of the table in `anatomy.json`.

## How to read the table

- **The networks.** Each design delivered five networks: 3 x 3 mm at the fovea of eye 2001 and of
  eye 57, 6 x 6 mm at the fovea of eye 2001, 4.5 x 4.5 mm on the disc of eye 57, and 3 x 3 mm at
  6 mm temporal-superior in eye 2001. The judge copied them once (`anatomy_work/snapshot`, with
  md5 sums; no file of a designer changed afterwards).
- **Eight eyes.** Two eyes cannot carry a table, and eye 2001 is by its own designer's account
  an unusual eye (sparse capillaries, wide calibres, in 'growth' a capillary-free zone 2 SD
  below the mean). So the macular measurements were repeated on eight eyes: 2001, 57 and
  seeds 1 to 6. For seeds 1 to 6 and 57, 4 x 4 mm fields at (0.5, 0) were used: 'growth' delivered
  them (`growth/networks/more`); for 'mesh' and 'units' the judge built them with unchanged copies
  of the prototypes (`anatomy_work/build`, md5 of every file recorded), after checking that the
  copies rebuild the delivered 3 mm network of eye 2001 number for number. "Mean ± SD of 8 eyes"
  means these eyes; the SD is the spread between eyes, not an error of the mean.
- **Drawn vessels.** The rows of the node table (role 0 in all three designs; checked against
  eyes grown by the judge: in 'mesh' and 'growth' identical to the last digit, in 'units' cut into
  12 um pieces within 0.5 um of the table). Everything else is "of the design".
- **Capillary.** A vessel of the design with a lumen under 10 um (the definition of Chan 2012).
  The label `kind` is not used for this, because the three designs label differently (for
  example 'growth' labels a widened capillary as arteriole or venule from 8 um).
- **Bed.** The label `bed` of the network. Where a source defines a network as a slab in depth
  (Chan 2012), the same quantity is also given by depth, using the layer model of the design.
- **Nearest.** The design whose numbers lie nearest to the target (mean relative distance over
  the numbers of the row, zero inside a target range). Two designs within 2 points are both
  named; "none stands out" means all three lie that close together. "Nearest" is not "right": in many
  rows all three miss. It is a reading aid, not a score, and the rows are not of equal weight.
- **Targets** are those of the verified research tables (`research/plexuses_verified.md`,
  `research/depth_flow_verified.md`), with the source named in the row.
