"""Bring point 24 of A26 into ``reading/a/SILENCES.md``.

    silences_by_point_24.py IN OUT

Every change is one text of the file as it stood, which must stand in it exactly once,
and the text that takes its place. Nothing else of the file changes.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

CHANGES: list[tuple[str, str]] = [
    # ---- the head ----------------------------------------------------------------------
    (
        '15:39, 15:49, 16:38, 17:08 and 17:40 UTC on 5 December 2026; "A26 (n)" below is its'
        " point n,\nof twenty-three) decided",
        '15:39, 15:49, 16:38, 17:08, 17:40 and 19:09 UTC on 5 December 2026; "A26 (n)" is its'
        " point n,\nof twenty-four) decided",
    ),
    (
        "changed by the third comparison and by points 21 to 23, and part 7 what changed by"
        " the\nfourth comparison, which found one place that A26 does not decide.",
        "changed by the third comparison and by points 21 to 23, part 7 what changed by the"
        " fourth\ncomparison, which found one place that A26 did not decide then, and part 8"
        " what changed by\npoint 24, which decided that place and the three others that the"
        " fourth comparison listed.",
    ),
    # ---- part 1 ------------------------------------------------------------------------
    (
        "No place is known where a rule of `FORMAT.md` as it stands and A26 differ. Its part"
        " 1.6 has",
        "Three sentences of `FORMAT.md` as it stands differ from point 24 of A26, which was"
        " written\nafter that file (19:09 UTC). A26 holds, and this making follows A26; the"
        " end of this part\nnames the three. No other place is known where a rule of"
        " `FORMAT.md` and A26 differ.\n\nIts part 1.6 has",
    ),
    (
        "Two sentences of `FORMAT.md` as it stands are not A26's: in 1.3 \"without a zero"
        ' before it:\n`rule07` names no rule", and in 2.1 "A name that can be called and is'
        ' no function ... is no\nfunction of that name". The fourth comparison took both by'
        " the tie rule (places 44 and 46\nof the records), and the coordinator confirms or"
        " turns them. This making follows both.\n",
        "Two sentences of `FORMAT.md` as it stands were not A26's when the fourth comparison"
        ' wrote\nthem: in 1.3 "without a zero before it: `rule07` names no rule", and in'
        ' 2.1 "A name that can\nbe called and is no function ... is no function of that'
        ' name" (places 44 and 46 of the\nrecords). Point 24 of A26 has since decided both'
        " places, and more narrowly than the file\nhas them. Where `FORMAT.md` as it stands"
        " and point 24 differ, this making follows point 24:\n\n"
        '- 1.3, "its word is `rule` and the digits of the rule\'s number" and "any other'
        ' word than\n  `rule` and digits names no best rule". A26 (24 (a)): the name of a'
        " best rule is one of the\n  seven words `rule1` to `rule7`; `rule0`, `rule8` and"
        " `rule10` name none.\n"
        '- 2.1, "A name that can be called and is no function (an object with a call, a'
        ' class, a\n  built-in) is no function of that name". A26 (24 (b)): the helper is'
        " taken only if it is a\n  function that a `def` of its file made; a function of one"
        " line (`lambda`) and a function\n  that another file defines are none either.\n"
        '- 2.1, "A making that cannot load the helper ends with an error (an exit code that'
        " is not\n  0)\". A26 (24 (c)): not where the file in the helper's place ends the"
        " process itself; the\n  making then ends with the exit code that the file gave, 0"
        " among them.\n\n"
        "On the 110 made-up cases of the records the reading is the same, byte for byte,"
        " by\n`FORMAT.md` as it stands and by point 24 (part 8).\n",
    ),
    # ---- part 2, its head --------------------------------------------------------------
    (
        "places 44 to 47 were listed by the fourth comparison and are NOT DECIDED BY A26:"
        " each says\nwhat is taken until the coordinator confirms or turns it. This making"
        " takes each as that\nfile has it; the numbers are its numbers.",
        "places 44 to 47 were listed by the fourth comparison and are decided by point 24."
        " That\nfile does not hold point 24 yet: it calls the four not decided, takes the"
        " easier reading\nin place 45 and a wider one in place 46. This making takes each"
        " place as that file has it,\nbut for the places 42 and 44 to 47, which it takes as"
        " point 24 has them; the numbers are\nthat file's numbers.",
    ),
    # ---- part 2, place 43 --------------------------------------------------------------
    (
        "    ends in an error or ends the process while it is loaded (with whatever exit"
        " code), or\n    gives no function `caught_nine_in_ten`: no such name, or a name"
        " that is no function. In\n",
        "    ends in an error or asks for the end of the process while it is loaded"
        " (`sys.exit`, with\n    whatever exit code; an end past Python is place 47, and"
        " B13 tells the two apart), or\n    gives no function `caught_nine_in_ten`: no such"
        " name, or a name under which no function\n    of the file stands (place 46). In\n",
    ),
    # ---- B3 ----------------------------------------------------------------------------
    (
        '    "cannot be loaded" covers is place 43 of the records, decided by A26 (22 (c));'
        " part 6\n    says what changed here by it.\n",
        '    "cannot be loaded" covers is place 43 of the records, decided by A26 (22 (c));'
        " part 6\n    says what changed here by it. What a function of the file is, is place"
        " 46, decided by\n    A26 (24 (b)); part 8 says what changed by that.\n",
    ),
    # ---- B7 ----------------------------------------------------------------------------
    (
        "The word of a rule\n    is `rule` and the digits of its number, as `rules.py`"
        " writes it (`rule7`, and `rule10`\n    as well: which rules the search holds is the"
        " harness's). The queue cannot write this",
        "The word of a rule\n    was taken to be `rule` and the digits of its number, as"
        " `rules.py` writes it (`rule7`,\n    and `rule10` as well); A26 (24 (a)) names"
        " seven words now. The queue cannot write this",
    ),
    # ---- B8 ----------------------------------------------------------------------------
    (
        "    It is place 46 of the records, which take this reading, and `FORMAT.md` has it"
        " in 2.1.\n    NOT DECIDED BY A26; the coordinator confirms or turns it.\n",
        "    It is place 46 of the records, which took this reading, and `FORMAT.md` has it"
        ' in 2.1.\n    A26 (24 (b)): decided, and more narrowly than (b): "taken only if it'
        ' is a function of\n    Python defined in that file (a def)". A function of one'
        " line (`lambda`) is none now, and\n    neither is a function that another file"
        " defines. Part 8 says what changed; B12 has what\n    point 24 (b) leaves open.\n",
    ),
    # ---- B9 ----------------------------------------------------------------------------
    (
        "    the fourth. NOT DECIDED BY A26. It is place 47 (b) of the records.\n",
        "    the fourth. It is place 47 (b) of the records. A26 (24 (c)): (b) is decided,"
        ' with the\n    exit code as it stood: the making ends "with the exit code that the'
        ' helper gave, 0 among\n    them, and without a reading". A test holds the exit'
        " code now.\n",
    ),
    # ---- B10 ---------------------------------------------------------------------------
    (
        "    NOT DECIDED BY A26. It is place 47 (a) of the records.\n",
        '    It is place 47 (a) of the records. A26 (24 (c)): so decided ("No making can'
        ' do\n    otherwise"); "an exit code that is not 0" of point 19 (d) does not hold'
        " in that state,\n    and the report says so.\n",
    ),
    # ---- part 7 ------------------------------------------------------------------------
    (
        "`reading/records/CHANGED_BY_A26.md`, part 8. A26 has no point\nafter the"
        " twenty-third. One line each.",
        "`reading/records/CHANGED_BY_A26.md`, part 8. A26 had no point\nafter the"
        " twenty-third when this part was written; part 8 has what its point 24"
        " changed\nafterwards. One line each.",
    ),
    (
        "- Point 1 (a silence; place 44 of the records; NOT DECIDED BY A26): a rule's word"
        " with a\n",
        "- Point 1 (a silence; place 44 of the records; not decided by A26 then, and decided"
        " the same\n  way by its point 24 (a) since): a rule's word with a\n",
    ),
    (
        "Not changed, because the list asks for no change and the records take the same"
        " reading:\n`rule10`, `rule8` and `rule0` name a best rule (place 45; B7 says which"
        " reading is the\nharder one); only a function that `def` or `lambda` makes is the"
        " helper (place 46; B8); a\nhelper that ends the process ends the making (place 47;"
        " B9 and B10).\n",
        "Not changed by that list, because it asks for no change and the records take the"
        " same\nreading: `rule10`, `rule8` and `rule0` name a best rule (place 45; B7 says"
        " which reading is\nthe harder one); only a function that `def` or `lambda` makes is"
        " the helper (place 46; B8);\na helper that ends the process ends the making (place"
        " 47; B9 and B10). Point 24 of A26 has\nsince turned the first, narrowed the second"
        " and confirmed the third (part 8).\n",
    ),
    # ---- B11 ---------------------------------------------------------------------------
    (
        "    names a best rule. The queue cannot write this state: the harness has no rule"
        " 0.\n",
        "    names a best rule. The queue cannot write this state: the harness has no rule"
        " 0. A26\n    (24 (a)): (b) is decided: `rule0` is none of the seven words and names"
        " no best rule.\n",
    ),
]

# Whole paragraphs of part 2 and of B7, from their first words to the words that follow.
PARAGRAPHS: list[tuple[str, str, str]] = [
    (
        "42. What names a best rule: the word `rule` and digits.",
        '43. What "a helper that cannot be loaded" covers:',
        """42. What names a best rule: one of the seven words `rule1` to `rule7`, spelled exactly so.
    Anything else under `best_rule` names none: `prior`, an empty text, a rule's word with
    anything before or after it, what is no text, also where the scores hold an entry under
    the key that the word makes: the rows that read that number cannot be read. By A26
    (21 (b)), (22 (a)), (23) and (24 (a)), whose seven words take the place of "the word
    'rule' and digits" of point 22 (a); it is B7 below, and the cases
    `best_rule_is_the_prior` and `best_rule_with_a_line_end` show it.
""",
    ),
    (
        "44. The digits of a rule's word: those of the rule's number as the harness writes it",
        "\n## Part 3. Places found while this making was written",
        """44. The digits of a rule's word: `rule07`, `rule00` and `rule007` name no best rule, also
    where the scores hold an entry under the key that the word makes: the rows that read
    that number cannot be read. By A26 (24 (a)): they are none of the seven words, and the
    choice of the fourth comparison on a zero before the number is a part of that point.
    Changed by the fourth comparison (part 7): before, this making took any digits for a
    name. The case `best_rule_with_a_leading_zero` shows it.
45. Which numbers a rule's word may hold: 1 to 7 and no other. `rule0`, `rule8` and `rule10`
    name no best rule, also with an entry of their own under `rules` -> `main`. By A26
    (24 (a)), which turned what the records have here: they took the form of point 22 (a),
    and so did this making until point 24 (part 8). It is B7 and B11 below; no case shows
    it.
46. What a function of the helper's file is: a function of Python that a `def` of that file
    made. A class, an object that can be called, a built-in, a function of one line
    (`lambda`) and a function that another file defines are none: under the name
    `caught_nine_in_ten` each is a helper that cannot be loaded. By A26 (24 (b)), which is
    narrower than what the records have here ("one that `def` or `lambda` makes"); changed
    in part 8. It is B8 and B12 below.
47. A helper that ends the process and cannot be stopped from it: where the file ends the
    process past Python while it is loaded, or the function ends the process in a call,
    the making ends with the exit code that the helper gave, 0 among them, and writes no
    reading. By A26 (24 (c)); "an exit code that is not 0" of point 19 (d) does not hold in
    that state. It is B9, B10 and B13 below.
""",
    ),
    (
        "    Two places of the records hang on that sentence, and A26 decides neither.",
        "\n## Part 6. What the third comparison of the two makings",
        """    Two places of the records hang on that sentence. Place 44: `rules.py` writes a rule as
    `f"rule{rule}"`, the number as a number is written. A zero before the number is not how
    `rules.py` writes it: `rule07` is no word of a rule and names no best rule. Until the
    fourth comparison this making held the word against "`rule` and digits" alone and took
    `rule07` for a name, against its own sentence above; part 7 says what changed. Place
    45: `rule10`, `rule8` and `rule0`. (a) The form decides, and which rules there are is
    the harness's. (b) The rules are seven (protocol, 4.4; `rules.py`: `RULES` is 1 to 7):
    only `rule1` to `rule7` name a best rule. (b) is the harder one: by (a) a pass of S1
    and of S2 can be read against an entry that is none of the seven rules'. Until point 24
    this making took (a), as the records and the list of the fourth comparison had it. A26
    (24 (a)): (b) is decided, and place 44 with it: "THE NAME OF A BEST RULE IS ONE OF SEVEN
    WORDS: rule1, rule2, rule3, rule4, rule5, rule6, rule7 ..., spelled exactly so. Nothing
    else under best_rule names a best rule". Part 8 says what changed.
""",
    ),
]

PART_8 = """
## Part 8. What point 24 of A26 changed here

Point 24 of A26 (19:09 UTC) was written after the list of the fourth comparison and asks
more than that list: it decides the places 44 to 47 of the records. Point 1 of the list (a
zero before the number of a rule) stands as part 7 has it and is a part of point 24 (a).
One line each.

- Point 24 (a) (a silence; places 44 and 45 of the records): the name of a best rule is one
  of the seven words `rule1` to `rule7`, spelled exactly so. Before: the word `rule` and a
  number without a zero before it, so that `rule0`, `rule8` and `rule10` with an entry of
  their own under `rules` -> `main` were read, and S1 and S2 could pass against an entry
  that is none of the seven rules'. Now the rows that read that number cannot be read, with
  "a record has a form that the harness does not write". The change is one line of
  `read.py`, the seven words (`THE_WORDS_OF_THE_RULES`).
- Point 24 (b) (a silence; place 46): the helper is taken only if what stands under the name
  `caught_nine_in_ten` of its file is a function of Python that a `def` of that file made.
  Before: every function of Python was taken, so also a function of one line (`lambda`)
  and a function that another file defines and the helper's file only names. Now each is a
  helper that cannot be loaded: the making ends with an error and writes no reading
  (`a_def_of_the_file` of `read.py`).
- Point 24 (c) (a silence; place 47) changed no line: a helper that ends the process, past
  Python while it is loaded or in a call, ended the making with the exit code that it gave
  and without a reading, and it does. Tests of its own hold that now with the exit code, 0
  among them.
- Point 24 (d) says when the two makings are done and asks nothing of this file.
- This file follows: its head has the twenty-four points of A26; part 1 names the three
  sentences of `FORMAT.md` that point 24 overtook; part 2 has the places 42 and 44 to 47
  as point 24 decided them; B3 and B7 to B11 say what was decided.

On the 110 made-up cases of the records the reading has the bytes that it had before point
24: the cases name `rule3`, `rule6` and `rule7` as best rules and, as words that are none,
`prior`, an empty text, `rule07` and `rule6` with a line end; no made-up record shows a
state of the helper.

Places found on the way. None can arise under the harness, which holds the helper by its
digest before it runs a making (A26 (15)); no record of the queue can reach them, and no
made-up record shows one.

B12. **Which `def` of the file is the helper.** A26 (24 (b)): "taken only if it is a
    function of Python defined in that file (a def)". The state: the file defines a
    function under another name and gives it the name of the helper
    (`caught_nine_in_ten = number`). (a) It is a function that a `def` of the file made, and
    it stands under the name: it is taken. (b) The helper is the `def` that has the name
    itself, as the frozen file has it and as the protocol names it (section 5: "function
    `caught_nine_in_ten(spread, margin, n)`"): a `def` of another name is none. Taken: (b),
    the harder one: by (a) a reading is made, and rows are given their words, with a
    function that the file does not define as its helper. "Only if" of point 24 (b) says
    what is not taken and leaves open whether every `def` is. What is held when the file
    was loaded: the kind (a function of Python), the name that its `def` gave it (the name
    of its code; a `lambda` has none) and the file that its code was made from (the
    helper's file, as it was loaded). So a `def` of that name which the file makes from a
    text under another file's name is none either. Where in the file the `def` stands is
    not asked: a `def` of that name within a `def` is a `def` of the file and is taken
    (point 24 (b) says "a def" and not where it stands). Nor is it asked how the function
    takes its numbers (B4). NOT DECIDED BY A26.
B13. **A file in the helper's place that asks Python for the end of the process while it
    is loaded** (`sys.exit`, `raise SystemExit`). A26 (22 (c)) and (23): a helper that "ends
    the process while it is loaded" is a helper that cannot be loaded, "an error and no
    reading". A26 (24 (c)): a helper that ends the process "while it is loaded or in a
    call" ends the making "with the exit code that the helper gave, 0 among them ... No
    making can do otherwise". (a) Point 24 (c) holds for every end while the file is
    loaded: the making ends with the code that the file named, with 0 where it named 0.
    (b) Point 24 (c) speaks of what no making can do otherwise, the end past Python
    (`os._exit`; B10). Where Python hands the end to the making, points 22 (c) and 23 hold
    as before: an error, and an exit code that is not 0. Taken: (b): it is what the third
    comparison asked of this making and what the fourth found done, and "an exit code that
    is not 0" (A26 (19 (d))) is given wherever the making can give it. In a call the end
    is not held back (B9; A26 (24 (c)); place 47 (b) of the records): there the making
    ends as the function ends it. The tie rule does not choose: no reading is written by
    either. NOT DECIDED BY A26 in words that tell the two ends apart.
"""


def main() -> int:
    text = Path(sys.argv[1]).read_text()
    for old, new in CHANGES:
        if text.count(old) != 1:
            raise SystemExit(f"stands {text.count(old)} times, not once: {old[:70]!r}")
        text = text.replace(old, new)
    for first, following, new in PARAGRAPHS:
        if text.count(first) != 1 or text.count(following) != 1:
            raise SystemExit(f"does not stand once: {first[:60]!r} or {following[:60]!r}")
        text = re.sub(
            re.escape(first) + ".*?(?=" + re.escape(following) + ")",
            lambda found: new,
            text,
            count=1,
            flags=re.DOTALL,
        )
    if not text.endswith("\n") or "## Part 8." in text:
        raise SystemExit("the end of the file is not as it was expected")
    Path(sys.argv[2]).write_text(text + PART_8)
    return 0


if __name__ == "__main__":
    sys.exit(main())
