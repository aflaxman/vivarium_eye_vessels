# Note from the coordinator, 4 December 2026, 09:04 UTC

To work package C2, to the integrator of wave 2, and to H1 and H2 of wave 3.

The specification has an entry 6 at the end of section 9.0 ('What work packages E and F passed on'). In short:
- THE INTEGRATOR OF WAVE 2 changes four functions of `layers.py` (`vessel_depth`, `bed_depth(1)`, `blend`,
  `bed_length`) to the prototype's order of operations, by F's recipe (class `InItsArithmetic` in the scratch
  directory port_f_work/common.py), with a test; without it the depth column is not the prototype's bytes and
  Q1 of the checkpoint cannot hold. Then F's substitution must save the three reference networks byte for byte.
- C2 takes F's reference plan and reference layers (port_f_work/common.py: `Fed`, `reference_layers`;
  against_the_prototype.py, substitute_fields.py) into tests/reference, so that fields.py is held to the stage
  records by a test. D's two scripts (port_d_work) hold the same for the plan.
- H1 and H2: piece names are not unique (number strands with `beds.chains`); a piece of `Drawn` runs from its
  row to the parent and a network piece the other way; `assemble.courses` of the prototype reads the outline
  with np.interp(period=2 pi); the tangent of a drawn vessel is computed in `places`.
- Kept as the prototype has them up to the checkpoint, for the review afterwards: the constants of
  `lumen_clip` in `grow_bed`; two places at one point being one node.
- The notes of 05:15 (memory), 05:50 and 06:44 stand.

## Added 10:34 UTC: for the integrator of wave 2, after work package G returned (wip/port-g cf869ac)

- G compared `nerve_fibre.radial_capillaries` with the prototype by a script outside the repository
  (scratch directory port_g_work/substitute_nerve_fibre.py: how a request maps to the prototype's arguments and
  how a bed is written into its graph in the prototype's order). The reference harness has no adapter for this
  bed, and C2 started before G returned. Take the adapter into the harness when you merge (beside the adapters
  for the beds, the plan and the fields), so that the substitution of the bed of the nerve fibre layer is a test
  of the repository like the others.
- G's `Drawn` is imported for types only and its tests use a stand-in: with F merged, make it the real import or
  keep it for types, and change the one test that pins it (G names it).
- Two places where G ported the code against the text of 3.6 (item 3: the other candidates are looked for within
  0.2475 mm only; item 6: no end is tied unless the request has feeding AND draining nodes) stand as ported up to
  the checkpoint; they go to the review of the port with the reach of the rule (0.6875 mm stated, up to 1.0 mm
  read where ends are tied).

## Added 11:04 UTC: entry 7 of the decisions (after G and L returned)

The specification has an entry 7 at the end of 9.0. For the integrator of wave 2 and for wave 3: no row of the
targets keeps a number that the package cannot measure again (L2 with `from_both=True`; H1 by
`inside_drawn_lumens`; both measured again by the report of work package I); F8 is of venous roots with the
margin; for the carried rule of the nerve fibre bed the code is the rule up to the checkpoint and H2 holds the
halo to 1.15 mm for it.
