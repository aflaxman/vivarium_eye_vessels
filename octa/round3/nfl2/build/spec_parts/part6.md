## 6. Tests

Each was run in this stage on the fields named, with the judges' code where there is one (`jcode/`, unchanged). The port
should carry them as tests of the generator; the numbers of fields are what was built here.

1. **Nothing on no way in a field that holds the nerve head.** Judge B's rows (`jm_wiring3.py`) on the field proper of the
   4.5 mm fields about the nerve head of eyes 6001 to 6004: blind ends 0, islands 0, vessels on no way 0, one-sided parts
   0; and the same on every field built: [[A4_FIELDS]]. The generator's own check (1.13) finds 0 pieces off a way in
   every build.
2. **The same tissue in two fields.** Judge B's `same_tissue.py`, field proper and what is saved, both ways:
   [[SAME_LIST]]
3. **A field that cuts the nerve head.** [[CUT_LIST]]
4. **The same bytes** from two fresh processes with different PYTHONHASHSEED: [[BYTES]]
5. **The reach.** The field built with halos of 0.2, 0.4, 0.6, 0.8 and 1.5 mm against the default 1.0 mm, what is saved
   compared piece by piece: [[HALO]]
6. **The other beds are what they are without the bed.** A build with the bed switched off (length asked 0; a PROBE)
   against the delivered network, the second judge's `jm_other.py`: [[NOBED]]
7. **No piece of the bed inside a drawn lumen in space, none through a vessel of the superficial bed** (the second judge's
   `jm_through.py`): 0 and 0 in all fourteen delivered fields.
8. **No two pieces of the bed cross at one depth** (judge B's row): 0 in all fourteen delivered fields. (The first freeze of
   this stage failed it: two joins with moved landings crossed; 1.7, item 7.)
9. **No generator of random numbers, no pressure and no flow in the module**: read from the syntax tree and the code of
   `nfl.py`.
10. **Cost**: a 3 mm field in under 20 s and under 1 GB (here 10.1 to 12.4 s and at most 518 MB at loads of 4 to 5).
