# Note from the coordinator, 3 December, 12:28 UTC

Read this when you next look at your folder. Nothing here changes your task; four things to take into the
report.

1. **Two solves of the same networks disagree on the speed, and the report has to say how they relate.**
   The anatomy judge of the round 2 judging solved the 3 mm network of eye 6001 of each design with the
   solver and the boundary conditions of the capillary specification (section 5): mean red-cell speed in
   capillaries 1.08 mm/s (lobules), 0.94 (sprouts), 0.71 (fitted), 0.65 (round 1 units); SD over mean 0.9 to
   1.4; 7 to 13 % of the length nearly at rest. Report and code:
   `octa/round2/judging/anatomy/report.md` (its flow section) and the scripts beside it.
   Your log (entry "Red cells at the branches") has a *median* of 0.46 (lobules), 0.42 (sprouts), 0.26
   (units) with the designs' own boundary conditions. Mean against median explains part of it, the boundary
   conditions perhaps the rest. Say in the report which boundary conditions each solve used, give mean and
   median by both for the same network, and say which is the right one for the instrument's flow response
   (the specification's D6 reads speeds; the judging will be told what you find).

2. **The time stamps of your log.** The entries headed 12:40 and 12:55 were written before 12:21 by the
   clock of this machine (`date -u`). Read the clock for every entry, and correct those two.

3. **The renderer of the judging is delivered** (`octa/round2/judging/render/`, README.md first). Its loss
   step can be exchanged: `build_scene(net, device, weights={"name": w})` takes one weight from 0 to 1 per
   row of the segments table. A mechanism that is a fixed weight per segment can be handed to it as it is.
   A mechanism that is new in every repeat (trains of red cells) cannot. For whichever mechanism the
   evidence carries, the report should end with what a renderer has to do, exactly: the function to call or
   the lines to port from `code/chainm.py`, its parameters per device with the values you would start from,
   what it costs per picture, and which of your real-picture targets it then meets and misses. A colleague
   will bring the renderer up to date from that section alone.

4. **Development parts only**, as before: Giarratano regions 1 to 30, the ROSE-1 training folder, no
   OCTA-500 for anything that shapes the model; no ROSE picture in any sheet outside
   `octa/restricted/_sheets/`.
