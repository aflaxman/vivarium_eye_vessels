"""stand.py: of the lines of the deep bed that come within 20 um of a crown, how many stand on it (docs/model.md, 12.15), by the measure of
e1_lattice.py, on the kept builds; and in the eye 11 with wider cells of the lattice of the lines."""
from kit import *
from e1_lattice import ground, said
for keep, more in (("b11_18", {}), ("b12_30", {}), ("b11_18", {"line_cell": 0.0075}), ("b11_18", {"line_cell": 0.010})):
    b0 = pickle.load(open(f"{HOME}/out/{keep}.pkl", "rb"))
    b, (given, bed) = deep(b0, more or None)
    said(f"{keep} {more or 'as it is'}", ground(given), b.saved)
