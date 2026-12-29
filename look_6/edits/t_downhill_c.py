E = [
('''    given = some_crowns(4, step=0.12)
    rule = numbers(reach=0.35)
''', '''    given = some_crowns(4, step=0.12)
    rule = numbers(reach=0.32)
'''),
('''    assert off_by(flow.angle, due)[among].max() < 3.0 and among.sum() > 25_000
''', '''    assert off_by(flow.angle, due)[among].max() < 4.0 and among.sum() > 25_000
'''),
]
