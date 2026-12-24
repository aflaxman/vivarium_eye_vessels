"""counts_of_tests.py [--write]: the numbers of tests that the documents state, beside those that pytest collects now, and
with --write put in their places (CLAUDE.md, README.rst, CHANGELOG.rst, docs/model.md, docs/validation.md).

    run.sh wt counts_of_tests.py --write

The places are those that tests/test_documents.py holds, found by its own patterns, and four more: the count of README.rst and
those of the entry of CHANGELOG.rst. How many tests are skipped without data (143, 125, 104 ...) is not touched."""
import re
import sys

import test_documents as T

by_file = T.collected_tests()
total = sum(by_file.values())
instrument = sum(c for f, c in by_file.items() if T.OF_THE_INSTRUMENT.match(f))
of_vnv = sum(c for f, c in by_file.items() if f.startswith("tests/test_vnv_"))
other_vnv = of_vnv - sum(c for f, c in by_file.items() if f.startswith("tests/test_vnv_octa_"))
rest = total - instrument - other_vnv
print("suite", total, "instrument", instrument, "other vnv", other_vnv, "rest", rest)


def loose(pattern):
    """A pattern in which a space also finds a break of a line."""
    text = pattern.pattern if hasattr(pattern, "pattern") else pattern
    return re.compile(re.sub(r"(?<!\\)(?:\\ | )", r"\\s+", text), re.M)


def like(old, new):
    return f"{new:,}" if "," in old else str(new)


changes = {}
CHANGELOG = T.README.with_name("CHANGELOG.rst")
for path in (T.NOTES, T.README, CHANGELOG, T.MODEL, T.VALIDATION):
    text = path.read_text(encoding="utf-8")
    puts = []

    def put(match, group, number):
        old = match.group(group)
        if T.as_number(old) != number:
            puts.append((match.start(group), match.end(group), like(old, number)))

    if path in (T.MODEL, T.VALIDATION):
        for pattern, file, count in ((T.COUNT_AFTER_A_FILE, 1, 2), (T.COUNT_IN_A_ROW, 1, 2), (T.COUNT_BEFORE_A_FILE, 2, 1)):
            for match in loose(pattern).finditer(text):
                put(match, count, by_file[match.group(file)])
        for match in loose(T.FILES_THAT_GO_ON).finditer(text):
            for one in loose(T.ONE_THAT_GOES_ON).finditer(text, match.start(2), match.end(2)):
                put(one, 2, by_file[f"{match.group(1)}{one.group(1)}.py"])
        for match in T.SECTION_OF_A_MODULE.finditer(text):
            for one in loose(T.COUNT_OF_THE_MODULE).finditer(text, match.start(2), match.end(2)):
                put(one, 1, by_file[f"tests/test_retina_{match.group(1)}.py"])
    N = r"(\d[\d,]*)"
    of = {
        T.NOTES: [(rf"# all tests \({N}\)", (total,)), (rf"instrument and its measures \({N}\)", (instrument,))],
        T.README: [(rf"of the {N} tests are skipped", (total,))],
        CHANGELOG: [(rf"{N} tests, {N} of them of the instrument and its measures", (total, instrument))],
        T.MODEL: [(rf"The test suite \({N} tests\)", (total,)), (rf"the {N} tests of the OCTA instrument and its measures", (instrument,))],
        T.VALIDATION: [
            (rf"The \d+ tests \(of {N}\) that need the data", (total,)),
            (rf"Of the {N} tests of the package {N} are of the instrument", (total, instrument)),
            (rf"# {N} tests, about", (instrument,)),
            (rf"Without them \d+ of the {N} tests", (instrument,)),
        ],
    }[path]
    for pattern, numbers in of:
        found = list(loose(pattern).finditer(text))
        if len(found) < 1:
            print(f"!! {path.name}: nothing for {pattern}")
        for match in found[:1]:
            for group, number in enumerate(numbers, start=1):
                put(match, group, number)
    if path == T.NOTES:
        for match, number in zip(loose(T.ANOTHER_PROCESS).finditer(text), (other_vnv, rest)):
            put(match, 2, number)
    for start, end, new in sorted(set(puts), reverse=True):
        line = text.count("\n", 0, start) + 1
        print(f"{path.name}:{line}: {text[start:end]} -> {new}")
        text = text[:start] + new + text[end:]
    changes[path] = text
if "--write" in sys.argv:
    for path, text in changes.items():
        path.write_text(text, encoding="utf-8")
    print("written")
