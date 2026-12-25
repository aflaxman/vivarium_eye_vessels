import sys; sys.path.insert(0,"/dev/shm/look2")
from docedit import edit, wrap
M="docs/model.md"
edit(M,[
("**Six more forms are off unless a preset has them.** Each is a field with a default at which its rule is off, and only `plex_3mm_matched` has them on, all six:",
 "**Eight more forms are off unless a preset has them.** Each is a field with a default at which its rule is off, and only `plex_3mm_matched` has them on, all eight:"),
("`presets.FORMS` is the one list of the forms, these six and those above:","`presets.FORMS` is the one list of the forms, these eight and those above:"),
("that its two single slabs together show every vessel (13.10),","that its two single slabs show different vessels, or together every vessel (13.10),"),
("and that what is said of every form of the chain was found with its six forms.","and that what is said of every form of the chain was found with its eight forms."),
("Of the other forms it refuses a `removal_loss`, a `removal_grey`, a `left` and a `drift_back` outside 0 to 1, a `width_px` of more than 256 pixels and a `drift_even` of more than 256 B-scans, either of them below 0, and `looks`, `power`, `soft`, `removal_loss_power` and `removal_grey_power` that are not above 0.",
 "Of the other forms it refuses a `removal_loss`, a `removal_grey`, a `removal_veil`, a `left` and a `drift_back` outside 0 to 1, a number below 0 in `removal_background` and for `removal_veil_um`, a `width_px` of more than 256 pixels and a `drift_even` of more than 256 B-scans, either of them below 0, and `looks`, `power`, `soft`, `removal_loss_power`, `removal_grey_power` and `removal_veil_power` that are not above 0."),
("without the six forms with a default where they are off:","without the eight forms with a default where they are off:"),
("The bright lines below act on the sum. The picture before the removal and the noise-free signal have no grey, nor has a slab from the inner surface or any slab of a scan whose tails are off. The record of a shot has it at every A-scan, in V and before the display gain of the scan (`grey_of_removal`).",
 "The bright lines below act on the sum. The picture before the removal and the noise-free signal have no grey, nor has a slab from the inner surface or any slab of a scan whose tails are off. The record of a shot has it at every A-scan, in V and before the display gain of the scan (`grey_of_removal`).\n\nVEIL"),
("*Both were looked for on four published pairs of pictures of one device* (13.3), and the two rules say no more than what those pictures show.",
 "*The loss and the grey were looked for on four published pairs of pictures of one device* (13.3), and the two rules say no more than what those pictures show."),
("With `removal_grey` such a slab stands on a grey, V x `removal_grey` x min(a, 1)^`removal_grey_power`, which is not in e (below).",
 "With `removal_grey` such a slab stands on a grey, V x `removal_grey` x min(a, 1)^`removal_grey_power`, and with `removal_veil` on a second one by its own numbers, spread as the veil is; neither is in e (below)."),
("Of the six forms that are off unless a preset has them (13.3) it says","Of the eight forms that are off unless a preset has them (13.3) it says"),
("and of one with `removal_grey` that the grey lies under the vessels of a slab and between them alike, that no label marks it, and that no file has where it lies in one scan.",
 "and of one with `removal_grey` or `removal_veil` that the greys lie under the vessels of a slab and between them alike, that no label marks them, and that no file has where they lie in one scan."),
("all of its forms but `removal_loss` and `removal_grey`, tissue between the two single slabs","all of its forms but those of the removal of projections, tissue between the two single slabs"),
])
t=open(M,encoding="utf-8").read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:120]); t=t.replace(a,b)
i=t.index("| the grey that the removal of projections leaves | `removal_grey`"); j=t.index("\n",i)+1
t=t[:j]+"""| a veil along the widest vessels | `removal_veil`, a level in V, 0 to 1, `removal_veil_power` and `removal_veil_um`, a length in um | 0, 1 and 0 | such a slab has a second grey by the same rule, spread by a Gaussian of that sigma and laid on once the slab has lost its background |
| the background of such a slab | `removal_background`, a share and a length in um | 0 and 0 | a slab from which the device removes projections loses that share of its mean over that reach once they are removed, in the place of the backgrounds that the display takes from every slab |
"""+t[j:]
ch("VEIL",wrap("""**A veil along the widest vessels** (`acquire.veils`, `compose.grey_of_removal`). With the form `removal_veil` above 0 (`plex_3mm_matched` alone has it, by its numbers in 13.3) the same slab gets a second grey, by the same rule with a level and a power of its own, spread by a Gaussian of the sigma `removal_veil_um`:

XXFORMULA

YYREST""".split("\n\n")[0])+"\n\n    V x (removal_veil x a^removal_veil_power) under a Gaussian of removal_veil_um\n\n"+wrap("""The spread runs over the A-scans of the picture, and beyond its border goes the value at the border. The veil is laid on when the slab has lost its background (below), under the display gain of the scan and before its white, because a background would take most of so soft a thing away again. With a great power it stands along the widest vessels alone, and it is no wider than they are by more than the Gaussian. No picture but that of the slab after the removal has it, and the record of a shot does not hold it: it follows from `grey_of_removal` and the numbers of the preset only where the two powers are one.""")+"\n\n"+wrap("""**The background of a slab without its projections** (`acquire._display_of_slab`). The display takes a share of a local mean from every slab (below). With a `removal_background` a slab from which the device removes projections loses that share of its mean under a Gaussian of that sigma once they are removed, and neither the `local_background` nor the `background_wide` of the display. The level at which the backgrounds hold the picture, `background_most`, is that of the display. The picture before the removal is shown as every other slab is."""))
i=t.index("**With a loss to the removal of projections and a grey that it leaves** (`removal_loss`,"); j=t.index("\n\n",i)
p=t[i:j]; p=p.rstrip()+" Neither the veil nor a background of its own was on in that run: each costs a Gaussian over the picture."
t=t[:i]+wrap(p)+t[j:]
open(M,"w",encoding="utf-8").write(t)
