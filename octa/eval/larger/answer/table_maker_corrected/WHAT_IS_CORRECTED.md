# The corrected tables of E35: what differs from the build's tables, and why

`results.md` and `results.json` in this folder are written by `../code_corrected/lg_tables.py` (SHA-256 `d12c04c4f7b7610564a4498deddf871dbf6e228f5d45c8f60aa8ba02d98f7d16`), a copy of the build's table maker `larger/build/code/lg_tables.py` (SHA-256 `eaae0ac0f91e4a89384cb42a3b9fbbaad64830eec985e05b0a1956f0fee7d39c`) with one function added and three comparisons changed (`../code_corrected/lg_tables_correction.diff`), from byte-for-byte copies of the 190 records and of the addendum (`57f770944a18...`). Neither the records nor the build's code were changed. Validation part of OCTA-500, five labels, large-vessel label, 0.12 and 0.47 million parameters; prototype pictures; no number goes into a README.

**What differs: two lines, the marks beside R6.**

| | the build's `results.md` | here |
|---|---|---|
| R6, `unet` | marks: OTHER WORD AT EACH RUN'S BEST THRESHOLD, THIN | no mark |
| R6, `unet_w32` | marks: THIN | no mark |

Every number, every word and every other mark is the same (the JSON differs in five values: these two lists of marks, the clock, and the path and the hash of the table maker).

**Why the build's marks are wrong.** Rule R6: 'Trained out to within half a point if |E| < 0.005; otherwise every gain at that size carries AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY E.' The marks stand 'beside a word' where the same rule gives another word on the wider grid, at each run's best threshold, or without one validation eye (addendum, section 4 and section 10, point 9). The table maker writes the value of E into the carried sentence ('... MOVE BY +0.0176') and compares whole sentences, so a reading in which E is +0.0175 counted as another word. In every one of the twelve other readings of each size the from-scratch arm is NOT trained out, as in the reading (E of the small network +0.0162 to +0.0201, of the wider +0.0219 to +0.0256; the line is 0.005): the word is the same, and no mark stands. The corrected copy compares the sentence without its number.

**What it does not touch.** The marks decide nothing. R1 and R2 use E as a number, not as a word: every word of R1 to R6 is unchanged, and so is the mark beside Q1 (OTHER WORD AT EACH RUN'S BEST THRESHOLD). The build's planted tests of the tables (25 checks on made-up records) hold on the corrected copy as on the unchanged one. A second computation by separate code (`../an_second.py`) agrees with the corrected tables in 2,772 numbers, 443 words and 758 flags and marks (`../compare_with_the_corrected_tables.json`); its own tables are `../tables.md`.
