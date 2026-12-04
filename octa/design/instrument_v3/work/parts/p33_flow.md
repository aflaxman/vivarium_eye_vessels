
**As built.** `flow_alpha_per_ms` = 0 gives w = 1 for every piece, also for one whose speed is exactly
0: the response is off, and nothing is dark for want of speed; such pieces are still counted in
`segments_with_speed_0`, and the label `no_flow` marks them. A speed below 0 and a radius that is not
above 0 are refused by `flow_weight`.

**Since version 2.** A network that is made without the solve of flow (capillary specification 3: `flow=
False`, its default, and the only kind until its work package K is in) has `speed` NaN on every piece:
the instrument renders it saturated, counts the pieces, and writes a note into `scene.notes` that names
`meta["flow"]["solved"]`; 7.1 has the option of the data set command. On the raw volume the response of
wide lumens is saturated at the interscan times of that system: the normalised estimate of a wide vessel
is 0.2073, 0.2073 and 0.2102 at 5, 10 and 15 ms (raw volume check); for capillaries nothing was derived
again, and the constants of the table stay what they were: one published rate and one assumed speed.
