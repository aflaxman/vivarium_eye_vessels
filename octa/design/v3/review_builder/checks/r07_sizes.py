"""Lines of the base's modules and of the prototype's core files: all lines, and lines that hold code (no blank
line, no comment line, no line of a docstring), so that the estimate of section 9 can be held against what the
base's own style made of a rule."""
import ast
import io
import sys
import tokenize
from pathlib import Path

SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
BASE = SCRATCH / "wt/cap_base"
PROTO = SCRATCH / "octa/round3/combined/proto"


def code_lines(path: Path) -> tuple[int, int]:
    text = path.read_text()
    total = text.count("\n")
    doc = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
                doc.update(range(body[0].lineno, body[0].end_lineno + 1))
    lines = set()
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
            continue
        for line in range(token.start[0], token.end[0] + 1):
            if line not in doc:
                lines.add(line)
    return total, len(lines)


print("the base: module, lines, lines of code; its test file, lines")
pairs = (("retina/tissue.py", "test_retina_tissue.py"), ("retina/layers.py", "test_retina_layers.py"), ("retina/hemo.py", "test_retina_hemo.py"),
         ("retina/interchange.py", "test_retina_interchange.py"), ("vnv/capillary_anatomy.py", "test_vnv_capillary_anatomy.py"))
sum_total = sum_code = sum_test = 0
for module, test in pairs:
    total, code = code_lines(BASE / "src/vivarium_eye_vessels" / module)
    t_total, _ = code_lines(BASE / "tests" / test)
    sum_total, sum_code, sum_test = sum_total + total, sum_code + code, sum_test + t_total
    print(f"  {module}: {total} lines, {code} of code ({total / code:.2f} lines per line of code); tests {t_total} ({t_total / total:.2f} times the module)")
print(f"  together: {sum_total} lines, {sum_code} of code ({sum_total / sum_code:.2f}); tests {sum_test} ({sum_test / sum_total:.2f} times)")
print("the prototype's ten core files: lines, lines of code")
p_total = p_code = 0
for name in ("hashing", "tissue", "layers", "plan", "beds", "sprout", "bedgrow", "wire", "field", "assemble"):
    total, code = code_lines(PROTO / f"{name}.py")
    p_total, p_code = p_total + total, p_code + code
    print(f"  {name}.py: {total} lines, {code} of code")
print(f"  together: {p_total} lines, {p_code} of code ({p_total / p_code:.2f} lines per line of code)")
print(f"if the port holds the prototype's {p_code} lines of code at the base's {sum_total / sum_code:.2f} lines per line of code: {p_code * sum_total / sum_code:.0f} lines; "
      f"tests at the base's {sum_test / sum_total:.2f} times: {p_code * sum_total / sum_code * sum_test / sum_total:.0f} lines")
import numpy as np
widths = [len(line) for name in ("sprout", "bedgrow", "field", "wire", "assemble") for line in (PROTO / f"{name}.py").read_text().splitlines()]
print(f"prototype lines longer than 94 characters (the package's limit) in sprout, bedgrow, field, wire, assemble: {int((np.array(widths) > 94).sum())} of {len(widths)}; "
      f"characters in all {int(np.sum(widths))}, as lines of at most 94: at least {int(np.ceil(np.array(widths) / 94).clip(1).sum())}")
