import re, sys
design = open(sys.argv[1]).read()
add = open(sys.argv[2]).read()
def section(text, head, nxt):
    i = text.index(head); j = text.index(nxt, i + len(head))
    return text[i + len(head):j].strip("\n")
pairs = [("### 4.1 The questions", "### 4.2", "4.1"), ("### 4.9 The rules of reading (to be fixed before the first training)", "### 4.10", "4.9"),
         ("### 4.10 What is kept", "### 4.11", "4.10"), ("### 4.12 What it should resolve (from the small network; what the wider one scatters is not known)", "### 4.13", "4.12"),
         ("### 4.13 The items of `FOR_THE_FINAL_COMPARISON.md`", "### 4.14", "4.13"), ("### 4.14 What it cannot say", "## 5.", "4.14")]
for head, nxt, n in pairs:
    body = section(design, head, nxt).strip()
    print(n, "in the addendum word for word:", body in add, len(body))
# tables of 4.4 (saved starts), 4.6 (draws, variants), 4.7 (blocks) : each cell of each row
for head, nxt, n in [("### 4.6", "### 4.7", "4.6"), ("### 4.7", "### 4.8", "4.7"), ("### 4.8", "### 4.9", "4.8"), ("### 4.5", "### 4.6", "4.5"), ("### 4.4", "### 4.5", "4.4"), ("### 4.2", "### 4.3", "4.2"), ("### 4.3", "### 4.4", "4.3"), ("### 4.11", "### 4.12", "4.11")]:
    body = section(design, head, nxt)
    sentences = [s.strip() for s in re.split(r"(?<=[.:;])\s+|\n\n", body.replace("\n", " ")) if len(s.strip()) > 25]
    add_flat = " ".join(add.split())
    missing = [s for s in sentences if " ".join(s.split()) not in add_flat]
    print(n, f"{len(sentences) - len(missing)} of {len(sentences)} sentences stand in the addendum as they are; not verbatim:")
    for s in missing:
        print("     ~", s[:230])
