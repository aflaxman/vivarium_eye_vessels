E = [
('''    depths = (60.0, 90.0, 120.0, 150.0, 180.0)
    rows = [
''', '''    depths = (100.0, 140.0, 180.0, 200.0, 220.0)
    rows = [
'''),
('''    assert 0.2 < expected.mean() < 0.8 and expected[beyond].any() and not expected[beyond].all()
''', '''    assert 0.3 < expected.mean() < 0.7
    assert expected[beyond].any() and not expected[beyond].all()
'''),
]
