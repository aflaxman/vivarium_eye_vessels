"""Stage a screened copy of the OCTA working material for a public archive branch.

Allow-list by kind of file, deny-list by folder and name, content checks for anything that could hold
data derived from pictures, a gate for secrets and identifiers, and replacement of the names of scans
and of addresses of persons. Deterministic: the same tree and the same lists give the same copy.

Usage: stage.py SOURCE_ROOT STAGE_ROOT [--extra-deny FILE] [--extra-allow FILE] [--reviewed MANIFEST]
                [--cuts FILE] [--private-patterns FILE] [--private-names FILE] [--overlay DIR]
                [--prune-names FILE] [--prune-paths FILE] [--only FILE] [--add-paths FILE] [--not-newer FILE]

--extra-deny        paths or patterns (fnmatch, relative to SOURCE_ROOT) that are left out whatever they are
--extra-allow       paths that someone has opened and found to hold parameters, simulated material or plain
                    numbers only: the rules on names and contents are not applied to them (the gate is)
--reviewed          the manifest of an earlier staged copy that reviewers have read: a file whose bytes are
                    those of that copy is kept as it was reviewed; the rules on names and contents that
                    were added since apply to everything that is new or has changed
--cuts              passages that are not copied: path<TAB>start<TAB>end, two regular expressions that are
                    looked for at the starts of lines; what lies from the start up to the end is replaced
                    by one line that says so. A passage that is not found ends the run with exit code 4
--private-patterns  regular expressions, one per line (name<TAB>pattern), that must not occur in the copy;
                    they are identifiers that the script itself must not hold, so the file is not published
--private-names     exact names of scans and subjects of real data sets, one per line, to be replaced;
                    read from the folders of the data, not published
--overlay           (added for the second snapshot) a folder whose files are staged as if they lay at the same
                    relative path under SOURCE_ROOT, in place of the file of the source if there is one. Every
                    rule and the gate apply to them as to any other file; OVERLAID.tsv names them

Added for the third snapshot, in which a second folder is staged of which whole places are closed:
--prune-names       names of folders that are never entered, wherever they lie, one per line: nothing inside them
                    is listed, opened or counted; NOT_ENTERED.tsv names the folders (not what they hold)
--prune-paths       the same for folders by their path (fnmatch patterns, relative to SOURCE_ROOT)
--only              patterns (fnmatch, relative to SOURCE_ROOT): a file that matches none of them is no part of the
                    copy; it is not opened, and it is counted in one row of LEFT_OUT.md
--add-paths         exact paths of files that are taken although a folder that is not entered holds them: files
                    that an earlier snapshot has published from such a folder. Each is looked for by its path;
                    the folder is not listed
--not-newer         pattern<TAB>path of a reference file (relative to SOURCE_ROOT) per line: of the files that
                    match the pattern only those are taken that were not written after the reference file
A file on the allow list that ends in .sha256 is copied as text (the digest by which a text was fixed).

Beside STAGE_ROOT it writes MANIFEST.tsv, LEFT_OUT.md, LEFT_OUT_BY_CONTENT.tsv, GATE.tsv, LISTED.tsv,
addresses_removed.tsv, names_replaced.tsv, passages_cut.tsv, OVERLAID.tsv and NOT_ENTERED.tsv. The exit code is 3
when the gate has refused a file.
"""
from __future__ import annotations

import argparse
import csv
import fnmatch
import hashlib
import io
import json
import os
import re
import shutil
from collections import Counter
from pathlib import Path

DENY_DIRS = {
    "data", "dl", "dl_imaging", "repos", "venv", "site-packages", "node_modules", "__pycache__", ".git",
    "restricted", "rose_page", "fulltext", ".ipynb_checkpoints", "_repos",
    "txt", "pdf", "papers", "articles", "html", "xml", "downloads", "download", "_user_supplied",
}
DENY_DIR_PREFIXES = ("pdf_", "dl_", "pmc")
DENY_DIR_WORDS = re.compile(r"(fetched|downloaded|cloned|vendor|supplied)", re.I)
DENY_NAMES = re.compile(
    r"^(pmc\d+|pmid[_-]?\d+|esummary|efetch|elink|epmc_|notes_progress|licen[cs]e|notice|terms|citation|copying)"
    r"|_progress\.txt$", re.I)
ARTICLE_MARKS = ("\nabstract", "\nintroduction", "\nmethods", "\nresults", "\ndiscussion", "\nreferences", "copyright",
                 "©", "all rights reserved", "creative commons", "received:", "accepted:", "corresponding author")
PUBLISHING_MARKS = ("all rights reserved", "received:", "accepted:", "corresponding author", "©")
CODE = {".py", ".sh", ".js", ".patch", ".diff"}
DOCS = {".md"}
TABLES = {".json", ".jsonl"}
TEXTS = {".txt", ".log", ".md5"}
OUT_DIRS = ("round2/judging/anatomy/", "round3/judging/anatomy_a/", "round3/judging/anatomy_b/", "round3/combined/")
CHECKSUM_NAMES = {"MD5SUMS", "SHA256SUMS"}  # .out files are the printed output of jobs: copied as logs in OUT_DIRS only
CONFIG = {".yaml", ".yml"}
SUMMARY_WORD = re.compile(
    r"^(results?|reports?|measured|summar(y|ies)|tables?|rules?|fit(s|ted)?|stats?|statistics|scores?|verdicts?|"
    r"findings?|param(s|eters?)?|config(s|uration)?|splits?|manifest|searches|sources|checks?|tests?|plans?|costs?|"
    r"targets?|references?|records?)$")
REAL_SET_IN_NAME = re.compile(
    r"(rose|aroma|octagon|giarratano|octa_?500|cardiff|edmond|fsocta|soul|drac|woives|foctair|coips|cvd|mgh|tomraw)",
    re.I)
RAW_VOLUME = re.compile(r"(tomraw|tomdark|mgh_fc_octa|30334420)", re.I)
RAW_VOLUME_DIRS = {"rawlaw"}  # everything measured on the raw OCT volume: code and prose only
MAX = {"code": 1_000_000, "docs": 2_000_000, "tables": 256_000, "texts": 100_000, "config": 100_000,
       "csv": 100_000, "allowed": 5_000_000}
OWN_IN_DATA = re.compile(r"^data/(inventory\.md|inventory_checked\.md|_logs/[^/]+\.md|_scripts/[^/]+\.(py|sh))$")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.(com|org|net|edu|gov|int|info|eu|io|ai|cn|de|uk|fr|es|it|jp|kr|ch|at|nl|se|no|dk|fi|be|pt|pl|ru|au|nz|ca|us|in|br|mx|sg|hk|tw|il|ir|tr|gr|ie|cz|hu)\b")
KEEP_ADDRESSES = ("noreply@anthropic.com",)
KEEP_ADDRESS_FILES = ("__about__.py",)  # the package's own public contact
NUMBER = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$")
NUMBER_IN_LINE = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")
STRIPPED = "[](){}<>'\"|:=`*"
DIGEST = re.compile(r"^[0-9a-f]{32,128}$")
TEXT_KEYS = {"abstract": 300, "abstracttext": 300, "fulltext": 300, "full_text": 300, "snippet": 300, "html": 300,
             "body": 300, "description": 1500}

# What must not be in a public copy. A file with a hit is not copied and the run ends with exit code 3.
GATE = {
    "key of a cloud service": r"\bAKIA[0-9A-Z]{16}\b",
    "token of a code host": r"\b(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|glpat-[A-Za-z0-9_-]{16,})",
    "key of an API": r"(?<![A-Za-z0-9])(sk|rk)-[A-Za-z0-9_-]{24,}",
    "token of a model host": r"\bhf_[A-Za-z0-9]{20,}",
    "token of a chat service": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "signed web token": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "ssh key": r"\bssh-(rsa|ed25519|dss) AAAA[A-Za-z0-9+/]{20,}",
    "user and password in an address": r"\b[a-z][a-z0-9+.-]*://[^/\s:@'\"<>{}$]+:[^/\s:@'\"<>{}$]+@[A-Za-z0-9]",
    "authorisation header": r"(?i)\b(proxy-)?authorization\s*[:=]\s*['\"]?(bearer|basic|token)\s+[A-Za-z0-9._~+/=-]{8,}",
    "cookie": r"(?i)\b(set-)?cookie\s*:\s*[^\s=;]+=[^\s;]{8,}",
    "signed address": r"(?i)[?&](x-amz-[a-z-]+|signature|sig|token|api_?key|access_token|rlkey|key)=[A-Za-z0-9%._~+/-]{8,}",
    "secret in an assignment": r"(?m)^\s*(export\s+)?[A-Z][A-Z0-9_]*(TOKEN|API_?KEY|SECRET|PASSWORD|PASSWD)[A-Z0-9_]*=['\"]?(?![$'\"\s<{])\S{6,}",
    "link to a file share": r"(?i)\b(dropbox\.com/s|drive\.google\.com/|docs\.google\.com/|1drv\.ms/|onedrive\.live\.com/|box\.com/s/|wetransfer\.com/)",
    "private document": r"(?i)(claude\.ai/(artifact|chat|project|share)s?/|\bclaude docs?\b[^\n]{0,60}\b[0-9a-f]{8}-[0-9a-f]{4}-|\"kind\"\s*:\s*\"project\"[^\n]{0,60}\b[0-9a-f]{8}-[0-9a-f]{4}-)",
    "identifier of an account": r"\b(org|user|acct|account)_[0-9A-Za-z]{16,}\b",
    "home of a person": r"(/home/(?!user\b|runner\b)[a-z][a-z0-9_.-]*|/Users/(?!Shared\b)[A-Za-z][A-Za-z0-9_.-]*|\b[A-Z]:\\Users\\)",
}
GATE_NOT_IN_CODE = {  # an environment printed into a log; in code these are ordinary lines
    "dump of an environment": r"(?m)^(PATH|HOME|USER|LOGNAME|[A-Z_]*PROXY)=\S+",
}
PATCH_PERSON = re.compile(r"(?mi)^(From|Author|Signed-off-by|Co-authored-by):.*@(?!.*noreply)")
FOREIGN_HEADER = re.compile(r"(?mi)^\s*(#|//|\*|/\*|\"\"\")?\s*(copyright \(c\)|copyright \d{4}|licensed under|spdx-license-identifier|@author|authors?:)")
# Listed for a reader, not refused.
LISTED = {
    "link to a chat session": r"claude\.ai/code/session_[0-9A-Za-z]+",
    "path of a transcript": r"/root/\.claude/projects/",
}
# Names of scans and subjects of real data sets: replaced in what is copied.
NAME_PATTERNS = [
    ("scan of AROMA", r"MRCC \d-\d{3}(?: \dx\d)?"),
    ("dated file of AROMA", r"[A-Za-z0-9]+_Angio_20\(\d+mmx\d+mm\)_\d{2}-\d{2}-\d{4}_\d{2}-\d{2}-\d{2}_O[SD]_sn\d+"),
    ("code of AROMA", r"__ORNET__[A-Z0-9]+"),
    ("participant of the Cardiff set", r"ISSF[-_ ]?\d+(?:_MLP)?(?:_\d{8}_\d{6})?"),
    ("scan of the Edmond set", r"BH-OCTA-HD-\d+"),
    ("file of COIPS", r"\b[A-Za-z]{2}\d{5}(?:-[A-Za-z]?\d)?_\d{8}_\d{6}"),
    ("file of OCTA-CVD", r"\b\d{14}-\d_[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}"),
]
NAME_REMOVED = "<name of a scan removed>"
CUT_MARK = "[Left out of this copy: a passage written for the owner of the project.]\n\n"
GATE_COMPILED = [(name, re.compile(pattern)) for name, pattern in GATE.items()]
GATE_NOT_IN_CODE_COMPILED = [(name, re.compile(pattern)) for name, pattern in GATE_NOT_IN_CODE.items()]
KINDS = {**{s: "code" for s in CODE}, **{s: "docs" for s in DOCS}, **{s: "tables" for s in TABLES}, ".csv": "csv",
         **{s: "texts" for s in TEXTS}, **{s: "config" for s in CONFIG}}


def read_text(path: Path) -> str | None:
    """The text of a file with its line ends as they are, or None if it is no UTF-8 text."""
    try:
        return path.read_bytes().decode("utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def name_parts(name: str) -> list[str]:
    return [part for part in re.split(r"[^a-z]+", name.lower()) if part]


def says_summary(name: str) -> bool:
    return any(SUMMARY_WORD.match(part) for part in name_parts(Path(name).stem))


def pure_numbers(obj: object) -> int:
    """How many numbers a list holds if it is made of numbers and of lists of numbers only, else -1."""
    if isinstance(obj, bool):
        return -1
    if isinstance(obj, (int, float)):
        return 1
    if isinstance(obj, list) and obj:
        total = 0
        for item in obj:
            count = pure_numbers(item)
            if count < 0:
                return -1
            total += count
        return total
    return -1


def json_facts(objs: list[object]) -> dict[str, int | str]:
    """Counts that say whether a JSON table could hold a picture, a mask or traced lines in some form."""
    facts: dict[str, int | str] = {"numbers": 0, "longest_numbers": 0, "longest_records": 0, "dense_string": 0,
                                   "digit_string": 0, "digits_in_strings": 0, "text_key": ""}
    stack: list[object] = [objs] if len(objs) > 1 else list(objs)
    while stack:
        o = stack.pop()
        if isinstance(o, bool) or o is None:
            continue
        if isinstance(o, (int, float)):
            facts["numbers"] += 1
        elif isinstance(o, str):
            length = len(o)
            if length >= 16 and not DIGEST.match(o):
                digits = sum(ch.isdigit() for ch in o)
                if digits >= 0.4 * length:
                    facts["digits_in_strings"] += digits
                    if length > 500:
                        facts["digit_string"] = max(facts["digit_string"], length)
                if length > 2000 and o.count(" ") + o.count("\n") < 0.02 * length:
                    facts["dense_string"] = max(facts["dense_string"], length)
        elif isinstance(o, dict):
            for key, value in o.items():
                limit = TEXT_KEYS.get(str(key).lower())
                if limit is not None and isinstance(value, str) and len(value) > limit:
                    facts["text_key"] = str(key)
            stack.extend(o.values())
        elif isinstance(o, list):
            count = pure_numbers(o)
            if count > 0:
                facts["longest_numbers"] = max(facts["longest_numbers"], count)
            if sum(isinstance(item, dict) for item in o) > facts["longest_records"]:
                facts["longest_records"] = sum(isinstance(item, dict) for item in o)
            stack.extend(o)
    return facts


def table_ok(path: Path) -> str | None:
    """None if a JSON table may go in, else the reason it may not."""
    text = read_text(path)
    if text is None:
        return "not text"
    try:
        if path.suffix == ".jsonl":
            objs = [json.loads(line) for line in text.splitlines() if line.strip()]
        else:
            objs = [json.loads(text)]
    except (json.JSONDecodeError, RecursionError):
        return "not valid JSON"
    try:
        facts = json_facts(objs)
    except RecursionError:
        return "not valid JSON"
    if path.suffix == ".jsonl":
        facts["longest_records"] = max(facts["longest_records"], sum(isinstance(o, dict) for o in objs))
    if facts["longest_numbers"] > 256:
        return "a list of more than 256 numbers"
    if facts["longest_records"] > 200:
        return "a list of more than 200 records"
    if facts["numbers"] > 5_000:
        return "more than 5,000 numbers"
    if facts["dense_string"]:
        return "a string of more than 2,000 characters without spaces"
    if facts["digit_string"]:
        return "a string of more than 500 characters that is mostly digits"
    if facts["digits_in_strings"] > 4_000:
        return "more than 4,000 digits inside strings"
    if facts["text_key"]:
        return f"a long text under the key '{facts['text_key']}'"
    return None


def tokens_of(text: str) -> list[str]:
    return [t for t in (raw.strip(STRIPPED) for raw in re.split(r"[\s,;]+", text)) if t]


def longest_number_run(tokens: list[str]) -> int:
    longest = run = 0
    for token in tokens:
        if NUMBER.match(token):
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return longest


def most_repeated_shape(text: str) -> int:
    """How often the most frequent shape of a line with two numbers or more occurs."""
    shapes: Counter[str] = Counter()
    for line in text.splitlines():
        if len(NUMBER_IN_LINE.findall(line)) >= 2:
            shapes[" ".join(NUMBER_IN_LINE.sub("0", line).split())] += 1
    return max(shapes.values(), default=0)


def text_art(text: str) -> bool:
    run = 0
    for line in text.splitlines():
        if len(line) >= 24 and len(set(line)) <= 5:
            run += 1
            if run >= 10:
                return True
        else:
            run = 0
    return False


def long_token(text: str) -> bool:
    """An unbroken token of more than 400 characters that is no path and no address."""
    for token in text.split():
        if len(token) <= 400:
            continue
        core = token.strip("'\"()[]{},;")
        looks_like_path = core.startswith(("/", "./", "../", "~/", "$", "http://", "https://")) and "+" not in core
        if not looks_like_path or any(len(part) > 100 for part in core.split("/")):
            return True
    return False


def content_ok(text: str, kind: str) -> str | None:
    """The checks that every file of text passes, whatever it is called."""
    tokens = tokens_of(text)
    if longest_number_run(tokens) > 300:
        return "a run of more than 300 numbers"
    limit = 300 if kind == "docs" else 200
    if kind not in ("code", "config") and most_repeated_shape(text) > limit:
        return f"more than {limit} lines of one shape with numbers"
    if text_art(text):
        return "a block drawn with characters"
    if long_token(text):
        return "an unbroken run of more than 400 characters"
    if "data:image" in text or ";base64," in text:
        return "an embedded image"
    return None


def text_ok(path: Path) -> str | None:
    text = read_text(path)
    if text is None:
        return "not text"
    lowered = text.lower()
    if sum(1 for mark in ARTICLE_MARKS if mark in lowered) >= 4:
        return "reads like the text of an article"
    return content_ok(text, "texts")


def csv_ok(path: Path) -> str | None:
    text = read_text(path)
    if text is None:
        return "not text"
    rows = list(csv.reader(io.StringIO(text)))
    numeric_rows = sum(1 for row in rows if sum(1 for c in row if NUMBER.match(c.strip())) >= 3)
    if numeric_rows > 300:
        return "more than 300 rows with three numeric columns or more"
    return content_ok(text, "csv")


def doc_ok(path: Path) -> str | None:
    text = read_text(path)
    if text is None:
        return "not text"
    lowered = text.lower()
    if sum(1 for mark in ARTICLE_MARKS if mark in lowered) >= 5 and any(mark in lowered for mark in PUBLISHING_MARKS):
        return "reads like the text of an article"
    rows = longest = 0
    for line in text.splitlines():
        rows = rows + 1 if line.lstrip().startswith("|") else 0
        longest = max(longest, rows)
    if longest > 300:
        return "a table of more than 300 rows"
    return content_ok(text, "docs")


def code_ok(path: Path) -> str | None:
    text = read_text(path)
    if text is None:
        return "not text"
    if path.suffix in (".patch", ".diff") and PATCH_PERSON.search(text):
        return "a patch that names a person with an address"
    if FOREIGN_HEADER.search(text):
        return "code with a licence or author line"
    return content_ok(text, "code")


def gate_hits(text: str, suffix: str, private: list[tuple[str, re.Pattern[str]]]) -> list[tuple[str, int]]:
    """(name of the pattern, line number) for everything in the text that a public copy must not hold."""
    hits: list[tuple[str, int]] = []
    patterns = GATE_COMPILED if suffix in CODE else GATE_COMPILED + GATE_NOT_IN_CODE_COMPILED
    for name, pattern in patterns + private:
        for match in pattern.finditer(text):
            hits.append((name, text.count("\n", 0, match.start()) + 1))
    return hits


def decide(rel: Path, path: Path, extra_deny: set[str], extra_allow: set[str] = frozenset(),
           as_reviewed: bool = False) -> tuple[bool, str]:
    parts = set(rel.parts[:-1])
    if any(fnmatch.fnmatchcase(rel.as_posix(), pattern) for pattern in extra_deny):
        return False, "named by the review"
    if rel.parts[0] == "data":
        if not OWN_IN_DATA.match(rel.as_posix()):
            return False, "folder of downloads, third-party code, an environment or restricted data"
        parts = set()
    if parts & DENY_DIRS or any(part.lower().startswith(DENY_DIR_PREFIXES) or DENY_DIR_WORDS.search(part) for part in parts):
        return False, "folder of downloads, third-party code, an environment or restricted data"
    allowed = rel.as_posix() in extra_allow
    if DENY_NAMES.search(path.name) and not allowed:
        return False, "a download, a dump of a literature service, a licence text or a scratch note, by its name"
    if path.is_symlink():
        return False, "a link"
    suffix = path.suffix.lower()
    size = path.stat().st_size
    lower = rel.as_posix().lower()
    known = allowed or as_reviewed
    kind = KINDS.get(suffix)
    if (suffix == ".out" and rel.as_posix().startswith(OUT_DIRS)) or path.name in CHECKSUM_NAMES:
        kind = "texts"
    if kind is None and allowed and suffix == ".sha256":
        kind = "texts"
    if kind is None:
        return False, f"kind of file not copied ({suffix or 'no suffix'})"
    if size > (MAX["allowed"] if allowed else MAX[kind]):
        return False, f"{kind} file over the size limit"
    if as_reviewed:
        return True, f"{kind}, as reviewed"
    if allowed:
        return (read_text(path) is not None), f"{kind}, on the allow list"
    if kind == "code":
        why = code_ok(path)
        return (why is None), (why or "code")
    if kind == "docs":
        why = doc_ok(path)
        return (why is None), (why or "document")
    # data files from here on
    if parts & RAW_VOLUME_DIRS or RAW_VOLUME.search(lower):
        return False, "measured on the raw volume: only code and prose are copied"
    if "rose" in lower:
        return False, "a data file with ROSE in its path"
    if REAL_SET_IN_NAME.search(path.name) and not known:
        return False, "a data file named after a real data set"
    text = read_text(path)
    if text is None:
        return False, "not text"
    if RAW_VOLUME.search(text):
        return False, "measured on the raw volume: only code and prose are copied"
    if kind == "tables":
        if not says_summary(path.name):
            return False, "table whose name does not say it is a summary"
        why = table_ok(path)
        return (why is None), (why or "summary table")
    if kind == "csv":
        if not says_summary(path.name):
            return False, "csv whose name does not say it is a summary"
        why = csv_ok(path)
        return (why is None), (why or "summary csv")
    if kind == "texts":
        why = text_ok(path)
        return (why is None), (why or "text or log")
    why = content_ok(text, "config")
    return (why is None), (why or "configuration")


def without_addresses(text: str, name: str) -> tuple[str, int]:
    if name in KEEP_ADDRESS_FILES:
        return text, 0
    strangers = [m.group(0) for m in EMAIL.finditer(text) if m.group(0).lower() not in KEEP_ADDRESSES]
    if not strangers:
        return text, 0
    text = EMAIL.sub(lambda m: m.group(0) if m.group(0).lower() in KEEP_ADDRESSES else "<address removed>", text)
    return text, len(strangers)


def without_passage(text: str, start: str, end: str) -> str | None:
    """The text without what lies from a line that starts with `start` up to one that starts with `end`."""
    first = re.search(start, text, flags=re.M)
    if first is None:
        return None
    last = re.search(end, text[first.end():], flags=re.M)
    if last is None:
        return None
    return text[:first.start()] + CUT_MARK + text[first.end() + last.start():]


def lines_of(path: Path | None) -> list[str]:
    if path is None:
        return []
    return [line.rstrip("\n") for line in path.read_text().splitlines() if line.strip() and not line.startswith("#")]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("stage", type=Path)
    parser.add_argument("--extra-deny", type=Path)
    parser.add_argument("--extra-allow", type=Path)
    parser.add_argument("--reviewed", type=Path)
    parser.add_argument("--cuts", type=Path)
    parser.add_argument("--private-patterns", type=Path)
    parser.add_argument("--private-names", type=Path)
    parser.add_argument("--overlay", type=Path)
    parser.add_argument("--prune-names", type=Path)
    parser.add_argument("--prune-paths", type=Path)
    parser.add_argument("--only", type=Path)
    parser.add_argument("--add-paths", type=Path)
    parser.add_argument("--not-newer", type=Path)
    args = parser.parse_args()
    source, stage = args.source.resolve(), args.stage.resolve()
    extra_deny = {line.strip() for line in lines_of(args.extra_deny)}
    extra_allow = {line.strip() for line in lines_of(args.extra_allow)}
    reviewed: dict[str, str] = {}
    for line in lines_of(args.reviewed):
        rel_text, _, digest = line.split("\t")
        reviewed[rel_text] = digest
    cuts: dict[str, list[tuple[str, str]]] = {}
    for line in lines_of(args.cuts):
        rel_text, start, end = line.split("\t")
        cuts.setdefault(rel_text, []).append((start, end))
    cuts_made: list[tuple[str, int]] = []
    private = [(name, re.compile(pattern)) for name, pattern in (line.split("\t", 1) for line in lines_of(args.private_patterns))]
    names = [(label, re.compile(pattern)) for label, pattern in NAME_PATTERNS]
    exact = sorted({line.strip() for line in lines_of(args.private_names)}, key=lambda s: (-len(s), s))
    if exact:
        names.append(("name from the folders of a real data set", re.compile(
            r"(?<![A-Za-z0-9])(" + "|".join(re.escape(name) for name in exact) + r")(?![A-Za-z0-9])")))
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    kept: list[tuple[str, int, str]] = []
    why_not: Counter[str] = Counter()
    why_not_bytes: Counter[str] = Counter()
    kinds: Counter[str] = Counter()
    by_content: list[tuple[str, str]] = []
    gate: list[tuple[str, str, int]] = []
    listed: Counter[tuple[str, str]] = Counter()
    addresses_removed: dict[str, int] = {}
    names_replaced: Counter[tuple[str, str]] = Counter()
    folder_reasons = ("folder of downloads, third-party code, an environment or restricted data", "named by the review",
                      "a link")
    prune_names = {line.strip() for line in lines_of(args.prune_names)}
    prune_paths = [line.strip() for line in lines_of(args.prune_paths)]
    only = [line.strip() for line in lines_of(args.only)]
    not_newer = [(pattern, (source / reference).stat().st_mtime_ns) for pattern, reference in
                 (line.split("\t") for line in lines_of(args.not_newer))]
    entries: dict[Path, Path] = {}
    not_entered: list[str] = []
    for root, folders, names_here in os.walk(source, followlinks=False):
        here = Path(root)
        rel_here = here.relative_to(source)
        for folder in sorted(folders):
            rel_folder = (rel_here / folder).as_posix()
            if (here / folder).is_symlink():
                entries[rel_here / folder] = here / folder
                folders.remove(folder)
            elif folder in prune_names or any(fnmatch.fnmatchcase(rel_folder, pattern) for pattern in prune_paths):
                not_entered.append(rel_folder)
                folders.remove(folder)
        for name in names_here:
            entries[rel_here / name] = here / name
    for line in lines_of(args.add_paths):
        rel = Path(line.strip())
        if (source / rel).is_file() and not (source / rel).is_symlink():
            entries[rel] = source / rel
    overlaid: list[tuple[str, str]] = []
    if args.overlay is not None:
        overlay = args.overlay.resolve()
        for path in sorted(overlay.rglob("*")):
            if path.is_file() or path.is_symlink():
                rel = path.relative_to(overlay)
                overlaid.append((rel.as_posix(), "in place of the file of the source" if rel in entries else "added"))
                entries[rel] = path
    for rel, path in sorted(entries.items()):
        if set(rel.parts[:-1]) & {"venv", "site-packages", ".git", "__pycache__", "node_modules"}:
            why_not["environment, cache or nested repository"] += 1
            continue
        if only and not any(fnmatch.fnmatchcase(rel.as_posix(), pattern) for pattern in only):
            why_not["not one of the places and kinds that this snapshot takes of this folder"] += 1
            continue
        if any(fnmatch.fnmatchcase(rel.as_posix(), pattern) and path.lstat().st_mtime_ns > limit
               for pattern, limit in not_newer):
            why_not["written after the text of this folder was fixed"] += 1
            continue
        as_reviewed = False
        if rel.as_posix() in reviewed and not path.is_symlink() and path.stat().st_size <= MAX["docs"]:
            text = read_text(path)
            if text is not None:
                first, _ = without_addresses(text, path.name)
                as_reviewed = hashlib.sha256(first.encode("utf-8")).hexdigest() == reviewed[rel.as_posix()]
        ok, why = decide(rel, path, extra_deny, extra_allow, as_reviewed)
        if ok and any(pattern.search(rel.as_posix()) for _, pattern in names):
            ok, why = False, "a file named after a scan or a subject of a real data set"
        if not ok:
            why_not[why] += 1
            try:
                why_not_bytes[why] += path.lstat().st_size
            except OSError:
                pass
            if why not in folder_reasons and not why.startswith("kind of file not copied"):
                by_content.append((rel.as_posix(), why))
            continue
        text = read_text(path)
        if text is None:
            why_not["not text"] += 1
            continue
        for start, end in cuts.get(rel.as_posix(), []):
            shorter = without_passage(text, start, end)
            if shorter is None:
                print(f"A PASSAGE TO CUT WAS NOT FOUND in {rel.as_posix()}: {start}")
                raise SystemExit(4)
            cuts_made.append((rel.as_posix(), len(text) - len(shorter)))
            text = shorter
        hits = gate_hits(text, path.suffix.lower(), private)
        if hits:
            for name, line_number in hits[:20]:
                gate.append((rel.as_posix(), name, line_number))
            why_not["refused by the gate for secrets and identifiers"] += 1
            continue
        for name, pattern in LISTED.items():
            count = len(re.findall(pattern, text))
            if count:
                listed[(name, rel.as_posix())] = count
        text, removed = without_addresses(text, path.name)
        if removed:
            addresses_removed[rel.as_posix()] = removed
        for label, pattern in names:
            text, count = pattern.subn(NAME_REMOVED, text)
            if count:
                names_replaced[(rel.as_posix(), label)] += count
        data = text.encode("utf-8")
        target = stage / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        kept.append((rel.as_posix(), len(data), hashlib.sha256(data).hexdigest()))
        kinds[why] += 1
    out = stage.parent
    (out / "MANIFEST.tsv").write_text("".join(f"{p}\t{n}\t{h}\n" for p, n, h in kept))
    lines = ["| left out because | files | MB |", "|---|---|---|"]
    for why, count in sorted(why_not.items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append(f"| {why} | {count} | {why_not_bytes[why] / 1e6:.1f} |")
    lines += ["", f"Kept: {len(kept)} files, {sum(n for _, n, _ in kept) / 1e6:.1f} MB.", "",
              f"Addresses of persons were replaced by '<address removed>' in {len(addresses_removed)} files "
              f"({sum(addresses_removed.values())} places).",
              f"Names of scans and subjects of real data sets were replaced by '{NAME_REMOVED}' in "
              f"{len({p for p, _ in names_replaced})} files ({sum(names_replaced.values())} places).",
              f"Passages written for the owner of the project were cut from {len({p for p, _ in cuts_made})} files "
              f"({len(cuts_made)} passages).",
              "", "`LEFT_OUT_BY_CONTENT.tsv` names every file that a rule on names or contents left out."]
    if not_entered:
        lines += ["", f"{len(not_entered)} folders were not entered, by their names or their paths: what they hold was "
                  "not listed, opened or counted (`NOT_ENTERED.tsv`)."]
    (out / "LEFT_OUT.md").write_text("\n".join(lines) + "\n")
    def nameless(text: str) -> str:
        for _, pattern in names:
            text = pattern.sub(NAME_REMOVED, text)
        return text

    (out / "LEFT_OUT_BY_CONTENT.tsv").write_text("".join(f"{nameless(p)}\t{why}\n" for p, why in by_content))
    (out / "GATE.tsv").write_text("".join(f"{p}\t{name}\t{line}\n" for p, name, line in gate))
    (out / "LISTED.tsv").write_text("".join(f"{name}\t{p}\t{count}\n" for (name, p), count in sorted(listed.items())))
    (out / "addresses_removed.tsv").write_text("".join(f"{k}\t{v}\n" for k, v in sorted(addresses_removed.items())))
    missing = sorted(set(cuts) - {p for p, _ in cuts_made})
    if missing:
        print(f"FILES WITH A PASSAGE TO CUT WERE NOT COPIED: {missing}")
    (out / "passages_cut.tsv").write_text("".join(f"{p}\t{n}\n" for p, n in cuts_made))
    (out / "OVERLAID.tsv").write_text("".join(f"{p}\t{how}\n" for p, how in overlaid))
    (out / "NOT_ENTERED.tsv").write_text("".join(f"{nameless(p)}\n" for p in sorted(not_entered)))
    (out / "names_replaced.tsv").write_text(
        "".join(f"{p}\t{label}\t{count}\n" for (p, label), count in sorted(names_replaced.items())))
    print(f"kept {len(kept)} files, {sum(n for _, n, _ in kept) / 1e6:.1f} MB")
    for kind, count in sorted(kinds.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  {kind}: {count}")
    print("\n".join(lines))
    if gate:
        print(f"\nTHE GATE REFUSED {len({p for p, _, _ in gate})} FILES: see GATE.tsv")
        raise SystemExit(3)


if __name__ == "__main__":
    main()
