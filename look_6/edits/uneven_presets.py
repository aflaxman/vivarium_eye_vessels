E = [
(
'''- ``uneven_flow``, two shares: every stretch of a capillary of the two deeper beds between two
  junctions gives a share of its signal of its own, and every stretch of a small venule of the
  deepest bed too, so that some of those vessels are bright and others beside them faint;
''',
'''- ``uneven``, a record of its own (:class:`Uneven`): every capillary of the two deeper beds
  and every small venule of the deepest bed gives a share of its signal that belongs to the
  vessel and changes slowly along it, so that some of them are bright and others beside them
  faint;
- ``veil``, a record of its own (:class:`Veil`): a slab from which the device removes
  projections has a faint grey ground in patches where it holds vessels of its own;
''',
),
(
'''Twenty more forms are fields with a default at which their rule is off.''',
'''Twenty-one more forms are fields with a default at which their rule is off.''',
),
(
'''    "speckle_below": (0.0, 10.0),
    "uneven_flow": (0.0, 1.0),
}
''',
'''    "speckle_below": (0.0, 10.0),
    "along_um": (0.0, 2000.0),
    "level": (0.0, 1.0),
    "patches_um": (10.0, 100_000.0),
    "begins": (0.0, 0.99),
    "reach_um": (0.0, 2000.0),
    "lumen": (0.001, 1.0),
    "grain": (0.0, 10.0),
}
# The least and the greatest value of either number of the pairs of an Uneven, with what the
# two are: a share and a power, and a share and a length in um.
_OF_SHARES: dict[str, tuple[tuple[float, float], tuple[float, float], str]] = {
    "capillaries": ((0.0, 1.0), (0.01, 100.0), "a share from 0 to 1 and a power from 0.01 to 100"),
    "venules": ((0.0, 1.0), (0.01, 100.0), "a share from 0 to 1 and a power from 0.01 to 100"),
    "patches": (
        (0.0, 1.0),
        (10.0, 100_000.0),
        "a share from 0 to 1 and a length from 10 to 100,000 um",
    ),
}
''',
),
(
'''@dataclass(frozen=True)
class Preset:
    """One device, scan pattern and export software, in the order of the chain.
''',
'''@dataclass(frozen=True)
class Uneven:
    """How much of its signal every small vessel of the two deeper beds gives.

    The number belongs to the tissue: a vessel has it in every scan of an eye, whatever the
    speed of its blood. A capillary of the intermediate or of the deep bed gives at every
    place the share s + (1 - s) u^p of its signal, s and p being the two numbers of
    ``capillaries``, and a small venule of the deep bed the same with those of ``venules``.
    Every other vessel gives all of its own. u is a number from 0 to 1, each alike likely,
    that changes slowly along a line of these vessels: at two places of it that lie
    ``along_um`` apart or less it is much the same, and from twice that distance on it is
    another. With a power above 1 most of the vessels are faint and few of them bright. A line
    runs on through a junction where two vessels of a bed lie nearly straight behind each
    other (:mod:`~vivarium_eye_vessels.octa.uneven` has the rule and draws the numbers).

    Both are taken times a second share, q + (1 - q) v, q being the first number of
    ``patches``: v is a number from 0 to 1 that changes smoothly with the place in the
    tissue, over about the second number in um, so that the vessels of one patch are
    brighter than those of the next.

    Refused are a share outside 0 to 1, a power outside 0.01 to 100, a length of the patches
    outside 10 to 100,000 um and an ``along_um`` outside 0 to 2,000 um; with 0 every piece of
    a vessel has a number of its own.
    """

    capillaries: tuple[float, float]
    venules: tuple[float, float]
    along_um: float
    patches: tuple[float, float]

    def __post_init__(self) -> None:
        _settle(self)
        for name, (of_share, of_other, takes) in _OF_SHARES.items():
            share, other = getattr(self, name)
            fits = of_share[0] <= share <= of_share[1] and of_other[0] <= other <= of_other[1]
            if not fits:
                raise ValueError(
                    f"Field {name!r} of an Uneven takes {takes}; got {(share, other)!r}."
                )


@dataclass(frozen=True)
class Veil:
    """A faint grey ground in patches, which a slab from which the device removes projections
    has where it holds vessels of its own, under them and between them alike.

    At every A-scan it is, in units of V, ``level`` x c x h x g:

    - c says where the patches lie, from 0 to 1: max(v - ``begins``, 0) / (1 - ``begins``),
      with v a number from 0 to 1 that changes smoothly with the place in the tissue, over
      about ``patches_um``, and is the same in every scan of an eye
      (:func:`~vivarium_eye_vessels.octa.uneven.smooth_number`);
    - h goes with the vessels that the slab holds about the place, from 0 to 1: 2 m / ``lumen``
      - 1, held between the two, with m the share of the tissue there that lies over lumen
      of the slab, under a Gaussian of the sigma ``reach_um``. So there is no grey where that
      share is half of ``lumen`` or less, as at the edge of a dark middle and in it;
    - g is the grain of the scan: max(1 + ``grain`` x n, 0), n being standard normal numbers
      over the A-scans that are alike over some 0.6 of them.

    Refused are a ``level`` outside 0 to 1, a ``patches_um`` outside 10 to 100,000, a
    ``begins`` outside 0 to 0.99, a ``reach_um`` outside 0 to 2,000, a ``lumen`` outside 0.001
    to 1 and a ``grain`` outside 0 to 10.
    """

    level: float
    patches_um: float
    begins: float
    reach_um: float
    lumen: float
    grain: float

    def __post_init__(self) -> None:
        _settle(self)


@dataclass(frozen=True)
class Preset:
    """One device, scan pattern and export software, in the order of the chain.
''',
),
(
'''    Twelve forms stand last, each off unless it is given. ``gaps`` says where a thin''',
'''    Thirteen forms stand last, each off unless it is given. ``gaps`` says where a thin''',
),
(
'''    0, the default: none). ``uneven_flow`` is two shares from 0 to 1: every stretch of a
    capillary of the intermediate and of the deep bed between two junctions gives a share of
    its signal between the first of them and 1, and every stretch of a small venule of the deep
    bed one between the second and 1, each alike likely, by the place where the stretch lies
    and the same in every scan (1 and 1, the default: they give all of it).
    ``speckle_rule`` is a word of''',
'''    0, the default: none). ``uneven`` says how much of its signal every small vessel of the
    two deeper beds gives (:class:`Uneven`; None, the default: all of it), and ``veil`` is a
    faint grey ground in patches that such a slab has where it holds vessels of its own
    (:class:`Veil`; None, the default: none). ``speckle_rule`` is a word of''',
),
(
'''    power m squared, as the spots of a Gaussian beam overlap. Eight more forms are fields of the records inside a preset:
    ``clusters``, ``rows``, ``thin_power``, ``strokes_px`` and ``skew`` of a :class:`Noise`,
    the drift of the eye of the :class:`Motion` (``drift_um``, ``drift_even``, ``drift_back``), and
    ``background_most`` and ``background_wide`` of the :class:`Display`.
''',
'''    power m squared, as the spots of a Gaussian beam overlap. Eight more forms are fields of
    the records inside a preset: ``clusters``, ``rows``, ``thin_power``, ``strokes_px`` and
    ``skew`` of a :class:`Noise`, the drift of the eye of the :class:`Motion` (``drift_um``,
    ``drift_even``, ``drift_back``), and ``background_most`` and ``background_wide`` of the
    :class:`Display`.
''',
),
(
'''    uneven_flow: tuple[float, float] = (1.0, 1.0)
    speckle_rule: str = "chain"
''',
'''    uneven: Uneven | None = None
    veil: Veil | None = None
    speckle_rule: str = "chain"
''',
),
(
'''    "uneven_flow": Form(
        "uneven_flow",
        "is the least share of its signal that a capillary of the two deeper beds gives, and "
        "the least that a small venule of the deepest bed gives: every stretch between two "
        "junctions has a share of its own between that and 1, by the place where it lies and "
        "the same in every scan",
        (1.0, 1.0),
    ),
''',
'''    "uneven": Form(
        "uneven",
        "says how much of its signal every capillary of the two deeper beds and every small "
        "venule of the deepest bed gives: a share that belongs to the vessel, changes slowly "
        "along it and is the same in every scan",
        None,
    ),
    "veil": Form(
        "veil",
        "says how strong a faint grey ground in patches is that a slab from which the device "
        "removes projections has where it holds vessels of its own",
        None,
    ),
''',
),
(
'''    with_gaps = any(place.startswith("gaps.") for place in values)
    return Preset(
        **{place: value for place, value in values.items() if "." not in place},
        **({"gaps": record(Gaps, "gaps.")} if with_gaps else {}),
''',
'''    of_forms = {
        name: record(kind, f"{name}.")
        for name, kind in (("gaps", Gaps), ("uneven", Uneven), ("veil", Veil))
        if any(place.startswith(f"{name}.") for place in values)
    }
    return Preset(
        **{place: value for place, value in values.items() if "." not in place},
        **of_forms,
''',
),
]
