## 1. How common, how wide (task 1)

**What was built.** The prototype as it is (`proto0/`, the files of `octa/round3/combined/proto` unchanged; md5 in
`work/proto_md5_combined.txt`), 24 shaping eyes (6001 to 6008; 6901 to 6916, grown here), four fields each: 3 mm
at the fovea, 4 mm about (0.5, 0), 6 mm at the fovea (the three of the task) and 4.5 mm about the nerve head (added,
because the judges of the bed of the nerve fibre layer found the widest dead part of a development eye there). 96
builds, one process each (`code/census.py`, `code/q_census.sh`, `code/q_census_disc.sh`; records `census/e<eye>_<field>.json`).
The removal is watched, not changed: `wire.prune_dead` is wrapped and the graph it is given is copied before it runs.

**Two graphs from every build.** (a) *With round 1's bed 0*: the prototype as it is; the bed "stays" in the graph of the
removal. (b) *Without bed 0*: the links of bed 0 are left out of the copied graph, and the prototype's own removal, ties
of bare tips, courses and tables are run on it. That is a PROBE and equals a build in which bed 0 is not laid (bed 0 is
laid last and changes nothing of the other beds before the removal). (b) is the graph that the removal will see in the
package, where the bed is laid after it; every rule below was shaped on (b).

**Three counts beside each other.**
1. *The prototype's own record* (`growth.wiring` of the description): vessels left standing on no way in the built box;
   pieces left in what is saved. Lengths in the plane at the places of growth.
2. *My count of branches* (`code/deadlib.py`: the prototype's graph once more with its tree of blocks kept open). A
   *top branch* is a block that hangs on the live block, with all that hangs on it, or an island. For each: the diagonal
   of the box of all its vessels (its width), its vessels and length by bed, what it hangs on, and what the rule leaves
   standing of it (the vessels whose own branch is wider than 0.5 mm), in the built box, in what is saved and in the
   field proper.
3. *The second judge's rows* (`r2wiring.both_sides`, `ends_and_islands`, called unchanged on the saved files): vessels
   between junctions on no way in the field proper, a cut end at the edge of what is saved counting as joined to both
   sides; and the same over what is saved less a rim of 50 um, done as the judge of the mended bed did
   (`jm_saved_wiring.py`).

### 1.1 Without bed 0: by eye and field

Every field with something left in what is saved, or with a vessel on no way in the field proper by judge B's rows
(all other fields of the 96: nothing in what is saved, nothing in the field proper):

@@census_without@@

So, without bed 0: **8 of 24 shaping eyes hold a branch wider than 0.5 mm that the removal leaves standing in what is
saved** of at least one of the four fields (9 distinct branches: two in eye 6911). In five of them the part left is a
piece of bed of 2.0 to 3.3 mm (eyes 6003, 6904, 6911 twice) or 0.4 to 0.65 mm (6906, 6912); in three only the stalk of
the branch is left (6002, 6004, 6005: 0.14 to 0.30 mm; everything that hung on it was at most 0.5 mm across and went).
**By judge B's rows the field proper holds vessels on no way in 5 of 96 fields, of 4 eyes** (6003, 6904, 6906, 6911;
2 to 85 vessels, 0.46 to 6.78 mm). That is one shaping eye in six by the judge's row in these four fields and one in
three by the prototype's record; the judges found three of ten.

### 1.2 With round 1's bed 0 (the prototype as it is)

@@census_with@@

With the bed in the graph the same builds have next to nothing left: the bed's capillaries, which are never taken out,
carry the parts that are dead without them (in every 3 mm field 0.9 to 5.8 mm of the superficial bed lies on a way only
through bed 0: section 6.2). By the task's note the switch "revive" of the mended bed hid dead parts in the same way (I
did not run that bed); and it is why the specification could report 49 clean fields of 50.

### 1.3 The widths

@@census_widths@@

The tail falls about threefold per 0.1 mm: 190, 49, 11, 4 (and 6 between 0.7 and 0.8 mm, which are two branches seen
in three fields each), none from 0.8 mm on with a piece in what is saved. In the BUILT box every field has branches left
standing (0.4 to 11 mm per field, 60 to 82 mm per 24 fields), and 305 of 330 lie within 0.3 mm of the edge of the built
box (303 within 0.1 mm): dead because the box cuts them, up to 1.2 mm wide. Those are no fault: they are why the removal has a bound.
All nine branches in what is saved are of the superficial bed; eight hang on one node, one on one place of an artery.

### 1.4 Where the two counts differ (shown on cases, `code/dbg_tie.py`)

1. **A cut end at the edge of what is saved.** Eye 6911, 3 mm: the branch (41 vessels, 3.35 mm, 0.68 mm of it in the
   field proper) is dead in the built box, before and after the ties of bare tips; its box ends 2.4 um inside the edge of
   what is saved (y -1.8976; edge -1.9). One piece is cut there, the cut end counts as joined to both sides, and judge B's
   row has 0. The 4 mm and the 6 mm field hold it whole: 45 and 85 vessels. The judge's row is a lower bound at the edge,
   as its docstring says.
2. **The ties of bare tips.** They are made after the removal and take "the nearest node on which a vessel still stands",
   dead or not. Eye 6912: the 0.65 mm left standing hangs on one place of an artery; a bare tip is tied to it, and after
   that it lies on a way. Prototype's record 56 pieces; judge B 0.
3. **The last peel.** The prototype counts pieces before `assemble.tables` takes blind ends once more; a stalk that is
   left alone ends blind and is gone in the file (eyes 6002, 6004, 6005). Judge B counts the file.
4. **Units.** The prototype counts links and lengths in the plane at the places of growth; judge B vessels between
   junctions and lengths in space along the wavy course (4.14 mm where the record has 3.75 mm in the field proper).
5. **A mistake of mine, corrected** (log 08:50): my first count "over what is saved less a rim" moved the edge of what
   is saved and so lost every cut end (100 to 230 vessels "on no way" per field). It is now the judge's own way
   (`jm_saved_wiring.py`), and the eight records made before were made again.
