## 6. Randomness, independence of the field, variation between eyes

### 6.1 Randomness fixed in the tissue (from growth)

- `seed_key(seed)`: the first 64-bit word of `numpy.random.SeedSequence(seed)`, so that seeds
  of any length are different eyes (the prototypes take the seed modulo 2^63 or 2^64).
- `hash_u64(key, stream, *keys)`: h = mix(key xor mix(stream)); for each integer key k: h =
  mix(h xor mix(k)); mix is the finaliser of splitmix64 (z += 0x9E3779B97F4A7C15; z = (z xor (z
  >> 30)) x 0xBF58476D1CE4E5B9; z = (z xor (z >> 27)) x 0x94D049BB133111EB; z xor (z >> 31)).
  `hash01` = (h >> 11) / 2^53. `hash_normal` = the inverse normal distribution function
  (`scipy.special.ndtri`) of hash01 clipped to [2^-53, 1 - 2^-53]: one hash and one compiled
  routine per number, as units makes its normal numbers; growth takes two hashes, a logarithm
  and a cosine of numpy, whose last digit can depend on the processor.
- `lattice` returns the points (n, 2) that fall in the box and the two indices of the cell of
  each (3.1, step 1). `square_lattice` does the same for a square lattice turned by an angle
  about the origin: cell (i, j) stands at pitch x (i + 0.5, j + 0.5), turned, and is displaced
  by up to `jitter` pitches (uniform in the disc, as in `lattice`: radius jitter x pitch x
  sqrt(u_1), direction 2 pi u_2).
- Keys are identities of the tissue and nothing else: the indices of a lattice cell at absolute
  coordinates, a tissue site with the type of its vessel, the pair of cells of an edge, the
  20 um cell of a crossing, the number of a centre of the ring. Never a row number of the node
  table (growth keys feeding places and crossings by row: a renumbered table gives other
  draws) and never a floating-point number.
- A noise "of a to b mm" is sqrt(2 / 24) times the sum over 24 waves of cos(2 pi (x cos psi +
  y sin psi) / lambda + phi) at absolute coordinates, psi and phi uniform in 0 to 2 pi and
  lambda log-uniform between a and b, all three hashes of (key, stream, wave number) (the form
  of units; unit variance). A noise of several components has one stream for each. It is
  evaluated element by element, not by a matrix product, so that a place gives the same number
  wherever it stands in an array.
- No generator of `numpy.random` is made or used.
- One stream per use, never reused. `tissue.STREAMS` gives each a number, in this order from
  0: `traits`; `ring_noise`; `ring_cells`; per bed 1, 2, 3: `cells`, `cell_keep`,
  `cell_priority`, `cell_thin`, `patch`, `depth_noise` (18 streams); `sleeve_ragged`;
  `rpc_cells`, `rpc_keep` and `rpc_priority` per sheet (9); `rpc_length`; `rpc_join`; `places`;
  `place_move`; `place_pair`; `venous_kind`; `collecting_foot`; `collecting_priority`;
  `crossing`; `swing_side`; `warp_x`; `warp_y`; `lumen`; `edge`; `strand`; `pathway` (47 in
  all). Where one use needs several numbers of one key (the two of a lattice point, the four
  of a centre of the ring, the two directions of `place_pair`), the number of the draw is the
  last key. A new use gets a new name at the end.

### 6.2 Independence of the field

- Per eye and independent of any field by construction: traits, layers, the outline of the
  ring, the cut, the fields of 3.2 (steps 1 to 3), pathways and their kinds, places, ties,
  collecting venules, demands, tree flows and pressures.
- Per field: the meshes, which junction a place is put on, the arterioles and venules inside
  the deep bed, the links of bed 0, courses, lumens, the solve. Every rule has a reach: cells
  about 0.4 mm in the macula and at most 1 mm (3.1); radial capillaries 1.1 mm (three passes
  of half the longest capillary); small parts 0.5 mm; a place to its junction 0.4 mm; cross
  vessels six vessels; arterioles and venules of the deep bed 0.18 mm along the mesh; links
  0.12 mm; courses two vessels; parts without a way 0.3 mm from the rim; the solve about the
  distance between draining places. The network is built on field + margin (0.4 mm) + halo
  (1.1 mm; growth builds 1.15 mm beyond its margin) and saved on field + margin. `halo` is a
  parameter, and test 47 says whether it is wide enough, on three fields.
- Two things are not bounded by the halo and are reported instead of hidden: a place that
  finds no junction within its reach (5.1, item 5: `places_far`), and a part of a bed without
  a root on a vein that reaches from the rim of the built region into what is saved (3.2,
  step 8: `unsolved`). Neither occurred in the rig.
- A network saved for a small field is, piece for piece, the part of the network of a larger
  field (1.2, rule 3).

### 6.3 Variation between eyes

From the engine: landmarks, the zone it keeps free, calibres, the demand of the macula. From
2.3: the pit and its floor, the critical thickness, the scale of the layers and of the nerve
fibre layer, capillary density overall and per bed, capillary lumen, the capillary-free zone,
total flow. From the tissue: every pattern. A wider zone is asked for through layer parameters
(*t_crit*); the zone can widen without the layers changing, as in units. A local change that
no number expresses (a region without capillaries of one bed) is asked for with a subclass of
`Layers` (1.1), from which the plan and the field are both made: the places of that bed in the
region then do not exist, and the network is in place outside the reach of the rules above,
which is what the engineering judge found in mesh and not in growth.

