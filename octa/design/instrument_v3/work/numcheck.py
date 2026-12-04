"""List the numbers of the new parts that occur in none of the cited files."""
import re, sys, glob
from pathlib import Path
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
W = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base")
corpus_files = [
    O/"design/instrument_spec.md", O/"design/NOTE_instrument_amendment_1905.md",
    O/"rawlaw/verify/raw_verify.md", O/"rawlaw/raw_answer.md",
    O/"continuity/verify/verify_answer.md", O/"continuity/model/model_answer.md",
    O/"round2/judging/render/update.md", O/"round2/judging/render/README.md",
    O/"forms/verify/verify_answer.md", O/"forms/fit/fit_answer.md", O/"forms/content/content_answer.md",
    O/"round2/judging/transfer/verify.md", O/"round2/judging/transfer/results.md",
    O/"round2/judging/sets/README.md", O/"grader/verify/verify_answer.md", O/"grader/rules_answer.md",
    O/"grader/runs/out/tables.md", O/"design/v3/capillaries_spec_v3.md",
    O/"design/instrument_v3/LAST_CHECK_RESULT.md", O/"design/instrument_v3/NOTE_FROM_THE_COORDINATOR_0220.md",
    O/"design/instrument_v3/work/journal_departures.txt", O/"eval/few_dev/addendum.md", O/"eval/few_dev/results.md",
    W/"docs/model.md", W/"docs/validation.md", W/"CLAUDE.md",
]
corpus_files += [Path(p) for p in glob.glob(str(W/"src/vivarium_eye_vessels/octa/*.py"))]
corpus_files += [W/"src/vivarium_eye_vessels/vnv/octa_measures.py"]
corpus = ""
for f in corpus_files:
    try: corpus += "\n" + f.read_text(errors="replace")
    except Exception as e: print("MISSING", f, e)
corpus_nocomma = corpus.replace(",", "")
num = re.compile(r"(?<![\w.])[-+]?\d+\.\d+(?![\w])|(?<![\w.,])\d{1,3}(?:,\d{3})+(?![\w])")
for name in sys.argv[1:]:
    text = Path("parts", name).read_text()
    missing = []
    for m in num.finditer(text):
        tok = m.group(0).lstrip("+-")
        if tok in corpus or tok.replace(",", "") in corpus_nocomma: continue
        line = text.count("\n", 0, m.start()) + 1
        ctx = text[max(0, m.start()-45): m.end()+25].replace("\n", " ")
        missing.append((line, tok, ctx))
    print(f"== {name}: {len(missing)} numbers found in no cited file")
    for line, tok, ctx in missing: print(f"   {line:4d} {tok:>10}  ...{ctx}")
