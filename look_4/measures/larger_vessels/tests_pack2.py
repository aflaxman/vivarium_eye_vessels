from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
F = WT / "tests/test_octa_package.py"
s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:100])
    s = s.replace(old, new)
put('''    assert np.array_equal(grid.blocks(lumen), of_the_field(drawn.cover.max(axis=0), device))
    assert not made.slabs["deep"].lumen.any()
''', '''    assert np.array_equal(grid.blocks(lumen), of_the_field(drawn.cover.max(axis=0), device))
    # the deep slab has none of them, but where it begins above the lowest cells of the widest
    centres_um = raster.DZ_UM * (np.arange(first, last + 1) + 0.5)
    deep = made.slabs["deep"]
    reach = drawn.cover[centres_um >= deep.top_um.min()]
    assert np.array_equal(deep.lumen, reach.max(axis=0, initial=0)[32:-32, 32:-32])
    assert deep.lumen.any() == (name == "plex_3mm_matched")
''')
F.write_text(s)
