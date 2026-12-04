import re, collections
S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_v3/instrument_spec_v3.md"
lines = open(S, encoding="utf-8").read().split("\n")
text = "\n".join(lines)
# section headings
heads = {}
for i, l in enumerate(lines, 1):
    m = re.match(r"^(#{2,4}) (\d+(?:\.\d+)?)\.? ", l)
    if m:
        heads[m.group(2)] = i
print("sections:", sorted(heads, key=lambda s: [int(x) for x in s.split(".")]))
# section 9 span
s9 = heads["9"]; s10 = heads["10"]
defined = collections.OrderedDict()
for i in range(s9, s10):
    for m in re.finditer(r"(?:^- |^  |\. )(T-[A-Z]+\d+)\b", lines[i - 1]):
        if lines[i - 1].lstrip().startswith("- " + m.group(1)) or re.search(r"(^|  |\. )" + re.escape(m.group(1)) + r" (\(|[A-Z`\"*])", lines[i - 1]):
            defined.setdefault(m.group(1), i)
refs = collections.defaultdict(list)
for i, l in enumerate(lines, 1):
    for m in re.finditer(r"\bT-[A-Z]+\d+\b", l):
        refs[m.group(0)].append(i)
print("tests defined:", len(defined), list(defined))
print("referenced but not defined:", sorted(set(refs) - set(defined)))
# ranges like 'T-L11 to T-L13', 'T-DS1 to T-DS7'
print("T-S target ref lines:", [i for i, l in enumerate(lines, 1) if re.search(r"\bT-S\b", l)])
# risks
rdef = {m.group(1) for l in lines for m in [re.match(r"^- (R\d+)\. ", l)] if m}
rref = set(re.findall(r"\bR\d+\b", text))
print("risks defined", len(rdef), "referenced not defined:", sorted(rref - rdef, key=lambda s: int(s[1:])))
# decisions
ddef = {m.group(1) for l in lines for m in [re.match(r"^\| (D\d+) \|", l)] if m}
dref = set(re.findall(r"\bD\d+\b", text))
print("decisions defined", sorted(ddef, key=lambda s: int(s[1:])), "ref not def:", sorted(dref - ddef))
# questions
qn = [int(m.group(1)) for l in lines[heads["11"]:heads["12"]] for m in [re.match(r"^(\d+)\. \*\*", l)] if m]
print("questions:", qn)
qref = collections.defaultdict(list)
for i, l in enumerate(lines, 1):
    for m in re.finditer(r"question (\d+)", l):
        qref[int(m.group(1))].append(i)
print("question refs:", {k: v[:6] for k, v in sorted(qref.items())})
# requirement rows Q
qrows = {m.group(1) for l in lines for m in [re.match(r"^\| (Q\d+) \|", l)] if m}
qr = set(re.findall(r"\bQ\d+\b", text))
print("Q rows", len(qrows), "ref not def", sorted(qr - qrows))
# section refs like '(3.16)' that don't exist
sec_refs = collections.defaultdict(list)
for i, l in enumerate(lines, 1):
    for m in re.finditer(r"(?<![\d.])(\d{1,2}\.\d{1,2})(?![\d])", l):
        sec_refs[m.group(1)].append(i)
cands = [s for s in sec_refs if s not in heads and 1 <= int(s.split(".")[0]) <= 12 and int(s.split(".")[1]) <= 20]
# print only those in a context like 'section X.Y' or '(X.Y' 
for s in sorted(cands, key=lambda s: [int(x) for x in s.split(".")]):
    ctx = []
    for i in sec_refs[s]:
        l = lines[i - 1]
        for m in re.finditer(r"(.{0,25})(?<![\d.])" + re.escape(s) + r"(?![\d])(.{0,12})", l):
            before = m.group(1)
            if re.search(r"(\(|section |sections |and |, |to |; |: |in |of )$", before) and not re.search(r"(um|mm|px|V|%|SD|s|GB|ms|seeds|points)\b", m.group(2)[:5]):
                ctx.append((i, (before + s + m.group(2)).strip()))
    if ctx:
        print("no such section?", s, ctx[:4])
