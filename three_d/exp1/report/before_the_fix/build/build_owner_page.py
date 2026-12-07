"""Writes report/summary_for_the_owner.md from report/build/owner/for_the_owner.md.

The page for the owner has one source, the file under build/owner, as report.md has its parts. This script copies it
and refuses a page of more than 250 words (counted by spaces, the title with them).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
source = HERE / "owner" / "for_the_owner.md"
text = source.read_text()
words = len(text.split())
if words > 250:
    sys.exit(f"the page for the owner has {words} words; the limit is 250")
(HERE.parent / "summary_for_the_owner.md").write_text(text)
print(f"summary_for_the_owner.md written: {words} words")
