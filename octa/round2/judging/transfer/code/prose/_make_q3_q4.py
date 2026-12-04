"""Writes the repetitive sentences of q3.md and q4.md (one block per test with the same placeholders).

    python -I _make_q3_q4.py

The placeholders [[expression|format]] are filled by ../report.py from results.json; this script types no number.
The answers (q3_answer.md, q4_answer.md) are written by hand and are not touched here.
"""
from pathlib import Path

P = Path(__file__).resolve().parent
D = '"'


def block(test: str, words: str) -> str:
    s = f"Q['Q3_form']['summary']['{test}']"
    u = f"Q['Q3_form']['pairs']['units__{test}']"
    sp = f"Q['Q3_form']['pairs']['sprouts__{test}']"
    return (f"- **{words}** At the graders' fraction [[pts({s}['graders']['mean'])]] points (units [[pts({u}['graders']['mean'])]], "
            f"sprouts [[pts({sp}['graders']['mean'])]]; every pairing between [[pts({s}['graders']['min'])]] and [[pts({s}['graders']['max'])]]); "
            f"at their own thresholds [[pts({s}['row']['mean'])]] (units [[pts({u}['row']['mean'])]], sprouts [[pts({sp}['row']['mean'])]]; "
            f"[[pts({s}['row']['min'])]] to [[pts({s}['row']['max'])]]); at equal marked fractions [[pts({s}['equal']['mean'])]]; each at its best "
            f"single threshold [[pts({s}['best']['mean'])]]. The {D}all{D} networks mark [[f3({s}['marks_real_a']['mean'])]] of a real image, the {D}loss{D} "
            f"networks [[f3({s}['marks_real_b']['mean'])]]. Two trainings of one of these sets: up to [[apart({s}['row']['largest_spread'])]] points "
            f"apart at their own thresholds, [[apart({s}['graders']['largest_spread'])]] at the graders' fraction.\n")


head = f'''{D}All{D} minus {D}loss{D}: every capillary drawn against the renderer's stand-in loss (each capillary strand keeps a
share of its signal that a hash of its place gives; arteries and veins keep theirs), the same eyes, units and
sprouts, two trainings each (four pairings per design and test).

'''
text = head
text += block("octa500_3m", "OCTA-500 (the inner sets; label `large`, the same vessels in both forms).")
text += block("rose1_svc", f"ROSE-1 superficial (the superficial sets; by the sets' own measurements {D}loss{D} is the nearer picture here).")
text += block("giarratano", f"Giarratano (the superficial sets; by the sets' own measurements {D}all{D} is the nearer picture here).")
(P / "q3.md").write_text(text)

head = f'''The second rule (`_large2`: arteries and veins from a lumen of 18.2 um, each stroke as wide as the pictures show
the vessel less 0.51 px; it marks 0.082 to 0.084 of a picture) minus the pilot's (`large`: from 19.8 um, every
stroke 2.3 px; 0.061), on the SAME pictures (the inner set, form {D}loss{D}), units and sprouts, two trainings
each.

'''
s = "Q['Q4_label']['summary']"
u = "Q['Q4_label']['pairs']['units']"
sp = "Q['Q4_label']['pairs']['sprouts']"
text = head + (
    f"- **At the graders' fraction** [[pts({s}['graders']['mean'])]] points (units [[pts({u}['graders']['mean'])]], sprouts [[pts({sp}['graders']['mean'])]]; "
    f"every pairing between [[pts({s}['graders']['min'])]] and [[pts({s}['graders']['max'])]]).\n"
    f"- **At their own thresholds** [[pts({s}['row']['mean'])]] points (units [[pts({u}['row']['mean'])]], sprouts [[pts({sp}['row']['mean'])]]; "
    f"[[pts({s}['row']['min'])]] to [[pts({s}['row']['max'])]]): the networks of the second rule mark [[f3({s}['marks_real_a']['mean'])]] of a real image "
    f"([[f3({s}['marks_real_a']['min'])]] to [[f3({s}['marks_real_a']['max'])]]), those of the pilot's rule [[f3({s}['marks_real_b']['mean'])]]; the graders mark "
    f"[[f3(T('octa500_3m', 'r2_units_loss_inner')['graders_mark'])]]. On their own pictures: [[f3({s}['marks_own_pictures_a'])]] against a label of "
    f"[[f3({s}['label_own_pictures_a'])]], and [[f3({s}['marks_own_pictures_b'])]] against [[f3({s}['label_own_pictures_b'])]].\n"
    f"- **At equal marked fractions** [[pts({s}['equal']['mean'])]] ([[pts({s}['equal']['min'])]] to [[pts({s}['equal']['max'])]]); each at its best single "
    f"threshold [[pts({s}['best']['mean'])]] ([[pts({s}['best']['min'])]] to [[pts({s}['best']['max'])]]).\n"
    f"- **Yardstick.** Two trainings of one of these four sets: up to [[apart({s}['row']['largest_spread'])]] points apart at their own thresholds, "
    f"[[apart({s}['graders']['largest_spread'])]] at the graders' fraction.\n")
(P / "q4.md").write_text(text)
print("q3.md and q4.md written")
