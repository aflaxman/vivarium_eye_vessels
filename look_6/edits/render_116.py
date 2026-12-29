E = [
('''        low, mm = spec["patch"]; from_ = mid.min(0) - 3 * mm;''', '''        low, mm = spec["patch"][:2]; low = np.where(crown, spec["patch"][2] if len(spec["patch"]) > 2 else low, low); from_ = mid.min(0) - 3 * mm;'''),
('''``patch`` [low, mm]: one that is smooth in the tissue;''', '''``patch`` [low, mm] or [low, mm, low of the small venules]: one that is smooth in the tissue;'''),
]
