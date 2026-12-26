"""Write section 13.3 of docs/model.md on the matched preset: python fill_doc.py VALUES.json TABLE.json"""
import json,pathlib,re,sys,ast
W="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/"; V=json.load(open(sys.argv[1])); K=json.load(open(sys.argv[2])); s=pathlib.Path("/dev/shm/look2/adopt/doc_133.txt").read_text()
for k in set(re.findall(r"@@(\w+)@@",s)): s=s.replace(f"@@{k}@@",V[k])
g=lambda v: ", ".join(f"{x:g}" for x in v) if isinstance(v,tuple) else f"{v:g}"
for k in set(re.findall(r"(?<!@)@([\w.]+)@(?!@)",s)): s=s.replace(f"@{k}@",g(ast.literal_eval(K[k])))
import textwrap
def flow(par):
    if par.startswith("|"): return par
    out=[]
    for b in re.split(r"\n(?=- )",par): out.append(textwrap.fill(" ".join(b.split()),100,subsequent_indent="  " if b.startswith("- ") else "",break_long_words=False,break_on_hyphens=False))
    return "\n".join(out)
s="\n\n".join(flow(p) for p in s.strip("\n").split("\n\n"))+"\n\n"
p=pathlib.Path(W+"docs/model.md"); t=p.read_text(); a=t.index("**A preset that was matched to published pictures.** `plex_3mm_matched`, the last of `PRESETS`, is"); b=t.index("**Three presets carry a notice of their own.** The numbers of"); assert a<b; p.write_text(t[:a]+s+t[b:]); print("written",len(s))
