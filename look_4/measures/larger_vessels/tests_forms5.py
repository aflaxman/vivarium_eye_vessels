from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
F = WT / "tests/test_octa_forms.py"
s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:100])
    s = s.replace(old, new)
put('''    # a loss of everything, and the same slab with nothing of its own
    device = losing(small("plex_3mm", smooth_px=0.0), 1.0)
    bare = with_slab(device, "deep", gain=0.0)
    scene = build_scene(*little_eye(), FLAT, device)
    shot = acquire(scene, 3, Acquisition(motion=0.0))
    everything = shot.record["lost_to_removal"]["deep"] == 1.0
    assert everything.sum() > 100
    of_the_tail = acquire(build_scene(*little_eye(), FLAT, bare), 3, WITH_TAILS)
    assert np.array_equal(
        shot.linear["deep"][everything], of_the_tail.linear["deep"][everything]
    )
''', '''    # a loss of everything, and the same slab without a flow of its own
    device = losing(small("plex_3mm", smooth_px=0.0), 1.0)
    bare = with_slab(device, "deep", gain=0.0)
    scene, without = (build_scene(*little_eye(), FLAT, one) for one in (device, bare))
    shot, no_flow = (acquire(one, 3, Acquisition(motion=0.0)) for one in (scene, without))
    everything = shot.record["lost_to_removal"]["deep"] == 1.0
    assert everything.sum() > 100
    assert np.array_equal(
        shot.linear["deep"][everything], no_flow.linear["deep"][everything]
    )
''')
F.write_text(s)
