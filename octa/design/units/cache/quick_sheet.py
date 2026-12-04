import assemble as A, compare
res = A.make(2001, (0.0, 0.0), 3.0, 0.5, prefix="cache/tmp_2001_3mm")
compare.sheet("cache/tmp_2001_3mm", "cache/tmp_compare.png")
