# Note from the coordinator, 3 December, 13:11 UTC

New evidence since your task was written. All of it is one agent's work and not verified yet (a blind panel
and an independent check of it are still to come); treat it as that.

## 1. The thin-twigs experiment has closed its measurements (octa/twigs/log.md, section "Closing"; code/README.md)

- Its recommended rule is `T6+T3@20`: every drawn piece below 20 um of lumen (in an eye of average calibre)
  keeps its lumen, its base and its tips and gets a tissue-fixed meander of 8 um (rms) at wavelengths of 150
  to 400 um (T6); a twig that serves no superficial bed, and on which nothing superficial hangs, leaves the
  superficial slab within 60 um of its base (T3). Labels stay at the specification's cut of 15 um. It costs
  nothing in flow and nothing in the same-tissue test, and takes a quarter of the excess of straight vessels
  aimed at the fovea. Code: `octa/twigs/code/twigs.py` (`apply(net, "T6+T3@20")`).
- Its advice to a design: apply the rule to the drawn pieces BEFORE the capillaries are laid and BEFORE
  crossing vessels are separated in depth (it needs only the node table and the layer model). Applied after,
  it moves about half a crossing per eye into another vessel's lumen and lets 2 to 3 % more of the twig
  length touch a capillary that is not joined to it.
- What this means for the combined prototype: let every drawn piece pass through ONE function before the
  beds are laid and before crossings are separated (the identity for now), so that the rule can be switched
  on by an argument of the builder (off by default: the round 2 designs are judged without it, and the rule
  is not verified). T3 asks whether something superficial hangs on a twig: answer that from the plan of the
  eye, not from the network of one field, so that two fields cannot answer differently. If time allows,
  build the eyes 6001 to 6004 once with the rule on and run the same-tissue test on them; say what it did
  to your wiring. This is second to everything in your task.
- What the experiment says is NOT yours to mend: the rest of that tell lies in the node table of the eye
  (27.6 rows of 15 um and more cross the circle of 1.2 mm radius where a real picture shows about 15 vessels
  that stand out; the vessels of 20 um and more are straighter than real ones). Do not try to hide drawn
  vessels with the pattern.

## 2. How even a bed is

The same experiment measured how much the brightness of a bed varies between the capillary lines that cross
a circle about the fovea (its counter, `octa/twigs/code/spokes.py`, reports the local bed's median and robust
SD): real Triton 0.078 of the wide-vessel level, real AngioVue 0.097; lobules 0.085; fitted 0.055. In the
even bed of fitted twice as many thin twigs stand out as in lobules (41 % against 19 % of those below
15 um). So an uneven bed is part of the look and it can be measured: hold the combined prototype to the real
spread with that counter (render through octa/round3/render_v1, form "loss" as the experiment did, and form
"all"), beside sprouts as delivered.

## 3. What strikes the eye on the experiment's sheets (my own look; octa/twigs/sheets/lobules_6001_triton_3mm_marked.png)

In the middle 1.2 mm a real Triton slab shows capillaries as chains of dots with gaps, and a rendered one
shows smooth unbroken lines of even width. That is the renderer (it is being worked on), not a pattern: do
not break capillaries in the network to imitate it, and do not judge a pattern by it.
