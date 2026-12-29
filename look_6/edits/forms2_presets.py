E = [
# the head of the module
("""Eighteen more forms are fields with a default at which their rule is off. The first six
presets hold none of them, ``plex_3mm_matched`` has all eighteen on, and ``plex_3mm_export``
six (``removal_loss``, ``removal_grey``, ``removal_near``, ``speckle_below``, ``gaps`` and
the drift):
""", """Twenty more forms are fields with a default at which their rule is off. The first six
presets hold none of them, ``plex_3mm_matched`` has all but one on (``removal_grey`` is off),
and ``plex_3mm_export`` six (``removal_loss``, ``removal_grey``, ``removal_near``,
``speckle_below``, ``gaps`` and the drift):
"""),
("""- ``gaps``, a record of its own (:class:`Gaps`): where a thin vessel shows no flow
  because no red cell passed in any of its looks;
- ``drift_um`` of the motion""", """- ``gaps``, a record of its own (:class:`Gaps`): where a thin vessel shows no flow
  because no red cell passed in any of its looks;
- ``uneven_flow``, two shares: every stretch of a capillary of the two deeper beds between two
  junctions gives a share of its signal of its own, and every stretch of a small venule of the
  deepest bed too, so that some of those vessels are bright and others beside them faint;
- ``speckle_rule``, a word: by which rule the speckle of A-scans farther apart along a row is
  alike, where ``speckle_corr`` says it of neighbours;
- ``drift_um`` of the motion"""),
("""with some of its numbers set anew and with the eighteen forms above. The numbers were looked
for outside this package.""", """with some of its numbers set anew and with nineteen of the forms above. The numbers were looked
for outside this package."""),
# the words and the ranges
("""LOOKS_RULES: tuple[str, ...] = ("plus_one", "at_least_one")
""", """LOOKS_RULES: tuple[str, ...] = ("plus_one", "at_least_one")
# The rules by which the speckle of two A-scans of a row is alike, for neighbours that are
# alike by c: by c^m for A-scans m apart, each made from the one before it, or by c^(m^2),
# as the spots of a Gaussian beam overlap.
SPECKLE_RULES: tuple[str, ...] = ("chain", "beam")
"""),
("""_WORDS = {"family": _FAMILIES, "look_law": LOOK_LAWS, "looks_rule": LOOKS_RULES}
""", """_WORDS = {
    "family": _FAMILIES,
    "look_law": LOOK_LAWS,
    "looks_rule": LOOKS_RULES,
    "speckle_rule": SPECKLE_RULES,
}
"""),
("""    "speckle_below": (0.0, 10.0),
}
""", """    "speckle_below": (0.0, 10.0),
    "uneven_flow": (0.0, 1.0),
}
"""),
# the record
("""    ``speckle_corr`` its correlation between neighbouring A-scans along the fast axis
    and ``speckle_depth_um`` the full width at half maximum of its correlation in depth
    (0: none).""", """    ``speckle_corr`` its correlation between neighbouring A-scans along the fast axis
    (``speckle_rule``, below, says how it falls for A-scans farther apart) and
    ``speckle_depth_um`` the full width at half maximum of its correlation in depth
    (0: none)."""),
("""    Ten forms stand last, each off unless it is given.""", """    Twelve forms stand last, each off unless it is given."""),
("""    about the foot of every venule that rises from it, under a Gaussian of that sigma (0 and
    0, the default: none). Eight more forms""", """    about the foot of every venule that rises from it, under a Gaussian of that sigma (0 and
    0, the default: none). ``uneven_flow`` is two shares from 0 to 1: every stretch of a
    capillary of the intermediate and of the deep bed between two junctions gives a share of
    its signal between the first of them and 1, and every stretch of a small venule of the deep
    bed one between the second and 1, each alike likely, by the place where the stretch lies
    and the same in every scan (1 and 1, the default: they give all of it).
    ``speckle_rule`` is a word of ``SPECKLE_RULES``: with "chain", the default, the speckle of
    A-scans m apart is alike by ``speckle_corr`` to the power m, and with "beam" by it to the
    power m squared, as the spots of a Gaussian beam overlap. Eight more forms"""),
("""    speckle_below: float = 1.0
    removal_haze: tuple[float, float] = (0.0, 0.0)
""", """    speckle_below: float = 1.0
    removal_haze: tuple[float, float] = (0.0, 0.0)
    uneven_flow: tuple[float, float] = (1.0, 1.0)
    speckle_rule: str = "chain"
"""),
# the forms
("""    "drift_um": Form(
        "motion.drift_um",
""", """    "uneven_flow": Form(
        "uneven_flow",
        "is the least share of its signal that a capillary of the two deeper beds gives, and "
        "the least that a small venule of the deepest bed gives: every stretch between two "
        "junctions has a share of its own between that and 1, by the place where it lies and "
        "the same in every scan",
        (1.0, 1.0),
    ),
    "speckle_rule": Form(
        "speckle_rule",
        "is the rule by which the speckle of two A-scans of a row is alike, for neighbours "
        "that are alike by c: `chain`, by c to the power m for A-scans m apart, or `beam`, by "
        "c to the power m squared, as the spots of a Gaussian beam overlap",
        "chain",
    ),
    "drift_um": Form(
        "motion.drift_um",
"""),
]
