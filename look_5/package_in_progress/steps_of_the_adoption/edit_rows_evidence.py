import json,re
H="/dev/shm/look2/adopt/"
p=H+"upper_block.txt"; s=open(p).read()
a='''    "display.background_wide": (
        "The share of its mean over a wide reach'''
assert s.count(a)==1
s=s.replace(a,'''    "noise.0.rows": (
        "The share of the variance of that field which all A-scans of a row have in common, so "
        "that faint lines run along the B-scans. What asks for it is the share of the variance "
        "of the greys within the dark centre of the superficial picture that is the variance of "
        "the means of its rows: @@rows_pub@@ in the four pictures, @@rows_before@@ in nine eyes "
        "of the model without it and @@rows@@ in the nine eyes. Readers, AI vision models, had "
        "named a grain without direction as a mark of the simulated picture. "
    ),
'''+a); open(p,"w").write(s)
v=json.load(open(H+"values.json")); v.update({"rows_pub":"0.12 (0.09 to 0.16)","rows_before":"0.06","rows":"0.12"}); json.dump(v,open(H+"values.json","w"),indent=0)
p=H+"doc_133.txt"; s=open(p).read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r("with twelve forms on that are off in the other\npresets (below).","with thirteen forms on that are off in the other\npresets (below).")
r("| `noise.0.clusters` | off | @noise.0.clusters@ |\n","| `noise.0.clusters` | off | @noise.0.clusters@ |\n| `noise.0.rows` | off | @noise.0.rows@ |\n")
i=s.index("The law of the noise at one place is the same with it and without it."); j=i+len("The law of the noise at one place is the same with it and without it.")
s=s[:j]+"""
- *Faint lines run through the grain of the superficial dark centre, along the B-scans* (`rows`).
  Of the variance of the greys there the variance of the means of the rows is @@rows_pub@@ in the four
  pictures, and was @@rows_before@@ in nine eyes whose noise was drawn without regard to the rows; with
  a share of it that a row has in common it is @@rows@@. In the deep pictures it is 0.05, and 0.03 in
  the nine eyes, whose outer zone has none."""+s[j:]
open(p,"w").write(s)
