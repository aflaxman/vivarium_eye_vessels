from pathlib import Path
F = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa/presets.py"); s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:90]); s = s.replace(old, new)
put('''    "removal_loss": (0.0, 1.0),
    "removal_grey": (0.0, 1.0),
''', '''    "removal_loss": (0.0, 1.0),
    "removal_grey": (0.0, 1.0),
    "removal_grain": (0.0, _MOST_SIGMA_PX),
''')
put('''    """A pair of a record in words: what its two values are."""
    first, second = get_args(kind)
    if first is str:
        return "the name of a surface and an offset in um"
    if dataclasses.is_dataclass(first):
        return f"the {first.__name__} of the inner and of the outer zone"
    return "two whole numbers" if second is int else "two numbers"
''', '''    """The values of a tuple of a record in words: what they are."""
    first, second, *more = get_args(kind)
    if first is str:
        return "the name of a surface and an offset in um"
    if dataclasses.is_dataclass(first):
        return f"the {first.__name__} of the inner and of the outer zone"
    if more:
        return "three numbers"
    return "two whole numbers" if second is int else "two numbers"
''')
put('''                f"0; got {self.foot_grey!r}."
            )
''', '''                f"0; got {self.foot_grey!r}."
            )
        if self.removal_grain[0] > 1:
            raise ValueError(
                "Field 'removal_grain' of a Preset takes a coefficient of variation from 0 to "
                f"1 before its two lengths in pixels; got {self.removal_grain!r}."
            )
''')
F.write_text(s)
