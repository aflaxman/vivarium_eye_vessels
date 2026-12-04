### 3.9 Faults, most serious first

Each was seen in a run or read in the code, as the section named says.

1. **Labels do not follow displaced B-scans, and nothing says so** (3.3). In displaced rows the label lies where the vessel is in the eye, up to 3.9 px from the picture in my enlarged test; at nominal settings about six lines per volume, by up to 1 px (Triton) or 3 px (AngioVue).
2. **Picture and labels disagree on which vessels are in a slab** (3.3). The picture takes the lumen from the volume, the labels sort a segment by the middle of its axis. In the field 6 mm from the fovea 51 % of the bright wide-vessel pixels of the superficial picture have no lumen label.
3. **"Visible" does not know the noise** (3.3). One threshold of 0.08 of the plateau for every slab and scan; in the deep complex 59 % of the centre line that is labelled visible is not above the noise (Dice with a threshold detector 0.49).
4. **The floor of the volume at 205 um** (3.1, 3.4). On the disc field 8 to 18 % of the segments lie below it and are not drawn, and where a slab lies below it the picture is black with a sharp edge (51 to 62 % of the deep-complex picture on one design). No message.
5. **The response table** (3.4). Labels need five renders of straight vessels per preset; the function that makes them also measures an Otsu width that the table does not use, which is more than half of the time and nearly all of the memory (1.6 GB at 3 mm, 4.6 GB at 6 mm, 6.1 GB if a rendering is held meanwhile); the cache lies beside the code and goes stale without a word (three of the six delivered tables were stale); the randomiser changes the preset in nine draws of ten, so that every scan needs a table of its own or gets labels up to 3.5 um wrong in width.
6. **One-pixel line labels half a pixel off** (3.3): centre lines and the thin label lie 0.46 to 0.60 px up and left of their vessels.
7. **`labels.make` asks for the field centre a second time** and returns empty labels without a word when it is left out for a field away from the fovea; the zone "as graded" marks 39 % of such a field (3.4).
8. **Label policies** (3.3): no policy for the ROSE-1 deep label; the thin label lacks the wide vessels' centre lines; the thick label is 17 % short in area and 29 % in length; strokes of the large-vessel label one pixel too wide; `kind` gives 22 % of artery pixels to capillaries and there is no label of artery and vein lumen.
9. **Cost without need** (3.7): three quarters of every acquisition is geometry of the eye that is computed again for each acquisition; the result of `render` keeps 259 MB of volumes alive.
10. **A seed is one acquisition only for one value of `outer`** (3.2).
11. **No check of input** (3.4): a field outside the network, depths in micrometres, a signed speed or an unknown bed go through without a message (section 3.4 has what each does).
12. **Scan patterns that are not square** give a picture of the wrong shape and labels that fail (3.8).
13. **The randomiser** has no measure of "how much", leaves the seeding to the caller, and its spread is not that of real pictures in several statistics (3.6).
14. Smaller: correlated noise wraps round the picture edge; the scan box is half a fine sample off when even; the bench tests compute numbers and assert nothing; no README; 202 lines to reflow; a slab that a device's rule leaves almost without vessels (PLEX deep on two designs) is not reported.
