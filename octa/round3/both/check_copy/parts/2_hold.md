## 2. The probe is the two stages when it is switched to be

Eight builds with my own driver (`code/cc_build.py`), each a fresh process with a hash seed of its own (411 to 418), on
fields that the stage did not use; compared by my own code (`code/cc_same_files.py`: md5 of the three data files, then
every column of both tables value by value with its dtype, NaN equal to NaN, and every array of the layer file).

| settings of the probe | field | held against | nodes | segments | layers |
|---|---|---|---|---|---|
| D `{"bed0": "before", "dead_wide": "leave"}` | eye 6003, 3 mm at the fovea | `combined/networks/eye6003_3mm_fovea` | the same bytes | 138,471 rows, the 10 columns that both have equal (the probe has `mended` more: 0 in every row) | the same bytes |
| D | eye 6007, 3 mm | `combined/networks/eye6007_3mm_fovea` | the same bytes | 134,128 rows, 10 columns equal | the same bytes |
| N `{"bed0": "none"}` | eye 6002, 3 mm | `dead/build/networks/eye6002_3mm_fovea` | the same bytes | the same bytes (127,655 rows, 11 columns) | the same bytes |
| N | eye 6001, 6 mm | `dead/build/networks/eye6001_6mm_fovea` | the same bytes | the same bytes (404,912 rows) | the same bytes |
| M `{"bed0": "mended", "bed0_order": "after", "dead_wide": "leave", "nfl": {"revive": true}}` | eye 6004, 3 mm | `nfl2/build/networks/eye6004_3mm_fovea` | the same bytes | 137,783 rows, 10 columns equal | the same bytes |
| M | eye 6001, 4.5 mm about the nerve head | `nfl2/build/networks/eye6001_4p5mm_disc` | the same bytes | 312,880 rows, 10 columns equal | the same bytes |
| D with `bed0_in_graph` "may_go" | eye 6003, 3 mm | the same as row 1 | the same bytes | 10 columns equal | the same bytes |
| N with `bed0_in_graph` "may_go" | eye 6002, 3 mm | the same as row 3 | the same bytes | the same bytes | the same bytes |

With the stage's nine fields: fifteen fields, three paths, nothing differs. What this does NOT show: anything about
the paths that only the probe has (order A with the mended removal AND the mended bed; order first). Those have nothing
to be held against; sections 1, 3 and 4 are about them.
