"""Pictures the way of a print: up to 1024 pixels as a device exports, and down to 300 as the
prints were brought. python as_print.py IN.png OUT.png [IN OUT ...]"""
import sys

from PIL import Image

for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
    Image.open(a).convert("L").resize((1024, 1024), Image.BICUBIC).resize((300, 300), Image.LANCZOS).save(b)
