## D193 (31 Dec, 09:15Z) third 3D training test, written down before any network is trained (S/t3c)
Question: does training on scans with the measured false echoes help on the one real volume? Two arms, same eyes, same seeds: E (depth_scan as is), N (far=near=0: no echoes).
Eyes with the vessels of IN_DEPTH (r4): training 507-518, setting the threshold 519-520, test 531 533 534 535. Grid: share of the way ILM to EZ (weave.simulated), rows 10.5 um.
Same small 3D U-Net (16/32/64), 3,000 steps, three seeds an arm if time allows (else two). Windows of 80 of 110 depths at a random offset, so that the depth is not given. Beside them: one threshold on the smoothed signal, set on 519-520.
Read: (1) simulated test eyes: overlap (Dice) with the truth, one-voxel ring left out, in all / deep part under wide vessels. (2) REAL, no labels: share of voxels marked at .75 to .95 of the way, where a healthy retina has no vessels, under wide vessels and beside; (3) REAL: share marked in the deep slab under wide vessels over beside; the simulated truth has the same ratio of its own.
Each at the threshold set on 519-520. CAUTION: the echoes were fitted on that same real volume; no claim about other eyes. No picture of the real volume leaves the machine.
Page: version 1798707568-9e1b (08:59Z), 126 earlier updates; local copy page158 (ed2.py).
