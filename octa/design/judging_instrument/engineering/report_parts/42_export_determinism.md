### 4.2 Determinism

Same tool, same scene.

- **Same call in two fresh processes** (different `PYTHONHASHSEED`): 82 of 82 arrays byte-identical (four pictures, four linear slabs, three noise-free signals, 71 labels on both grids).
- **Same seed after other work** (other seeds, a randomised acquisition, a defocused one with motion and a blink on the same `Scene`, another `Scene` of another preset): byte-identical. The network tables are untouched.
- **One slab alone** gives the picture it gives together with the others.
- **Different seeds are independent.** A field without vessels, seeds 1 and 2: 0.017 (superficial), -0.005 (deep), -0.007 (all beds); the 0.017 is the pit profile that both share in the mean, not shared random numbers. Speckle on wide vessels, seeds 7 and 8: 0.021 (13,515 pixels).
- **Slabs of one acquisition share vessels and speckle but not background.** On a field without vessels the picture of all beds correlates 0.002 with the maximum of the superficial and the deep picture: each slab draws its background from a stream of its own. A device cuts all slabs from one volume. This matters as soon as two slabs of one scan are used together (a method that removes projections, a network fed several slabs).
- **The randomiser does not keep its promise about seeds.** `randomise.draw` says that every draw is made whatever `amount` and population are, "so that a seed means the same scan at every setting". Of 200 seeds the motion factor differs between `amount` 1 and 0.5 in 32 and between the "clinic" and "healthy" rates in 39: the size of a tilt or a vignette is drawn only when its rate test passes, which shifts every later draw.
- Triton pictures go through a JPEG encoder; the bytes repeat on this machine, and whether they repeat with another JPEG library was not tried.
