### 2.2 The surfaces

An object with `boundary(name, x_mm, y_mm)` in um below the ILM of the layer model (the thin volume's
interface, which took all three capillary designs). `from_layer_grid` reads the arrays of
`PREFIX_layers.npz` (`x`, `y` on a grid of 20 um over field and margin, and eleven surfaces in mm) and
interpolates bilinearly; `flat` gives constant surfaces for tests and for networks that have no layer
file. There is no maker from the layer model itself in the instrument: the layer grid that
`capillaries.network` returns has the surfaces of the eye (`Layers.boundaries` on the grid of the format,
at whole multiples of 0.02 mm so that two fields share their points). Names and what is read:

| Name | Array of the layer file | Read by |
|---|---|---|
| `ILM` | `z_ilm`: the inner surface. 0 everywhere in a network of the port (capillary specification 3, 3.4, rule 5: nothing in its rules takes the cover of a vessel away); the format allows a surface that is negative where a drawn vessel rises above the layer model, and the instrument reads it as it comes | top of every slab that begins at the ILM; top of the depth axis |
| `NFL_GCL`, `GCL_IPL` | `z_nfl_gcl`, `z_gcl_ipl` | nothing in the chain; reports |
| `IPL_INL` | `z_ipl_inl` | AngioVue and Triton slabs |
| `INL_OPL` | `z_inl_opl` | optional AngioVue slabs "intermediate" and "deep_plexus" |
| `OPL_ONL` | `z_opl_onl` | AngioVue and Triton slabs; bottom of the depth axis |
| `HFL_ONL`, `ELM`, `EZ` | `z_hfl_onl`, `z_elm`, `z_ez` | nothing in the chain |
| `RPE` | `z_rpe`: the surface that a device fits to the pigment epithelium | Zeiss rule; slab "retina" |
| `BM` | `z_bm`: Bruch's membrane | nothing in the chain |
| `ZEISS_OPL` | `RPE` - 110 um | Zeiss slabs |
| `ZEISS_IPL` | 0.7 x `ZEISS_OPL` | Zeiss slabs |

As built: `from_layer_grid` takes any mapping (a dict or the open file), copies the arrays, refuses by
name a grid without `z_ilm`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, `z_rpe` or `z_bm` (a file of version 1
of the capillary specification, whose `z_rpe` was Bruch's membrane), and lets the five surfaces that the
chain does not read be missing (asking for one then raises). **It has no depth outside the grid**
(`ValueError`, with 1e-6 mm of slack on the edge): a piece is in a network when its middle lies in field
and margin, so an end node can lie half a piece outside the layer grid, and the scene asks the surfaces
on its own grid (field and border, well inside the margin) and never at the nodes. `flat` takes any
non-empty subset of the eleven names and refuses the two Zeiss names, which follow from `RPE`. A name
that the surfaces do not have raises `ValueError`; a surface that is not finite somewhere in field and
margin raises. `slab_bounds` takes a `SlabRule` or a `Noise` (both have the two bounds). No reflectance is
read (D15).

**The surfaces after the base's changed defaults.** The instrument holds no number of the layer model:
a slab is cut from the surfaces of the layer file of its network, whatever model wrote it. The
development branch now has `retina/layers.py` with two defaults changed against the appendix of capillary
specification 2: the distance from the external limiting membrane to Bruch's membrane is 77 + 14
exp(-(r / 1.0)^2) um where it was 80 + 9 exp(-(r / 0.5)^2), and the blend between the sheets of the
nerve-fibre bed. The first moves the surfaces between the outer plexiform layer and Bruch's membrane and
none above them. Computed with the package for one eye (seed 11, along the horizontal meridian temporal
of the fovea; the new defaults against the old as an override): `z_rpe` lies 0.5 um higher at the fovea,
1.15 um at 0.5 mm, 0.5 um at 1 mm, and 0.7 to 0.75 um lower at 2 and 3 mm; `z_elm` 2.0 um higher at the fovea
(4.6 at 0.5 mm) and 3.0 lower at 3 mm; the cut of the Zeiss rule (`ZEISS_IPL`) 0.35 um higher at the
fovea, 0.8 at 0.5 mm, and 0.5 lower at 2 and 3 mm. So: no slab of an AngioVue or Triton preset moves;
the Zeiss slabs and the slab `retina` of a network of the port lie up to about 1 um from where the
numbers of version 2 put them (3.9, Q9), which is a fifth of a cell. Two places of the built core still
hold the older numbers, on purpose: the adapter of 2.3, which completes layer files that were written
under the older model, and its tests. They are not a mirror of the layer model and go with the adapter.
Nothing of this was rendered.
