E = [
('''def _woven(lines: _Lines, key: np.uint64, banks: Banks, links: pd.DataFrame, n: dict) -> dict:''',
 '''def _woven(lines: _Lines, key: np.uint64, banks: Banks, links: pd.DataFrame, n: dict, outside: Field | None = None) -> dict:'''),
('''    asks = asks[tissue.hash01(name[asks], stream, np.int64(12)) < share]
''', '''    here = np.ones(len(asks))
    if n.get("where"):  # near the inner edge, and in patches of the tissue
        spec = n["where"]; here[:] = 0.0
        if spec.get("rim") and outside is not None:
            here = np.maximum(here, (outside(lines.x[asks], lines.y[asks]) < float(spec["rim"])).astype(float))
        if spec.get("patch"):
            mm, part = spec["patch"]
            field = tissue.waves(key, stream, (0.8 * mm, 2.0 * mm), 48, component=31)
            from scipy.stats import norm
            here = np.maximum(here, (tissue.noise(at[asks], field) > norm.ppf(1.0 - part)).astype(float))
    asks = asks[tissue.hash01(name[asks], stream, np.int64(12)) < share * here]
'''),
('''_woven(lines, bed_key, banks, places.links, ROUTE["weave"])''', '''_woven(lines, bed_key, banks, places.links, ROUTE["weave"], outside)'''),
]
