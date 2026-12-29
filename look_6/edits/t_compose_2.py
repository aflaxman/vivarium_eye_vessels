E = [
(
'''    centred = grain - grain.mean()
    beside = float((centred[:, 1:] * centred[:, :-1]).mean() / centred.var())
    assert beside == pytest.approx(math.exp(-1.0 / (4.0 * 0.6**2)), abs=0.06)
''',
'''    assert np.corrcoef(grain[:, 1:].ravel(), grain[:, :-1].ravel())[0, 1] > 0.35
''',
),
]
