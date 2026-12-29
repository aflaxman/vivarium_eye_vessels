E = [
("""preset holds), and the flow weight of a piece (:func:`flow_weight`).
""", """preset holds), and the flow weight of a piece (:func:`flow_weight`, :func:`uneven_shares`).
"""),
("""flow weight between 0 and 1 (:func:`flow_weight`): the share of its full signal that
blood of its speed gives between two repeats of a B-scan. The speed of a network is the
""", """flow weight between 0 and 1. It is the share of its full signal that
blood of its speed gives between two repeats of a B-scan (:func:`flow_weight`), and under a
preset with an ``uneven_flow`` it is taken times a share of the vessel's own
(:func:`uneven_shares`), of which no speed is asked. The speed of a network is the
"""),
("""made without a solve has no speed on any piece, and every vessel of it gives its
full signal; one whose pieces were given their speeds, as those of a phantom of the
bench are, gives of every piece what its speed leaves. A note says how many pieces of
the scene have no speed.
""", """made without a solve has no speed on any piece, and every vessel of it gives its
full signal, or under an ``uneven_flow`` the share of its own; one whose pieces were given
their speeds, as those of a phantom of the bench are, gives of every piece what its speed
leaves. A note says how many pieces of the scene have no speed.
"""),
("""# ----------------------------------------------------------------------------
# what a scene is made of
# ----------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class Pieces:
""", """def uneven_shares(
    strand: np.ndarray, kind: np.ndarray, bed: np.ndarray, uneven_flow: tuple[float, float]
) -> np.ndarray:
    \"\"\"The share of its signal that every piece of a network gives under the
    ``uneven_flow`` of a preset, whatever the speed of its blood.

    A piece of a capillary of the intermediate or of the deep bed has a share between the
    first number of ``uneven_flow`` and 1, one of a small venule of the deep bed between the
    second and 1, and every other piece the share 1. All pieces of a ``strand``, a vessel
    between two junctions, have one share. It is made of the number of the strand alone, by
    a function that spreads neighbouring numbers over the whole range alike: the number is
    the same in every field of an eye, and so are the shares, in every scan and under every
    preset with the same ``uneven_flow``.
    \"\"\"
    of_capillary, of_venule = uneven_flow
    least = np.ones(len(strand))
    fine = (kind == interchange.CAPILLARY) & np.isin(bed, (interchange.INTERMEDIATE, interchange.DEEP))
    least[fine] = of_capillary
    least[(kind == interchange.VEIN) & (bed == interchange.DEEP)] = of_venule
    # the last steps of splitmix64, over the 64 bits of a number
    mixed = strand.astype(np.int64).view(np.uint64) + np.uint64(0x9E3779B97F4A7C15)
    mixed = (mixed ^ (mixed >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    mixed = (mixed ^ (mixed >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    from_0_to_1 = ((mixed ^ (mixed >> np.uint64(31))) >> np.uint64(11)) * 2.0**-53
    return least + (1.0 - least) * from_0_to_1


# ----------------------------------------------------------------------------
# what a scene is made of
# ----------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class Pieces:
"""),
("""    (NaN: not solved) and ``weight`` the flow weight that follows from it. ``kind``,
""", """    (NaN: not solved) and ``weight`` the flow weight that follows from it, times the
    share of an ``uneven_flow`` where the preset has one. ``kind``,
"""),
("""    speed = segments["speed"].to_numpy(dtype=np.float64)[rows]
    arrays = {
""", """    speed = segments["speed"].to_numpy(dtype=np.float64)[rows]
    weight = flow_weight(speed, radius_mm[rows], preset, cell_free_um)
    if preset.uneven_flow != (1.0, 1.0):
        of_vessels = (segments[name].to_numpy()[rows] for name in ("strand", "kind", "bed"))
        weight = weight * uneven_shares(*of_vessels, preset.uneven_flow)
    arrays = {
"""),
("""        "weight": flow_weight(speed, radius_mm[rows], preset, cell_free_um),
""", """        "weight": weight,
"""),
]
