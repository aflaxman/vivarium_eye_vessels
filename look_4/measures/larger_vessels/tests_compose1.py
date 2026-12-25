from pathlib import Path
F = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/tests/test_octa_compose.py")
s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:90])
    s = s.replace(old, new)
put('''    2: with a loss of one half the slab loses 0.5 x min(A / 2, 1) of its flow F and of its
    noise N, nothing where A is 0 and one half from the unit on. F is then kept where what
    is left of it is above half the tail T, with a flow gain of 1.25; the slab shows the
    largest of 1.25 x kept, T / 2 and what is left of N; the tail loses nothing. The slab
    before the removal and the mask of its copies are those of the slab that loses
    nothing. Flow that was above 0.4 and, with its gain, above the noise before the
    removal and of which nothing is kept is marked as removed; flow that lost a share and
    is shown is not. Where the device removes nothing, and in a slab without a tail, the
    share is not read."""
''', '''    2: with a loss of one half the slab loses 0.5 x min(A / 2, 1) of its flow F, nothing
    where A is 0 and one half from the unit on. F is then kept where what is left of it is
    above half the tail T, with a flow gain of 1.25; the slab shows the largest of 1.25 x
    kept, T / 2 and its noise N, of which nothing is lost, as of the tail. The slab
    before the removal and the mask of its copies are those of the slab that loses
    nothing. Flow that was above 0.4 and, with its gain, above the noise before the
    removal and of which nothing is kept is marked as removed; flow that lost a share and
    is shown is not. Where the device removes nothing, and in a slab without a tail, the
    share is not read."""
''')
put('''    left_of_noise = [0.1, 0.1875, 0.125, 0.75, 0.25, 0.375, 0.05, 0.0]
    assert made.linear.tolist() == [1.25, 0.9375, 0.5, 0.75, 0.25, 0.5, 0.4, 2.1875]
    assert made.linear.tolist() == [
        max(numbers) for numbers in zip(kept, (0.5 * tail).tolist(), left_of_noise)
    ]
''', '''    assert made.linear.tolist() == [1.25, 0.9375, 0.5, 1.5, 0.5, 0.5, 0.4, 2.1875]
    assert made.linear.tolist() == [
        max(numbers) for numbers in zip(kept, (0.5 * tail).tolist(), noise.tolist())
    ]
''')
put('''    # what is left of a copy stands over less: at place 5 over a noise that hid it
    assert made.replica_left.tolist() == [no, no, yes, no, no, yes, yes, no]
''', '''    # what is left of a copy stands over less: at place 2 over a flow that hid it
    assert made.replica_left.tolist() == [no, no, yes, no, no, no, yes, no]
''')
put('''    # a loss of 1 leaves nothing of the slab under one V, and its flow is removed
    nothing_left = composed(flow, tail, noise, removing, 0.5, 2.0, np.ones(8))
    assert nothing_left.linear.tolist() == (0.5 * tail).tolist()
''', '''    # a loss of 1 leaves nothing of the flow under one V, and it counts as removed
    nothing_left = composed(flow, tail, noise, removing, 0.5, 2.0, np.ones(8))
    assert nothing_left.linear.tolist() == np.maximum(0.5 * tail, noise).tolist()
''')
a = s.index("def test_the_powers_of_what_the_removal_takes_and_leaves_number_by_number() -> None:\n")
b = s.index("def test_the_gain_of_a_slab_is_a_factor_on_its_own_flow_and_on_nothing_else() -> None:\n")
s = s[:a] + '''def test_what_the_removal_takes_and_leaves_goes_in_proportion_number_by_number() -> None:
    """A at eight places, with a unit V of 2. A slab loses its loss times min(A / 2, 1),
    never more than the loss, which stands from the unit on, and nothing where A is 0. It
    has the grey, in units of V, times A / 2, which is held at nothing: where a vessel above
    is brighter than the unit its copy is so as well. Neither is a share of the unit: a scan
    with another unit has the same of both under its own plateau. On numbers of every size
    they are these products bit for bit, and a number that is too small for the machine is
    nothing, and no error where numpy raises on it."""
    above = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 2.0, 0.5])
    lost = [0.0, 0.125, 0.25, 0.375, 0.5, 0.5, 0.5, 0.125]
    grey = [0.0, 0.0625, 0.125, 0.1875, 0.25, 0.375, 0.25, 0.0625]
    assert lost_to_removal(above, 0.5, 2.0).tolist() == lost
    assert grey_of_removal(above, 0.25, 2.0).tolist() == grey
    assert lost_to_removal(2.0 * above, 0.5, 4.0).tolist() == lost
    assert grey_of_removal(2.0 * above, 0.25, 4.0).tolist() == grey
    assert not grey_of_removal(above, 0.0, 2.0).any()
    assert above.tolist() == [0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 2.0, 0.5]

    of_every_size = np.random.default_rng(5).gamma(0.4, 1.3, size=(200, 200))
    over_the_unit = of_every_size / 1.7
    assert np.array_equal(
        lost_to_removal(of_every_size, 0.37, 1.7), 0.37 * np.minimum(over_the_unit, 1.0)
    )
    assert np.array_equal(grey_of_removal(of_every_size, 0.37, 1.7), 0.37 * over_the_unit)
    for made in (lost_to_removal, grey_of_removal):
        assert made(np.array([1e-300]), 1e-30, 1.0).tolist() == [0.0]


''' + s[b:]
F.write_text(s)
print("done")
