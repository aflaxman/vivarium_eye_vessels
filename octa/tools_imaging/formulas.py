"""Print display formulas of a JATS XML in a flat readable form. Usage: python3 -I formulas.py full.xml [max]"""
import html
import re
import sys

raw = open(sys.argv[1], encoding="utf-8", errors="replace").read()
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
formulas = re.findall(r"<disp-formula[^>]*>(.*?)</disp-formula>", raw, flags=re.S)
print(len(formulas), "display formulas")
for formula in formulas[:limit]:
    tex = re.findall(r"<tex-math[^>]*>(.*?)</tex-math>", formula, flags=re.S)
    if tex:
        text = re.sub(r"\\documentclass.*?\\begin\{document\}|\\end\{document\}", " ", tex[0], flags=re.S)
    else:
        text = re.sub(r"<mml:mfrac>", " FRAC(", formula)
        text = re.sub(r"</mml:mfrac>", ") ", text)
        text = re.sub(r"<mml:msub>", " SUB(", text)
        text = re.sub(r"</mml:msub>", ") ", text)
        text = re.sub(r"<mml:msup>", " SUP(", text)
        text = re.sub(r"</mml:msup>", ") ", text)
        text = re.sub(r"<mml:msqrt>", " SQRT(", text)
        text = re.sub(r"</mml:msqrt>", ") ", text)
        text = re.sub(r"<[^>]+>", " ", text)
    print("-", re.sub(r"\s+", " ", html.unescape(text)).strip()[:600])
