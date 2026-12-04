### 1b. The probe held again by the second agent: other fields, the path of the delivered pattern, the text

(Section 1 above is the first agent's text of 13:40, left as it wrote it; where it gives a range "seen", the range is of the
fields built by then, and the tables of section 2 hold the numbers of all fields. Its sentence "Not held: the delivered
pattern" is made good here.)

**Other fields than the first agent used** (`code/jc_hold.sh`; each build a fresh process with a hash seed of its own, 31 to
36; `code/jb_same.py` column by column; records in `rec/hold/`):

| settings | field | held against | result |
|---|---|---|---|
| D `{"bed0": "before", "dead_wide": "leave"}` | eye 6002, 3 mm at the fovea | `combined/networks/eye6002_3mm_fovea` (the prototype as delivered) | nodes the same BYTES; the ten columns of the segments that both have equal (143,623 rows; the probe has the column `mended` more); layers equal |
| D | eye 6001, 6 mm at the fovea | `combined/networks/eye6001_6mm_fovea` | the same (465,722 rows) |
| N `{"bed0": "none"}` | eye 6003, 6 mm at the fovea | `dead/build/networks/eye6003_6mm_fovea` | nodes, segments (375,792 rows, 11 columns) and layers the same BYTES |
| N | eye 6004, 3 mm at the fovea | `dead/build/networks/eye6004_3mm_fovea` | the same bytes |
| M `{"bed0": "mended", "bed0_order": "after", "dead_wide": "leave", "nfl": {"revive": true}}` | eye 6005, 6 mm at the fovea (26 pieces left standing in what is saved) | `nfl2/build/networks/eye6005_6mm_fovea` | nodes the same bytes; the ten shared columns of the segments equal (450,720 rows); layers equal |
| M | eye 6002, 4.5 mm about the nerve head | `nfl2/build/networks/eye6002_4p5mm_disc` | the same (297,070 rows) |

With the three fields of the first agent (taken over, not built again): nine fields, three paths, nothing differs. The path
of the delivered pattern (D), which the first agent had not held, is held on two fields.

**The switch of the order changes the order and nothing else**, by reading: `diff` of `field.py` against both stages shows
one call of `nfl.lay` with the same arguments in two places, chosen by `bed0_order`, and the flag `net.bed0_made`; with
`bed0` "none" or "before" no piece is flagged and both values of `bed0_in_graph` give `stays = (not drawn) & (bed == 0)`,
which is the two stages' line. `nfl.py` and `hashing.py` are the mended bed's files byte for byte. By building: paths D, N
and M above. What the two orders then give is no longer one network (section 2), so the order itself has nothing to be
held against but the text.

**The text is the code**, with one correction and five things that were not in it: `spec_steps_probe.md`, "Addendum of the
second agent" (items 9 to 13). The ones that matter for a decision:

- The bed reads what stands WHEN IT IS LAID, also for where it may land and what it keeps clear of: in order first the
  pattern's ties of bare tips come afterwards and nothing keeps them clear of the bed (item 9).
- Under F a tip that the bed tied can end bare (item 11; seen in eye 6701, section 5).
- In order first the name of a vessel of the bed (the column `link`) and the bed's own record in the description are those
  of the bed as laid, not as the removal leaves it (item 12).
- "Two passes" (the alternative of decision 1) is order after: where the rule of ears holds, a second removal has nothing
  to take.
