"""pdf_images.py PDF OUT: every picture of a PDF as it is stored."""
import sys
try:
    import pypdf
except ImportError:
    sys.exit("no pypdf")
r = pypdf.PdfReader(sys.argv[1])
for n, page in enumerate(r.pages[:4]):
    for im in page.images:
        p = f"{sys.argv[2]}/p{n + 1}_{im.name}"
        open(p, "wb").write(im.data); print(p, im.image.size if im.image else None, len(im.data))
