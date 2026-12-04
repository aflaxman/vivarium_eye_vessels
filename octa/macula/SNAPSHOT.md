# The bed generator this study builds on

`bed_proto_snapshot/` is a byte copy, taken on 3 December at 15:28 UTC, of the prototype of the combined
capillary pattern as its builder delivered it at 15:14 (`octa/round3/combined/proto`; design in
`octa/round3/combined/design.md`, the builder's own account in `octa/round3/build_combined_result.json`).
The original goes on changing (a refining stage follows its judging); this copy does not. Checksums of its
Python files: `bed_proto_snapshot.md5`.

What its builder says of it, not yet checked by a judge: the rules hold (the same tissue in every field in 36
comparisons, hashes only), the wiring holds (no vessel without a way, beds in one piece), the flow does not
(68 mmHg needed at the arterial roots where the tree has 47; speeds uneven); 90.5 % of the places where
the beds are fed lie on arteries under 15 um, because a sleeve keeps capillaries away from arteries of
20 um and more; the bed of the nerve fibre layer is still round 1's. Every drawn piece passes through one
function, `field.drawn_pieces` (the identity), before the beds are laid.
