from pathlib import Path

path = Path("test_answers_to_the_reader.py")
text = path.read_text()


def between(first: str, last: str, new: str) -> None:
    global text
    start, end = text.index(first), text.index(last)
    assert start < end
    text = text[:start] + new + text[end:]


between(
    "def test_the_ready_file_names_exactly_the_addenda_in_force(ready: Path) -> None:",
    "# ----------------------------------------------------------------------------\n# a check that reads no pair passes unread",
    '''def test_the_ready_file_names_exactly_the_addenda_in_force(ready: Path) -> None:
    # amendment A20, point 1: the addenda with digest files, each with its digest, and
    # the digest of the protocol
    in_force = places.addenda_in_force()
    assert in_force, "this test needs an addendum with its digest file"
    assert "does not exist" in (places.ready_refusal() or "")
    lines = [f"- {entry['file']}, SHA-256 {entry['sha256']}" for entry in in_force]
    head = f"The protocol: {places.PROTOCOL_SHA256}\\nIn force:\\n"
    ready.write_text(head + "\\n".join(lines) + "\\n")
    assert places.ready_refusal() is None
    named = places.ready_names()
    assert named is not None and named["addenda"] == [1]
    assert named["digests_beside_an_addendum"] == [in_force[0]["sha256"]]
    # the maker as it stands may be named beside them
    maker = places.maker_digest()
    ready.write_text(head + "\\n".join(lines) + f"\\nThe maker: {maker['maker_sha256']}\\n")
    assert places.ready_refusal() is None
    # without the digest of the protocol
    ready.write_text("In force:\\n" + "\\n".join(lines) + "\\n")
    assert "does not name the protocol" in (places.ready_refusal() or "")
    # the name of an addendum without the digest of its text
    ready.write_text(head + "- addendum_1.md\\n")
    assert "does not name ['addendum_1.md']" in (places.ready_refusal() or "")
    # another text under the same name
    ready.write_text(head + "- addendum_1.md, SHA-256 " + "0" * 64 + "\\n")
    assert "does not name ['addendum_1.md']" in (places.ready_refusal() or "")
    # one addendum more than has a digest file, by its name
    ready.write_text(head + "\\n".join(lines) + "\\n- addendum 2, to come\\n")
    assert "names addendum [2]" in (places.ready_refusal() or "")
    # a digest more, wherever it stands: of another text, of another maker, of any file
    ready.write_text(head + "\\n".join(lines + [lines[0].replace(in_force[0]["sha256"], "2" * 64)]))
    assert "names the digest ['222222222222...']" in (places.ready_refusal() or "")
    ready.write_text(head + "\\n".join(lines) + "\\nThe gate's file: " + "4" * 64 + "\\n")
    assert "names the digest ['444444444444...']" in (places.ready_refusal() or "")


def named_as_a20_asks() -> str:
    """A coordinator's file as amendment A20 asks it: the protocol and every addendum
    with a digest file, each with its digest."""
    lines = [f"protocol.md {places.PROTOCOL_SHA256}\\n"]
    lines += [f"{entry['file']} {entry['sha256']}\\n" for entry in places.addenda_in_force()]
    return "".join(lines)


def test_the_ready_file_is_held_against_the_makers_table(
    ready: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ready.write_text(named_as_a20_asks())
    assert places.ready_refusal() is None
    table = json.loads((places.VOLUMES_CODE / "families.json").read_text())
    code = (places.VOLUMES_CODE / "volumes.py").read_bytes()
    maker = tmp_path / "volumes"
    maker.mkdir()
    (maker / "volumes.py").write_bytes(code)
    monkeypatch.setattr(places, "VOLUMES_CODE", maker)
    more = table["addenda_in_force"] + [{"name": "addendum_2", "sha256": "3" * 64}]
    (maker / "families.json").write_text(json.dumps({**table, "addenda_in_force": more}))
    assert "table of the volume maker names an addendum" in (places.ready_refusal() or "")
    (maker / "families.json").write_text(json.dumps({**table, "addenda_in_force": []}))
    assert "table of the volume maker does not name" in (places.ready_refusal() or "")


def test_the_gate_and_the_cache_maker_read_what_the_ready_file_names(
    ready: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    # absent: the gate on a few volumes passes its first step, and no whole cache is made
    found = gate.step_protocol()
    assert found["passes"] and found["ready_for_the_cache_is_refused_because"] is None
    monkeypatch.setattr(sys, "argv", ["make_cache.py", "--root", str(tmp_path / "cache")])
    assert make_cache.main() == 2
    assert "does not exist" in capsys.readouterr().out
    # there, and naming another set of addenda than the digest files
    ready.write_text(f"protocol.md {places.PROTOCOL_SHA256}\\naddendum_1.md " + "0" * 64 + "\\n")
    found = gate.step_protocol()
    assert not found["passes"]
    assert "does not name" in found["ready_for_the_cache_is_refused_because"]
    assert make_cache.main() == 2
    assert "does not name ['addendum_1.md']" in capsys.readouterr().out
    assert not (tmp_path / "cache").exists()
    # there, and naming the protocol and the addenda in force
    ready.write_text(named_as_a20_asks())
    found = gate.step_protocol()
    assert found["passes"] and found["ready_for_the_cache_names"]["addenda"] == [1]


''',
)
between(
    "def test_no_number_of_a_scan_of_a_test_eye_is_drawn(monkeypatch: pytest.MonkeyPatch) -> None:",
    "def test_part_c_of_c2_is_read_in_the_tube_fields_of_the_cache_and_no_test_eye() -> None:",
    '''def test_the_numbers_of_the_scans_without_the_test_eyes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked = []
    drawn = printed.volumes.scan_numbers

    def noted(field: int, q: int, family: str) -> dict:
        asked.append(field)
        return drawn(field, q, family)

    monkeypatch.setattr(printed.volumes, "scan_numbers", noted)
    found = printed.drawn_numbers(with_test_eyes=False)
    assert not set(asked) & set(places.EYES_TEST)
    # the 222 scans less the 24 of the test eyes
    assert found["scans"] == len(found["rows"]) == 198
    assert found["scans_of_the_test_eyes_left_to_the_gate_on_the_whole_cache"] == 24
    assert {row["family"] for row in found["rows"]} == set(places.CACHE_FAMILIES)
    one = next(
        row
        for row in found["rows"]
        if (row["family"], row["field"], row["q"]) == ("random", 6006, 0)
    )
    assert one["instrument_seed"] == 600600 and one["generator_seed"] == [6006, 0, 2]
    assert one["G_um"] == round(drawn(6006, 0, "random")["G_um"], 4)
    fixed = next(row for row in found["rows"] if row["family"] == "fixed")
    assert (fixed["G_um"], fixed["D_um"], fixed["noise_r"]) == (12.8, 930.0, 0.6)
    longest = found["the_scans_with_the_longest_grain"]
    assert len(longest) == 10
    assert longest[0]["G_um"] == max(row["G_um"] or 0.0 for row in found["rows"])
    with pytest.raises(ValueError, match="test eye"):
        printed.not_a_test_eye(6008)


def test_the_numbers_of_all_222_scans_open_no_file_of_an_eye(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # amendment A20, point 4: on the whole cache the gate prints the drawn numbers of all
    # 222 scans. Here the draw itself is made up, so that no number of a scan of a test
    # eye is drawn in a test; what is held is that every scan is asked and nothing opened.
    asked, opened = [], []

    def made_up(field: int, q: int, family: str) -> dict:
        asked.append((field, q, family))
        return {"instrument_seed": 100 * field + q, "generator_seed": [field, q, 0]}

    monkeypatch.setattr(printed.volumes, "scan_numbers", made_up)
    monkeypatch.setattr(printed.volumes, "open_eye", lambda *a, **k: opened.append(a))
    found = printed.drawn_numbers(with_test_eyes=True)
    assert found["scans"] == len(asked) == 222 and not opened
    assert found["scans_of_the_test_eyes_left_to_the_gate_on_the_whole_cache"] == 0
    assert sum(field in places.EYES_TEST for field, _, _ in asked) == 24
    # a cache of a few volumes says so itself, and the test eyes are then left out
    assert printed.few_volumes_only(places.HARNESS / "cache_few") is True
    assert printed.few_volumes_only(places.HARNESS / "no_such_cache") is False


def planted_row(**changed: object) -> dict:
    row = {
        "field": 6001,
        "family": "random",
        "q": 0,
        "instrument_seed": 600100,
        "passes": {"C1": True, "C2": True, "C3": True, "C4": True},
        "passes_by_part": dict.fromkeys(("C2a", "C2b", "C2c", "C3i", "C3ii"), True),
        "C1": 0.60,
        "C2a": 0.50,
        "C2b": 0.10,
        "C2c": [["inner", 1.02, 1.01], ["outer", 0.96, 0.99]],
        "C2c_asked": True,
        "C3i": [0.40, 0.12],
        "C3ii": 0.0,
        "C4_dice_on_the_tail_label": 0.15,
        "C4_lift": 0.001,
    }
    row.update(changed)
    return row


def test_the_least_room_of_each_bound_and_the_scans_outside_one() -> None:
    rows = [
        planted_row(),
        planted_row(field=6005, q=4, C1=0.9317),
        # a tube field whose outer zone reads 0.8975 of the chain's mean: outside (c)
        planted_row(
            field=7001,
            q=1,
            instrument_seed=700101,
            C2c=[["inner", 0.9865, 0.9964], ["outer", 0.8975, 0.993]],
            passes={"C1": True, "C2": False, "C3": True, "C4": True},
            passes_by_part={"C2a": True, "C2b": True, "C2c": False, "C3i": True, "C3ii": True},
        ),
        # another law of the noise: (c) is far off and is not asked; no tail: C1 unread
        planted_row(
            field=6004, family="held", C2c=[["inner", 0.73, 0.9], ["outer", 0.68, 0.9]],
            C2c_asked=False, C1=None,
        ),
    ]
    room = printed.least_room(rows)
    assert room["C1"] == {"room": 0.0183, "scan": [6005, "random", 4], "scans_read": 3}
    assert room["C2a"]["room"] == 0.35 and room["C2b"]["room"] == 0.4
    assert room["C2c"] == {"room": -0.0025, "scan": [7001, "random", 1], "scans_read": 3}
    assert room["C3i"]["room"] == 0.28 and room["C3ii"]["room"] == 0.1
    assert room["C4_dice"]["room"] == 0.35 and room["C4_lift"]["room"] == 0.049
    assert printed.outside_a_bound(rows) == [
        {
            "scan": [7001, "random", 1],
            "instrument_seed": 700101,
            "checks": ["C2"],
            "parts": ["C2c"],
        }
    ]
    assert printed.least_room([])["C1"] is None


''',
)
between(
    "def test_part_c_of_c2_is_read_in_the_tube_fields_of_the_cache_and_no_test_eye() -> None:",
    "    # the gate's verdict reads the rows of its own eye: a tube field is printed beside",
    '''def test_the_checks_are_printed_for_the_training_scans_and_asked_of_the_gates_only() -> None:
    root = places.cache_root()
    scans = printed.scans_printed(root)
    if not scans:
        pytest.skip("the cache holds no scan of a training eye or of a tube field")
    fields = {field for field, _, _ in scans}
    assert fields <= set(places.EYES_TRAIN) | set(places.TUBES_TRAIN) | {places.TUBE_THRESHOLD}
    assert {family for _, family, _ in scans} <= {"fixed", "random", "held"}
    assert any(places.is_tube_field(field) for field in fields)
    # no test eye and not the gate's own eye, whose scans the verdict reads
    assert not fields & (set(places.EYES_TEST) | {places.EYE_THRESHOLD})
    assert not set(printed.fields_with_truth(root)) & set(places.EYES_TEST)
''',
)
path.write_text(text)

path = Path("test_harness.py")
text = path.read_text()
old = '''    ready.write_text("".join(f"{entry['file']} {entry['sha256']}\\n" for entry in in_force))
    monkeypatch.setattr(places, "READY", ready)
'''
assert text.count(old) == 1
new = '''    ready.write_text(
        f"protocol.md {places.PROTOCOL_SHA256}\\n"
        + "".join(f"{entry['file']} {entry['sha256']}\\n" for entry in in_force)
    )
    monkeypatch.setattr(places, "READY", ready)
'''
text = text.replace(old, new)
old = '''    ready.write_text(ready.read_text() + "addendum_99.md " + "1" * 64 + "\\n")
    assert "addendum [99]" in (allows() or "")
'''
assert text.count(old) == 1
path.write_text(text)
