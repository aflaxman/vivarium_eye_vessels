import pathlib, subprocess, re
W = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/docs/model.md"; WT = pathlib.Path(W).read_text(); p = pathlib.Path("/dev/shm/next/docs/model.md"); t = p.read_text()
b, e = "2001, 2003 and 2005 hold the same pieces where both are.", "`crown_longest` and `crown_clear`"
i = WT.index(b); i0 = WT.rindex("\n\n", 0, i); j = WT.index("\n\n", i); k = t.index(b); k0 = t.rindex("\n\n", 0, k); m = t.index("\n\n", k)
print(WT[i0:i][-300:]); print("-----"); print(t[k0:k][-300:]); print("----- WT"); print(WT[i:i + 700]); print("----- next"); print(t[k:k + 1100])
