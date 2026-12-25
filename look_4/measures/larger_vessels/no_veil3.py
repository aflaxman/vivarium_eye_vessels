F="src/vivarium_eye_vessels/octa/presets.py"; t=open(F).read()
def cut(a,b,new=""):
    global t
    assert t.count(a)==1,(t.count(a),a[:120]); i=t.index(a); j=t.index(b,i+1); t=t[:i]+new+t[j:]
cut('''    "in the last of three rounds, on whole pictures of three eyes that have wide vessels in "
''','''    "smooth band in the deep picture, and in the published ones the vessels cross it. Where "
''','''    "in three rounds on whole pictures of eyes that have wide vessels in the field, some of "
    "them with a second, soft grey along the widest of these, which the package does not "
    "have. In the first the loss of the search, 0.893 by the power 2.2, was last or last but "
    "one in twelve of twelve, with the most of that second grey, and one of 0.8 with less of "
    "it first in all. In the second the version that had won was last in twelve of twelve, "
    "behind losses of 0.5 to 0.65 with less of it again. In the third these three numbers "
    "came first in nine of twelve: before a loss of 0.4 with a grey of 0.05 V in eleven, and "
    "before three versions that kept some of the second grey in ten, in twelve and in twelve. "
    "With a great loss a wide vessel leaves an empty lane or a "
''')
open(F,"w").write(t)
