"""wrap_source.py FILE ... [--write]: the paragraphs of docstrings and of comments of a Python file of the tree that this work changed (against
/dev/shm/pull_g/before) and that have a line of more than 94 characters, broken anew at 94. No word is changed. Lines of code that are too long are printed."""
import re
import sys
import textwrap
import tokenize
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
BEFORE = Path("/dev/shm/pull_g/before")
WIDTH = 94
write = "--write" in sys.argv


def of_docstrings(path):
    """The lines (from 0) that lie in a string that stands alone as a statement, but for the first and the last."""
    inside = {}
    with open(path, "rb") as file:
        before = None
        for token in tokenize.tokenize(file.readline):
            if token.type == tokenize.STRING and token.string.startswith(('"""', 'f"""')) and (before is None or before in (tokenize.NEWLINE, tokenize.INDENT, tokenize.NL, tokenize.DEDENT, tokenize.ENCODING, tokenize.COMMENT)):
                for n in range(token.start[0] - 1, token.end[0]):
                    inside[n] = (token.start[0] - 1, token.end[0] - 1)
            if token.type not in (tokenize.NL, tokenize.COMMENT):
                before = token.type
    return inside


for name in [a for a in sys.argv[1:] if not a.startswith("--")]:
    path = WT / name
    lines = path.read_text(encoding="utf-8").split("\n")
    old = BEFORE / name
    known = set(old.read_text(encoding="utf-8").split("\n")) if old.exists() else set()
    docs = of_docstrings(path)
    done, n = 0, len(lines) - 1
    while n >= 0:
        line = lines[n]
        if len(line) <= WIDTH or line in known:
            n -= 1
            continue
        comment = re.match(r"(\s*# )", line)
        if n in docs:
            first, last = docs[n]
            indent = re.match(r"\s*", line).group(0)
            mark = re.compile(r"\s*(- |\* |\d+\. )")

            def goes_on(k):
                """A line that is of the paragraph of the one after it."""
                return first < k <= last and lines[k].strip() and re.match(r"\s*", lines[k]).group(0) == indent and not mark.match(lines[k])

            begin = n
            while goes_on(begin) and begin - 1 >= first and lines[begin - 1].strip() and (begin - 1 == first or re.match(r"\s*", lines[begin - 1]).group(0) == indent or mark.match(lines[begin - 1])):
                begin -= 1
                if begin == first or mark.match(lines[begin]):
                    break
            end = n + 1
            while end <= last and goes_on(end) and lines[end].strip() != '"""':
                end += 1
            head = lines[begin]
            lead = re.match(r"\s*(?:\"\"\"|- |\* |\d+\. )?", head).group(0)
        elif comment:
            lead = indent = comment.group(1)
            begin = n
            while begin > 0 and lines[begin - 1].startswith(lead) and lines[begin - 1].strip() != "#":
                begin -= 1
            end = n + 1
            while end < len(lines) and lines[end].startswith(lead) and lines[end].strip() != "#":
                end += 1
        else:
            print(f"{name}:{n + 1}: code: {line.strip()[:110]}")
            n -= 1
            continue
        part = lines[begin:end]
        closing = part[-1].rstrip().endswith('"""') and part[-1].strip() != '"""' and n in docs
        words = " ".join([part[0][len(lead):], *(one[len(indent):] if one.startswith(indent) else one.strip() for one in part[1:])])
        kept = re.sub(r"``[^`]{1,80}``|:\w+:`[^`]{1,80}`", lambda m: m.group(0).replace(" ", "\0"), words)
        new = [one.replace("\0", " ") for one in textwrap.wrap(kept, WIDTH, initial_indent=lead, subsequent_indent=indent, break_long_words=False, break_on_hyphens=False)]
        if closing and len(new[-1]) > WIDTH - 0:
            new = [*new[:-1], new[-1][:-3], indent + '"""']
        assert "".join(" ".join(new).split()).replace("#", "") == "".join(" ".join(part).split()).replace("#", ""), part[0]
        if new == part:
            n = begin - 1
            continue
        lines[begin:end] = new
        done += 1
        print(f"{name}:{begin + 1}: {new[0].strip()[:100]}")
        if write:
            path.write_text("\n".join(lines), encoding="utf-8")
            docs = of_docstrings(path)
        n = begin - 1
    print(done, "paragraphs of", name)
