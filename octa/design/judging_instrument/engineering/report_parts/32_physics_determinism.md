### 3.2 Determinism

`tools/determinism.py` on units_fovea3 with AngioVue 3 mm (two merged volumes), digests in `out/determinism/`.

- **Same call in two fresh processes** (different `PYTHONHASHSEED`): 101 of 101 arrays byte-identical (four pictures, the linear slabs, the noise-free signals, every label of three slabs, the event list).
- **Same seed after other work in the same process** (another seed, a randomised Triton acquisition): byte-identical. The network tables are untouched.
- **One slab alone** gives the picture it gives together with the others.
- **But a seed is one acquisition only for one value of `outer`.** With `outer=True` (needed for the "retina" slab) the superficial picture of the same seed is another picture: the noise fields are drawn for the whole volume, and a taller volume gets other numbers.
- **Different seeds are independent.** A field without vessels, seeds 1 and 2: correlation of the background 0.001, -0.004, -0.003 in the three slabs (92,416 pixels). Speckle on wide vessels, seeds 7 and 8: 0.027 (8,032 pixels).
- **Slabs of one acquisition belong together.** On a field without vessels the picture of all beds correlates 0.99 with the maximum of the superficial and the deep picture: they are cut from one volume, as a device's are.
