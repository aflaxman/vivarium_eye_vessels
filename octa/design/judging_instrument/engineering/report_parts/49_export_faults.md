### 4.9 Faults, most serious first

1. **The slabs are not the device's** (4.4, 4.1). A segment belongs to one slab by the depth of its axis against two flat depths; the device's slab rule is a sentence in the preset that no code reads, so AngioVue, Triton and PLEX cut the same slabs; a layer model that changes over the field cannot be given. I gave it the designs' layers by moving every node in depth from outside.
2. **Wide vessels switch slab along their course** (4.1). A trunk whose axis lies below the boundary is in the deep slab only, whatever its lumen reaches: 39 to 40 % of the wide-vessel length of the field 6 mm from the fovea on two designs (AngioVue rule), and pieces of trunks on the disc. A device shows such a vessel in the superficial slab.
3. **What lies below the deep slab is dropped without a word** (4.4): no layer, no label, no count.
4. **The flow response is switched off in all six presets** (4.8). Speeds are read and not used; a lumen without flow is drawn at full brightness. Switching it on changes the healthy picture, so the presets would have to be fitted again.
5. **Slabs of one acquisition do not share their background** (4.2): correlation 0.002 where a device gives 1.
6. **Policy labels** (4.3): strokes too wide, so that every pixel fraction is 34 to 65 % above the public label; the thin label is the widest capillaries up to a fixed length, whatever the picture shows, and stays when the capillaries lose their flow; the deep label is not a ring round the zone; `visible_kind` gives 13 % of vein pixels to arteries.
7. **The presets exist twice** (4.4): the JSON file replaces 23 to 35 of the 84 values of each preset in the code at import; without the file other pictures come out and nothing says so.
8. **Labels are on the acquisition grid, the picture on the export grid** (4.3, 4.8): for a device that resamples (245 A-scans to 1,024 px) they do not fit.
9. **`Scene` keeps every noise-free layer signal it ever made** (4.4, 4.6): memory grows with every new beam width.
10. **The randomiser's promise about seeds does not hold** (4.2), and it varies neither beam nor black level nor grain (4.6).
11. **A new device cannot be given a preset without its real exports** (4.5, 4.8): 24 background numbers per device are fitted, not derived. No volume, no mean projection, no pattern with other numbers of A-scans and B-scans.
12. **`strengths` is a dict in which a misspelt name passes** (4.4); a field outside the network, depths in micrometres or an unknown kind go through without a message (4.4).
13. Memory of the labels with the fine grid at 6 mm: 2.3 to 2.45 GB for PLEX (4.1); 110 MB of label arrays per 3 mm scan (4.3).
14. Smaller: labels 1/8 px off; stream names hashed by a sum of character codes (anagrams collide); corrections for Pillow's fat drawing and a JPEG encoder make the bytes depend on the environment; the bench tests assert nothing; 281 lines to reflow; dead code (`slab_rule`, `thickness_um`); numbers written as the optimiser left them.
