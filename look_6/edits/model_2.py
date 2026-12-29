E = [
# ---- the table of the modules
("""| `octa/scene.py` | all of a picture that does not depend on a single scan (13.4) | built |
""",
"""| `octa/scene.py` | all of a picture that does not depend on a single scan (13.4) | built |
| `octa/uneven.py` | for a preset that asks for it, how much of its signal every small vessel of an eye gives, and a number that changes smoothly from place to place in its tissue (13.4) | built; its numbers stand in the preset |
"""),
("""what a slab loses to the removal of projections and the grey that this leaves in it, and the rule by which a slab is composed (13.5) | built |""",
"""what a slab loses to the removal of projections, the greys that it has beside its flow, and the rule by which a slab is composed (13.5) | built |"""),
# ---- 13.4
("""The speed of every piece is read whatever the description says of a solve. A network that was
made without a solve of its flow has no speed on any piece and says so in its description
(`flow["solved"]` is False): it is rendered with the full signal of every vessel. A network""",
"""**The share that a small vessel gives** (`uneven.shares`), for a preset that has an `uneven`
(`plex_3mm_matched` alone has one, 13.3). In published pictures of a deep bed some capillaries
are bright and others beside them faint, and a line of them fades along its course. A network
does not say which: its flow is a diagnostic (12.12), and no picture is made with it. So the
flow weight of a piece is taken times a share that belongs to the vessel. A capillary of bed 2
or 3 and a small venule of bed 3 have

    share = (s + (1 - s) x u^p) x (q + (1 - q) x v)
    u     = N(z),  z = sum of w g / sqrt(sum of w^2),  w = (1 - (d / r)^2)^2

and every other piece has 1. The pair (s, p) is `capillaries` or `venules` of the record, r its
`along_um`, q the first number of its `patches`, and N the standard normal distribution
function. The sums run over the pieces of the line of a piece that lie within r of it, to either
side: g is a standard normal number of each, by its bed and by the cell of 1 um in which its
middle lies, and d the distance from middle to middle along the line. So z is a standard normal
number again, and it changes slowly along a line: those of two places go together by 0.69 where
they lie half of r apart, by 0.20 at r and not at all from twice r on. A line runs on from piece
to piece of a strand. Where strands of a bed meet, two of them are one line if they run on into
each other, with 110 degrees or more between them (180 is straight), the straightest pair first
and each end in one pair at the most; the direction in which a strand leaves its end is that to
the place three pieces on. v changes smoothly with the place: the corners of a square lattice in
the frame of the network, the second number of `patches` apart, have each a number from 0 to 1,
and between them v is their cubic convolution, held between 0 and 1.

All of these are hashes of the seed of the eye, of a stream (13.6) and of whole numbers that name
a place in the tissue, as those of the beds are (12.1). So the same capillaries of an eye are
bright in every scan of it, and two fields of an eye agree where they overlap. The numbers of the
whole network are asked, with its margin, and not those of the pieces of the field alone. A share
is of what a vessel shows: it is in the picture of its slab, in the copy that the vessel leaves
below, in the noise-free signal and in what the labels expect of it (13.7). The lumen, its looks,
the exact labels and the truth in depth know nothing of it. A network whose description has no
seed of an eye, a whole number from 0 up, is refused for a preset with an `uneven` or a `veil`
(13.5), because their numbers follow from it.

The speed of every piece is read whatever the description says of a solve. A network that was
made without a solve of its flow has no speed on any piece and says so in its description
(`flow["solved"]` is False): it is rendered with the full signal of every vessel, or with the
share of its own where the preset has an `uneven`. A network"""),
("""as arrays that cannot be written to: their ends in fine pixels, their depths, the radius
of the lumen and the radius that is drawn, speeds and flow weights, the kind, bed, role, strand
and tree segment that the network gives each,""",
"""as arrays that cannot be written to: their ends in fine pixels, their depths, the radius
of the lumen and the radius that is drawn, speeds and weights (the flow weight times the share
of an `uneven`), the kind, bed, role, strand and tree segment that the network gives each,"""),
# ---- 13.5, speckle
("""number for every A-scan: independent between volumes; along the fast axis of the volume a
stationary series z[m] = rho z[m - 1] + sqrt(1 - rho^2) e[m] with z[0] = e[0] and rho =
`speckle_corr`; independent along the slow axis. Between cells it is independent unless the
preset gives the speckle a correlation in depth (`speckle_depth_um`, 0 on every one): the""",
"""number for every A-scan: independent between volumes; along the fast axis of the volume a
stationary series z[m] = rho z[m - 1] + sqrt(1 - rho^2) e[m] with z[0] = e[0] and rho =
`speckle_corr`; independent along the slow axis. In such a series two A-scans m apart are alike
by rho^m. That is the `speckle_rule` "chain", which every preset holds but `plex_3mm_matched`.
By the rule "beam" they are alike by rho^(m^2), as the spots of a Gaussian beam overlap: next
neighbours as much, and those farther apart far less. Every z is then a weighted mean of
independent numbers about it, with the weights whose spectrum is the root of that of rho^(m^2),
left out from where they are below a ten-thousandth of the greatest; rho is 0.9999 at the most.
Between cells z is independent unless the
preset gives the speckle a correlation in depth (`speckle_depth_um`, 0 on every one): the"""),
# ---- what the removal leaves grey
("""**What the removal leaves grey** (`compose.grey_of_removal`). With the form `removal_grey` above 0
(`plex_3mm_matched` and `plex_3mm_export` have it, by their numbers in 13.3) such a slab has a
faint copy of the vessels above it. Once the slab is composed,""",
"""**What the removal leaves grey** (`compose.grey_of_removal`). With the form `removal_grey` above 0
(`plex_3mm_export` alone has it, 13.3) such a slab has a
faint copy of the vessels above it. Once the slab is composed,"""),
("""With the form `removal_near`, a level m above 0 and a reach s, the copy is multiplied by
(`compose.share_of_own_flow`)""",
"""With the form `removal_near`, a level m above 0 and a reach s, the copy, and the haze of the next
paragraph as well, is multiplied by (`compose.share_of_own_flow`)"""),
("""published deep pictures show no copy of them in their dark middle: there the slab has no flow of
its own, and nothing of the copy is left.""",
"""published deep pictures show no copy of them in their dark middle: there the slab has no flow of
its own, and nothing of either is left."""),
("""grey. It is laid on when the display has taken its backgrounds, as the next grey is, in the
picture alone and in no map of a shot.""",
"""grey. It is laid on when the display has taken its backgrounds, as the next two greys are, in the
picture alone and in no map of a shot."""),
("""is. It stands for the haze that published pictures show where their deep capillaries gather, and
says nothing of its cause. It is in the picture alone, and in no map of a shot.
""",
"""is. It stands for the haze that published pictures show where their deep capillaries gather, and
says nothing of its cause. It is in the picture alone, and in no map of a shot.

**The faint grey ground in patches** (`compose.grey_in_patches`, `grain_of_scan`). With the record
`veil` (`plex_3mm_matched` alone has one, 13.3) a slab from which the device removes projections
has a faint grey in patches, under its vessels and between them alike:

    V x level x c x h x max(1 + grain x n, 0)
    c = max(v - begins, 0) / (1 - begins)
    h = clip(2 m / lumen - 1, 0, 1)

v is a number of the tissue that changes smoothly with the place, made as that of the shares of
13.4 from a lattice of its own, `patches_um` apart. So a patch stands at one place of an eye in
every scan and every field of it. m is the share of the tissue about a place that lies over lumen
of the slab, under a Gaussian of the sigma `reach_um`: there is no grey in the dark middle, and
all of it where the bed is as dense as `lumen` says or denser. n are standard normal numbers of
the scan, alike over 0.6 of an A-scan, one field for all volumes. An A-scan that was displaced
reads c and h at the place to which it was. From there on the grey goes the way of that about the
feet: it is under the reflectance and the dark lines, merged and smoothed, laid on when the
display has taken its backgrounds, and in the picture alone. In published pictures the ground
between the lines of a deep bed is grey in patches; what shows there, capillaries that are not
resolved or noise, this rule does not say.
"""),
("""*The loss, the copy, the haze and the grey at the feet were looked for on four published pairs of
pictures of one device* (13.3), and the four rules say no more than what those pictures show. That a""",
"""*The loss, the copy, the haze and the grey at the feet were looked for on four published pairs of
pictures of one device* (13.3), and the four rules say no more than what those pictures show. The
shares of the small vessels, the grey in patches and the speckle of a beam were chosen by readers
who had four published deep pictures beside those of the model
([validation.md](validation.md), section 7.9). That a"""),
# ---- what a seed fixes, which scans, what is refused
("""speckle of the tails, the places of the gaps, the noise of every zone, the texture of the bright
lines and the places of the shadows, each from a generator of its own: a setting that switches""",
"""speckle of the tails, the places of the gaps, the noise of every zone, the grain of a grey ground
in patches, the texture of the bright lines and the places of the shadows, each from a generator
of its own: a setting that switches"""),
("""`Acquisition(background=0, tails=0, motion=0)` the scan with speckle and nothing else, and `QUIET`
the scan that shows the noise-free signal, but for two things that are the preset's and no setting
of a scan: its gaps, which are in both, in the noise-free signal too, and its soft grey about the
feet of venules, which is in every picture, where no blood flows as well. No setting is refused for
want of a step.""",
"""`Acquisition(background=0, tails=0, motion=0)` the scan with speckle and nothing else, and `QUIET`
the scan that shows the noise-free signal, but for what is the preset's and no setting of a scan:
its gaps, which are in both, in the noise-free signal too, and the greys of a slab that hang on no
vessel above it, about the feet of venules and in patches, which are in every picture, where no
blood flows as well. No setting is refused for want of a step."""),
("""are a Gaussian filter with a sigma of more than 256 pixels of the grid that it filters, wherever
the chain filters (the beam, the smoothing, the two backgrounds, the correlation of the static
noise; the length""",
"""are a Gaussian filter with a sigma of more than 256 pixels of the grid that it filters, wherever
the chain filters (the beam, the smoothing, the two backgrounds, the correlation of the static
noise, the reach of a grey ground in patches; the length"""),
("""that when their record is made), a speckle that is correlated over more than 500 um of depth,
more than 1,000 floaters,""",
"""that when their record is made), a speckle that is correlated over more than 500 um of depth or,
by the rule "beam", by more than 0.9999 between neighbours, more than 1,000 floaters,"""),
# ---- 13.6
("""`numpy.random.default_rng(numpy.random.SeedSequence([seed, STREAMS[stream], *key]))`. `STREAMS`
numbers ten streams, 7001 to 7010, and each has a reader:""",
"""`numpy.random.default_rng(numpy.random.SeedSequence([seed, STREAMS[stream], *key]))`. `STREAMS`
numbers fourteen streams, 7001 to 7014, and each has a reader. Three of them, `lines`, `patches`
and `veil`, are of the tissue and of no scan: their numbers are hashes with the seed of the eye,
and no generator is made for them (`uneven.py`, 13.4)."""),
("""| `gaps` | the field that says where the gaps of a volume lie, for a preset that has gaps | the volume and 0 |
""",
"""| `gaps` | the field that says where the gaps of a volume lie, for a preset that has gaps | the volume and 0 |
| `lines` | the number of a piece of a small vessel, for a preset with an `uneven` | the cell of 1 um of its middle, and its bed |
| `patches` | the number of a corner of the lattice behind the patches of an `uneven` | the corner |
| `veil` | the number of a corner of the lattice behind a `veil` | the corner |
| `grain` | the grain of a scan on a `veil`, one for all volumes | none |
"""),
]
