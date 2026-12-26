"""two_rows.py A B OUT EYES [suffix]: pictures of two folders above each other"""
import sys
from PIL import Image
A, B, O, E = sys.argv[1:5]; suf = sys.argv[5] if len(sys.argv) > 5 else ""; E = E.split(","); k = 480
S = Image.new("L", (len(E) * (k + 8), 2 * (k + 8)), 255)
for i, F in enumerate((A, B)):
    for j, e in enumerate(E): S.paste(Image.open(f"{F}/pk_{e}{suf}.png").convert("L").resize((k, k), Image.LANCZOS), (j * (k + 8), i * (k + 8)))
S.save(O)
