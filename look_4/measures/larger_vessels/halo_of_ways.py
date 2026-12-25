def ch(F,pairs):
    t=open(F).read()
    for a,b in pairs:
        assert t.count(a)==1,(F,t.count(a),a[:120]); t=t.replace(a,b)
    open(F,"w").write(t)
R="src/vivarium_eye_vessels/retina/"
t=open(R+"lines.py").read(); i=t.index("    def shared_within(self) -> float:"); j=t.index("\n\n",i); print(t[i-20:j+200])
ch(R+"lines.py",[(t[i:j],t[i:j]+'''

    @property
    def runs_on_within(self) -> float:
        """How far (mm) along its lines a branch of a vein goes on at the most (``run_on``)."""
        return (_SHORT_OF_ON + _MORE_OF_ON) * self.run_on''')])
ch(R+"capillaries.py",[
('''``line_lumen_along`` or ``deep_line_lumen_along``, from as far along a line as which its lumen
follows, or below three times ``side_tree_pull_mm`` and 0.067 mm, from as far as which a
branch can say where a vessel lies; and a number''','''``line_lumen_along`` or ``deep_line_lumen_along``, from as far along a line as which its lumen
follows, below 1.4 times ``deep_line_run_on`` and ``crown_longest``, from as far as which the
foot of a crown can say that a line goes on as its arm, or 1.4 times ``line_run_on``, or below
three times ``side_tree_pull_mm`` and 0.067 mm, from as far as which a branch can say where a
vessel lies; and a number'''),
('''    bed (:func:`_reach_of_the_crowns`), a corner of a vessel (:func:`_reach_of_the_corners`)
    or the lumen of a line reads, and a number''','''    bed (:func:`_reach_of_the_crowns`), a corner of a vessel (:func:`_reach_of_the_corners`),
    the lumen of a line or a branch that goes on in one reads, and a number'''),
('''    of_corners = _reach_of_the_corners(p)
    if p["halo"] < of_corners:''','''    for name, bed, longest in (
        ("line_run_on", _SUPERFICIAL, 0.0),
        ("deep_line_run_on", _DEEP, p["crown_longest"]),
    ):
        on = _line_rule(p, bed).runs_on_within
        if on > 0.0 and p["halo"] < on + longest:
            whose = "a branch" if not longest else "the arm of a crown whose foot"
            also = "" if not longest else f", and 'crown_longest', {longest} mm"
            raise ValueError(
                f"Parameter 'halo' of the capillary beds is {p['halo']} mm, and a line can go "
                f"on as {whose} that lies up to {on + longest:.4g} mm from it (1.4 times "
                f"{name!r}, {p[name]} mm{also}): a field with side trees is built with a halo "
                "of at least that."
            )
    of_corners = _reach_of_the_corners(p)
    if p["halo"] < of_corners:'''),
])
