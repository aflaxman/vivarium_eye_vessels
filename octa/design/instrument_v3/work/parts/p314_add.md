
**The built core, measured** (`docs/model.md` of the branch, its table "what a scene and a scan cost":
the test that builds a dense network of four capillary beds under two wide vessels, four runs on a
machine of four cores at a load of 4 to 9; processor time, and in brackets the time by the clock):
`angiovue_3mm`, 94,305 pieces in the field: scene 1.1 to 1.4 s (1.2 to 2.5 s); the first scan of a scene
with all slabs 4.7 to 4.8 s (4.9 to 11.0 s; it computes the cells under the beam, which the scene then
keeps); every further scan with the same beam 0.3 to 0.4 s (0.3 to 0.7 s); the measures of one picture
0.9 to 1.0 s (1.0 to 2.1 s); peak of the process 391 to 393 MB. `plex_6mm`, 379,877 pieces: 3.1 to 3.4 s
(3.1 to 8.0 s), 7.9 to 8.7 s (8.3 to 20.6 s), 0.5 to 0.7 s (0.5 to 1.5 s), 2.5 to 2.7 s (2.5 to 7.0 s),
679 to 703 MB. (The last check, at a load of about 4, had 4.2 to 4.5 s and 5.2 to 5.4 s of processor time
for the two first scans: other jobs move processor time too, only less than the clock.) So the occupancy
is vectorised as this section asked, a scene costs seconds where the table above has 12 to 96 s, and the
cells are kept sparse (1.2): the limit of 2 GB holds with room on every preset at the fovea. The cost of
a data set (below) is then smaller in its scene term by an order of magnitude; eye and network dominate.
Not measured: the labels (T-A17), the composition of package 6, displaced sampling. One reading of the
bench is costly by itself: the widening by Otsu's threshold takes 0.09 GB per mm2 of field above what
the process holds (0.8 GB at 3 mm, 3.2 GB at 6 mm).
