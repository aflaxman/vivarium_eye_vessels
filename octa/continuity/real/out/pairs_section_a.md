## 8. Two acquisitions of the same tissue

| pair | what differs between A and B | pairs used |
|---|---|---|
| OCTAGON, Triton | A the 3 mm scan (9.4 um per pixel), B the 6 mm scan of the same eye (18.8 um) | 33 of 36 eyes (3 left out: correlation after registration under 0.6) |
| Cardiff, Triton | the same eye in two sessions weeks apart, both 3 mm, 9.4 um | 34 eyes, 74 pairs (one line per eye) |
| AROMA, PLEX Elite | A the 3 mm scan (10 um), B the 6 mm scan (12 um) 26 to 531 s later (median 61 s), both graded Good | 30 of 62 pairs (stopped for time) |
| the chain | seeds 1 and 2 of one network: the same simulated tissue, another speckle and noise, the same grid | 18 networks on each device |

A is the reference; B is brought to its grid (similarity and a quadratic warp, `code/pairs.py`). The found
inventory of pairs is in the log (08:42): the AROMA pairs are not named in the inventory of the data. In
reserve and not used: overlapping fields of OCTA-Mosaicking, the repeated B-scans of the MGH volume.

![what one acquisition shows and the other does not](sheets/chart_pairs.png)

### 8.1 Which share of the length is in one and not in the other

Superficial slab; "A not in B": the share of the length of the lines of A at 0.4 W that has no line of B
at 0.25 W within 15 um across, 0.75 px along and 30 degrees.

[[pairs:Two acquisitions|REGISTRATION::correlation of the pictures smoothed with 20 um; REGISTRATION::distance between the centre lines of the wide vessels (um); LENGTH OF A::length of line of A at 0.4 W (mm/mm2); LENGTH OF A::A not in B; LENGTH OF A::the same for B moved by 150 um (what is unmatched when B is another tissue); LENGTH OF A::A not in A sampled as B is (sampling alone); LENGTH OF A::A sampled as B is, not in B (the same sampling, another acquisition); OTHER CUTS::A at 0.4 W, B at 0.4 W; WHERE::lines of 0.4 to 0.5 W in A; WHERE::lines of 0.5 to 0.65 W in A; WHERE::lines above 0.65 W in A||deep]]

Deep slab:

[[pairs:Two acquisitions|LENGTH OF A::length of line of A at 0.4 W (mm/mm2); LENGTH OF A::A not in B; LENGTH OF A::the same for B moved by 150 um (what is unmatched when B is another tissue); LENGTH OF A::A not in A sampled as B is (sampling alone); WHERE::lines of 0.4 to 0.5 W in A; WHERE::lines above 0.65 W in A||superficial]]

Reading. Of the length of line that one real acquisition shows at 0.4 W, 23 % (PLEX Elite, a minute apart),
32 % (Triton, weeks apart) and 42 % (Triton, 3 mm against 6 mm) has no line in the other acquisition at
0.25 W; in the deep slab 31 % and 48 %. Another piece of tissue would give 75 to 83 %, the chain's two
acquisitions of one tissue give 8 to 17 %, and a scan against itself at the coarser pitch gives 14 %
(twice the pitch) and 3 % (1.2 times). Dim lines are missing more often than bright ones (0.35 to 0.55 of
the lines of 0.4 to 0.5 W against 0.11 to 0.27 of those above 0.65 W); the brightest lines cannot be absent,
so their 11 to 27 % is what registration and the method lose in the real pairs (the chain: 3 to 10 %).

What an error of registration adds, and the chain's own counterpart of a 3 mm and 6 mm pair:

[[pairs:The chain: two seeds|::seed 1 as it is, seed 2 sampled as the 6 mm scan is; ::both seeds sampled as the 6 mm scan is; ::seed 2 moved by one pixel; ::seed 2 moved by two pixels; ::another tissue (seed 2 moved by 150 um)]]

One pixel of error everywhere adds 4 points to the chain's 11 % on the Triton, two pixels 31 points. After
registration the centre lines of the wide vessels of the real pairs lie 8 to 10 um apart, where two
acquisitions that need no registration give 3 to 5 um: an error of about one pixel in places. So the
error of registration is worth some points of the real 23 to 42 %, not the most of it, and 8.2 takes it
out for the long stretches. The chain's own "3 mm against 6 mm" (seed 1 as it is, seed 2 at the 6 mm
pitch) leaves 17 % unmatched where OCTAGON leaves 42 %.
