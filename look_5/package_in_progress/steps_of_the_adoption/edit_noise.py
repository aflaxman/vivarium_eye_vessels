"""The new forms of the static noise and the common wide background, written into a tree: python edit_noise.py TREE"""
import sys; R=sys.argv[1]+"/src/vivarium_eye_vessels/octa/"
def edit(name,pairs):
    s=open(R+name).read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+name,"w").write(s)
edit("presets.py",[
('''    um of the zone that a slab holds); 0 is one scale at every thickness. A value below
    0 is refused.
    """
''','''    um of the zone that a slab holds); 0 is one scale at every thickness. A value below
    0 is refused.

    Three more forms of a zone are off at 0. ``row_share`` is the share of the variance of
    the random field of the zone that all A-scans of a row have in common, so that some
    B-scans are noisier than their neighbours. ``clusters`` is a share of the same variance
    and a length in um: so much of it belongs to a part of the field that changes smoothly
    over that sigma, so that the noise comes in clusters. Neither changes the law of the
    noise at one A-scan. The two shares are at most 1 together, and a share of clusters
    comes with a length above 0. With ``thin_power`` above 0 the noise is the stronger the
    less tissue of the zone the slab holds: it is multiplied by that thickness over 100 um,
    held at 10 um and more, to the power of minus ``thin_power``.
    """
'''),
('''    scale_per_um: float = 0.0

    def __post_init__(self) -> None:
        _settle(self)


@dataclass(frozen=True)
class Motion:''','''    scale_per_um: float = 0.0
    row_share: float = 0.0
    clusters: tuple[float, float] = (0.0, 0.0)
    thin_power: float = 0.0

    def __post_init__(self) -> None:
        _settle(self)
        share, sigma_um = self.clusters
        if share > 0 and not sigma_um > 0:
            raise ValueError(
                "Field 'clusters' of a Noise with a share above 0 takes a sigma above 0; "
                f"got {self.clusters!r}."
            )
        if self.row_share + share > 1:
            raise ValueError(
                "The share of the variance of a noise field that a row has in common and "
                "that of its clusters are at most 1 together; got a 'row_share' of "
                f"{self.row_share!r} and 'clusters' of {self.clusters!r}."
            )


@dataclass(frozen=True)
class Motion:'''),
('''    "scale_per_um",
    "background_most",
''','''    "scale_per_um",
    "clusters",
    "thin_power",
    "background_most",
'''),
('''_RANGES: dict[str, tuple[float, float]] = {
''','''_RANGES: dict[str, tuple[float, float]] = {
    "row_share": (0.0, 1.0),
'''),
('''        "outer zone (0: it does not)",
    ),
''','''        "outer zone (0: it does not)",
    ),
    "row_share": Form(
        "noise.*.row_share",
        "is the share of the variance of the random field of the static noise that the "
        "A-scans of a B-scan have in common, in the inner and in the outer zone",
        0.0,
    ),
    "clusters": Form(
        "noise.*.clusters",
        "is a share of the same variance, and a reach in um: a part of the field that "
        "changes smoothly over that reach, by which the noise comes in clusters",
        (0.0, 0.0),
    ),
    "thin_power": Form(
        "noise.*.thin_power",
        "is the power by which the static noise grows where a slab holds less tissue of the "
        "zone",
        0.0,
    ),
'''),
('''        "is a share of its mean over a reach that a slab from which the device removes "
        "projections loses in the place of the backgrounds that the display takes from "
        "every slab",''','''        "is a share of its mean over a reach that a slab from which the device removes "
        "projections loses in the place of the local background that the display takes "
        "from every slab",'''),
])
edit("compose.py",[
('''    grid = scene.grid
    shape = (grid.a_scans, grid.a_scans)
    for number, zone in enumerate(scene.preset.noise):
        for name in ("corr_fast_px", "corr_slow_px"):
            if getattr(zone, name) > _MOST_SIGMA_PX:
                raise ValueError(
                    "The static noise of a zone is correlated over no more than "
                    f"{_MOST_SIGMA_PX:g} pixels ({name}); zone {number} of the preset "
                    f"{scene.preset.name!r} has {getattr(zone, name)!r}."
                )
    fields = []
    for number, zone in enumerate(scene.preset.noise):
        normals = generator(seed, "noise", 0, number).standard_normal(shape)
        field = _correlated(normals, (zone.corr_slow_px, zone.corr_fast_px))
        fields.append(np.clip(ndtr(field), _LEAST_SHARE, 1.0 - _LEAST_SHARE))
    return fields[0], fields[1]
''','''    grid = scene.grid
    shape = (grid.a_scans, grid.a_scans)
    for number, zone in enumerate(scene.preset.noise):
        for name, sigma_px in (
            ("corr_fast_px", zone.corr_fast_px),
            ("corr_slow_px", zone.corr_slow_px),
            ("the reach of clusters", zone.clusters[1] / grid.pitch_um),
        ):
            if sigma_px > _MOST_SIGMA_PX:
                raise ValueError(
                    "The static noise of a zone is correlated over no more than "
                    f"{_MOST_SIGMA_PX:g} pixels ({name}); zone {number} of the preset "
                    f"{scene.preset.name!r} has {sigma_px!r}."
                )
    fields = []
    for number, zone in enumerate(scene.preset.noise):
        normals = generator(seed, "noise", 0, number).standard_normal(shape)
        field = _correlated(normals, (zone.corr_slow_px, zone.corr_fast_px))
        clustered, sigma_um = zone.clusters
        if zone.row_share > 0 or clustered > 0:
            field = field * np.sqrt(max(0.0, 1.0 - zone.row_share - clustered))
        if zone.row_share > 0:
            of_rows = generator(seed, "noise", 1, number).standard_normal((shape[0], 1))
            field = field + np.sqrt(zone.row_share) * of_rows
        if clustered > 0:
            normals = generator(seed, "noise", 2, number).standard_normal(shape)
            field = field + np.sqrt(clustered) * _correlated(normals, sigma_um / grid.pitch_um)
        fields.append(np.clip(ndtr(field), _LEAST_SHARE, 1.0 - _LEAST_SHARE))
    return fields[0], fields[1]
'''),
('''        scale = rule.scale * (1.0 + rule.scale_per_um * held[drawn])
        of_zone = np.zeros(level.shape)
        of_zone[drawn] = rule.offset + scale * quantile
''','''        scale = rule.scale * (1.0 + rule.scale_per_um * held[drawn])
        of_zone = np.zeros(level.shape)
        of_zone[drawn] = rule.offset + scale * quantile
        if rule.thin_power > 0:
            thickness_of_100 = np.maximum(held[drawn], _LEAST_TISSUE_UM) / 100.0
            of_zone[drawn] *= thickness_of_100**-rule.thin_power
'''),
('''_LEAST_SHARE = 1e-9
''','''_LEAST_SHARE = 1e-9
# Where the noise grows as a slab holds less tissue of a zone, it grows no more below this, um.
_LEAST_TISSUE_UM = 10.0
'''),
])
edit("acquire.py",[
('''        local_background=preset.removal_background,
        background_wide=(0.0, 0.0),
''','''        local_background=preset.removal_background,
'''),
])
print("written")
