E = [
("""  the mean of one to three Weibull variates, at the same share N(z)^(1 / n). z is
  independent between volumes and, unless the preset gives the speckle a correlation in
  depth, between cells; along the fast axis it is a first-order autoregressive series.
""", """  the mean of one to three Weibull variates, at the same share N(z)^(1 / n). z is
  independent between volumes and, unless the preset gives the speckle a correlation in
  depth, between cells; along the fast axis the z of neighbouring A-scans are alike by the
  ``speckle_corr`` c of the preset, and those of A-scans m apart by its ``speckle_rule``:
  by c^m, a first-order autoregressive series, or by c^(m^2), as the spots of a Gaussian
  beam overlap.
"""),
("""**The forms.** Eighteen of the things above are forms of a preset that are off unless it has
them (:mod:`~vivarium_eye_vessels.octa.presets`): ``clusters``, ``rows``, ``thin_power``,
``strokes_px`` and ``skew`` of the noise, the drift of the eye (``drift_um`` of the motion),
``gaps``, ``removal_loss``, ``removal_grey``, ``removal_near``, ``removal_noise``,
``noise_beside_flow``, ``speckle_below``, ``removal_background``, ``removal_haze``,
``foot_grey``, and ``background_most`` and ``background_wide`` of the display. A form that is
off leaves every array as it is, to the last bit. ``record["forms"]`` says which of them
the pictures of a shot were made with.
""", """**The forms.** Twenty of the things above and of a scene are forms of a preset that are off
unless it has them (:mod:`~vivarium_eye_vessels.octa.presets`): ``clusters``, ``rows``,
``thin_power``, ``strokes_px`` and ``skew`` of the noise, the drift of the eye (``drift_um``
of the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_near``,
``removal_noise``, ``noise_beside_flow``, ``speckle_below``, ``speckle_rule``,
``removal_background``, ``removal_haze``, ``foot_grey``, ``background_most`` and
``background_wide`` of the display, and ``uneven_flow``, which acts on the signal of the
pieces of a scene. A form that is off leaves every array as it is, to the last bit.
``record["forms"]`` says which of them the pictures of a shot were made with.
"""),
("""    ``removal_grey``, ``removal_near``, ``removal_noise``, ``noise_beside_flow``,
    ``speckle_below``, ``removal_background``, ``removal_haze`` and ``foot_grey``);
""", """    ``removal_grey``, ``removal_near``, ``removal_noise``, ``noise_beside_flow``,
    ``speckle_below``, ``speckle_rule``, ``removal_background``, ``removal_haze``,
    ``foot_grey`` and ``uneven_flow``);
"""),
("""def _series_of_cell(
    seed: int, stream: str, volume: int, cell: int, shape: tuple[int, int], corr: float
) -> np.ndarray:
    \"\"\"The normal numbers of the generator of one cell of one volume, as a stationary
    series along the fast axis of the volume.\"\"\"
    drawn = generator(seed, stream, volume, int(cell) + CELL_KEY).standard_normal(shape)
    if corr == 0:
        return drawn
    along = _array_axis_of_fast_axis(volume)
    fresh = math.sqrt(1.0 - corr * corr)
""", """@functools.lru_cache(maxsize=8)
def _beam_weights(corr: float) -> np.ndarray:
    \"\"\"The weights of a mean over independent standard normal numbers by which numbers m
    apart are alike by ``corr`` ^ (m^2), and standard normal again.

    The likeness by the distance has a spectrum that is above 0 everywhere for a ``corr``
    below 1, and the weights are the numbers whose spectrum is the root of it. They are the
    same on either side and are left out from where they are below a millionth of the
    greatest. A ``corr`` above ``_MOST_ALIKE`` raises ``ValueError``: the weights of a
    likeness without bound would take memory without bound.\"\"\"
    if corr > _MOST_ALIKE:
        raise ValueError(
            "The speckle of neighbouring A-scans is alike by no more than "
            f"{_MOST_ALIKE:g} under the rule 'beam' (speckle_corr); got {corr!r}."
        )
    if corr == 0:
        return np.ones(1)
    # so many numbers in a circle that those half a circle apart have nothing in common
    half = math.ceil(math.sqrt(math.log(_NOT_ALIKE) / math.log(corr))) + 32
    away = np.arange(2 * half)
    away = np.minimum(away, 2 * half - away)
    with np.errstate(under="ignore"):
        alike = np.exp(math.log(corr) * away.astype(np.float64) ** 2)
        root = np.sqrt(np.maximum(np.fft.rfft(alike).real, 0.0))
        weights = np.fft.irfft(root, 2 * half)[:half]
    reach = int(np.flatnonzero(np.abs(weights) >= 1e-6 * weights[0])[-1])
    weights = np.concatenate([weights[reach:0:-1], weights[: reach + 1]])
    return weights / math.sqrt(float((weights * weights).sum()))


def _series_of_cell(
    seed: int,
    stream: str,
    volume: int,
    cell: int,
    shape: tuple[int, int],
    corr: float,
    rule: str = "chain",
) -> np.ndarray:
    \"\"\"The normal numbers of the generator of one cell of one volume, as a stationary
    series along the fast axis of the volume, by the ``rule`` of the speckle.\"\"\"
    numbers = generator(seed, stream, volume, int(cell) + CELL_KEY)
    along = _array_axis_of_fast_axis(volume)
    if rule == "beam":
        weights = _beam_weights(float(corr))
        reach = len(weights) // 2
        wider = tuple(n + 2 * reach * (axis == along) for axis, n in enumerate(shape))
        drawn = numbers.standard_normal(wider)
        held = [slice(None), slice(None)]
        held[along] = slice(reach, reach + shape[along])
        return ndimage.correlate1d(drawn, weights, axis=along, mode="constant")[tuple(held)]
    if rule != "chain":
        raise ValueError(
            f"The rule of the speckle is one of {list(SPECKLE_RULES)}; got {rule!r}."
        )
    drawn = numbers.standard_normal(shape)
    if corr == 0:
        return drawn
    fresh = math.sqrt(1.0 - corr * corr)
"""),
("""    corr: float,
    depth_um: float = 0.0,
) -> np.ndarray:
    \"\"\"The standard normal numbers from which the speckle of one depth cell of one
""", """    corr: float,
    depth_um: float = 0.0,
    rule: str = "chain",
) -> np.ndarray:
    \"\"\"The standard normal numbers from which the speckle of one depth cell of one
"""),
("""    and for volume 1 along its columns, they are a stationary series with the
    correlation ``corr`` between neighbours: z[m] = corr z[m - 1] + sqrt(1 - corr^2)
    e[m] with z[0] = e[0]. Along the slow axis they are independent.
""", """    and for volume 1 along its columns, they are a stationary series with the
    correlation ``corr`` between neighbours, and by the ``rule`` "chain" with corr^m
    between A-scans m apart: z[m] = corr z[m - 1] + sqrt(1 - corr^2) e[m] with z[0] =
    e[0]. By the rule "beam" it is corr^(m^2): every number is a weighted mean of
    independent ones about it, of which as many lie beyond both ends of a row as the
    weights reach. Along the slow axis they are independent.
"""),
("""    the sum of the squared weights. They are standard normal again, and the same
    whatever cells a scene holds. A ``depth_um`` above 500 um raises ``ValueError``.
    \"\"\"
    weights = _depth_weights(depth_um)
    reach = len(weights) // 2
    if not reach:
        return _series_of_cell(seed, stream, volume, cell, shape, corr)
    total = np.zeros(shape)
    for k, weight in zip(range(cell - reach, cell + reach + 1), weights):
        total += weight * _series_of_cell(seed, stream, volume, k, shape, corr)
    return total
""", """    the sum of the squared weights. They are standard normal again, and the same
    whatever cells a scene holds. A ``depth_um`` above 500 um, a ``rule`` that is none and,
    by the rule "beam", a ``corr`` above 0.9999 raise ``ValueError``.
    \"\"\"
    weights = _depth_weights(depth_um)
    reach = len(weights) // 2
    if not reach:
        return _series_of_cell(seed, stream, volume, cell, shape, corr, rule)
    total = np.zeros(shape)
    for k, weight in zip(range(cell - reach, cell + reach + 1), weights):
        total += weight * _series_of_cell(seed, stream, volume, k, shape, corr, rule)
    return total
"""),
("""        corr: float,
        depth_um: float,
    ) -> None:
        self._of = (seed, stream, volume)
        self._shape, self._corr = shape, corr
""", """        corr: float,
        depth_um: float,
        rule: str,
    ) -> None:
        self._of = (seed, stream, volume)
        self._as = (shape, corr, rule)
        self._shape = shape
"""),
("""            return _series_of_cell(*self._of, cell, self._shape, self._corr)
        for held in""", """            return _series_of_cell(*self._of, cell, *self._as)
        for held in"""),
("""                self._series[k] = _series_of_cell(*self._of, k, self._shape, self._corr)
""", """                self._series[k] = _series_of_cell(*self._of, k, *self._as)
"""),
("""        normals = _Normals(
            seed, stream, volume, shape, preset.speckle_corr, preset.speckle_depth_um
        )
""", """        normals = _Normals(
            seed,
            stream,
            volume,
            shape,
            preset.speckle_corr,
            preset.speckle_depth_um,
            preset.speckle_rule,
        )
"""),
("""        (
            "speckle_corr",
            preset.speckle_corr,
            0 <= preset.speckle_corr < 1,
            "0 or more and below 1",
        ),
""", """        (
            "speckle_corr",
            preset.speckle_corr,
            0 <= preset.speckle_corr < 1,
            "0 or more and below 1",
        ),
        (
            "speckle_corr",
            preset.speckle_corr,
            preset.speckle_rule != "beam" or preset.speckle_corr <= _MOST_ALIKE,
            f"no more than {_MOST_ALIKE:g} under the speckle_rule 'beam'",
        ),
"""),
]
E += [
("""    LOOK_LAWS,
    PRESETS,
    Display,
""", """    LOOK_LAWS,
    PRESETS,
    SPECKLE_RULES,
    Display,
"""),
("""# A Gaussian filter ends this many sigmas from its centre.
_FILTER_SIGMAS = 4.0
""", """# A Gaussian filter ends this many sigmas from its centre.
_FILTER_SIGMAS = 4.0
# The speckle of a beam: A-scans that are alike by less than the first number have nothing
# in common; a weight below the second, over the greatest, is left out; and neighbours are
# alike by no more than the third, or the weights would reach over more A-scans than any
# picture has.
_NOT_ALIKE, _LEAST_WEIGHT, _MOST_ALIKE = 1e-12, 1e-4, 0.9999
"""),
]
E = [(a, b.replace("they are below a millionth of the\n    greatest.", "they are below a ten-thousandth\n    of the greatest.").replace(">= 1e-6 * weights[0]", ">= _LEAST_WEIGHT * weights[0]")) for a, b in E]
