"""The passages of docs/model.md on what the removal of projections does to a slab, as the code now has them"""
from pathlib import Path
import textwrap
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
p = WT / "docs/model.md"; t = p.read_text()
fill = lambda s: "\n\n".join(q if q.startswith("    ") or q.startswith("|") else textwrap.fill(" ".join(q.split()), 98, break_long_words=False, break_on_hyphens=False) for q in s.strip("\n").split("\n\n"))
def between(a, b, new, last=False):
    """what stands from a up to b, anew"""
    global t
    assert t.count(a) == 1, (t.count(a), a[:80]); i = t.index(a); j = t.index(b, i); t = t[:i] + new + t[j:]
def one(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
between("**What a slab loses to the removal** (`compose.lost_to_removal`).", "**The background of a slab without its projections** (`acquire._display_of_slab`).", fill("""
**What a slab loses to the removal** (`compose.lost_to_removal`). With the form `removal_loss` above 0 (`plex_3mm_matched` alone has it, by its numbers in 13.3) a slab from which the device removes projections, and which has a tail in the scan, loses a share of its own flow before it is composed. At every A-scan the flow is multiplied by

    1 - removal_loss x min(a, 1)        with a = A / V

and the composition goes on as it stands above: what is left of the flow is kept where it stands out from what is left of the tail, and the slab shows the largest of the three. A is what the scan shows of the vessels above the slab, the largest S xi over the seen cells above its top. It is a projection of its own and has the speckle that these cells have in their own picture (the stream `speckle`), not that of the tail. Where the deep slab begins at the place at which the superficial one ends, A is the flow of the superficial picture, A-scan by A-scan; where tissue lies between the two, as under `plex_3mm_matched` near the fovea, the vessels of that tissue are in A as well, and dim the deep slab though neither picture shows them. A is under the reflectance and the dark lines of its volume, and merged and smoothed as a flow is. So the vessels of a deep picture are dimmer where the picture above it is bright, by the whole share where that shows one V or more, and in proportion under a dimmer vessel; and a vessel whose lumen begins above the top of the slab dims the part of itself that lies below. Nothing else loses: not the static noise, so that the ground under a wide vessel has the grain that it has elsewhere, not the tail, not a slab from the inner surface, not the picture before the removal (`raw`), and not the noise-free signal (`clean`). The `tails` of a scan weaken its copies and not the loss, but in a scan whose tails are off there is nothing to remove, and no slab loses anything. A loss in part is in none of the three masks. `replica` is of the slab before the removal, which has lost nothing; `replica_left` is where what is left of a tail stands above what is left of the flow and above the noise; and `removed_flow` is where nothing of the flow was kept, by what the flow was before the removal. The record of a shot has the share that was lost at every A-scan (`lost_to_removal`).

**What the removal leaves grey** (`compose.grey_of_removal`). With the form `removal_grey` above 0 (`plex_3mm_matched` alone has it, by its numbers in 13.3) such a slab has a faint copy of the vessels above it. Once the slab is composed,

    V x removal_grey x a

is added to it at every A-scan. Where the weight of a tail goes by the calibre of the vessel above (`tail_by_calibre_um` above 0), a is first multiplied by that weight over `tail_weight`, volume by volume: the copy of a capillary is then fainter than that of a wide vessel by more than the capillary is dimmer, and next to nothing of the superficial capillaries stands in the dark middle of the deep picture. The copy is not held where a is above 1, so that it has the grain with which the scan shows the vessel above, and is no flat band. It lies under the vessels of the slab and between them alike, so that the gaps between them are no longer dark there. It is no flow and no noise: it loses nothing, has no gain and is in none of the three masks. The bright lines below act on the sum. The picture before the removal and the noise-free signal have none, nor has a slab from the inner surface or any slab of a scan whose tails are off. The record of a shot has it at every A-scan, in V and before the display gain of the scan (`grey_of_removal`).

**The grey about the feet of rising venules** (`compose.grey_at_feet`). With the form `foot_grey`, a level g and a reach s (`plex_3mm_matched` alone has it, 13.3), a slab from which the device removes projections has a soft grey where the venules that drain a bed rise from it:

    V x g x sum over the feet of exp(-d^2 / (2 s^2))

with d the distance in the plane from a foot to the place that the A-scan reads. The feet of a slab are the lower ends of the venules between the beds that lie within its bounds (`Slab.feet` of the scene), those beside the field among them. The grey is under the reflectance and the dark lines as a flow is, and is merged and smoothed as one, but it is laid on when the display has taken its backgrounds (below), which would take most of it away again. So the gaps between the capillaries are brighter about such a place and as rough as the noise is. It stands for the haze that published pictures show where their deep capillaries gather, and says nothing of its cause. It is in the picture alone, and in no map of a shot.
""") + "\n\n")
between("*The loss and the grey were looked for on four published pairs of pictures of one device*", "**Bright lines** (`motion.texture`, `motion.rise`).", fill("""
*The loss, the copy and the grey at the feet were looked for on four published pairs of pictures of one device* (13.3), and the three rules say no more than what those pictures show. That a device subtracts a share of the slab above, that a vessel shades what lies under it, or that its removal rejects what it cannot tell from a tail, would each look like the loss; which of them it is nobody here has measured. How the loss and the copy could come about together is a thought and no finding: what a scan measures at a cell does not go above its most, so what a vessel above adds to the light from below leaves the less room for the flow there the brighter that vessel is; and a device takes from the deep slab what it expects a vessel above to add, which need not be what it adds.
""") + "\n\n")
one("**Seven more forms are off unless a preset has them.** Each is a field with a default at which its\nrule is off, and only `plex_3mm_matched` has them on, all seven:", "**Eight more forms are off unless a preset has them.** Each is a field with a default at which its\nrule is off, and only `plex_3mm_matched` has them on, all eight:")
between("| what a slab loses to the removal of projections | `removal_loss`", "| the background of such a slab |", """| what a slab loses to the removal of projections | `removal_loss`, a share, 0 to 1 | 0 | a slab from which the device removes projections loses that share of its own flow where the scan shows the plateau of a wide vessel above it, and in proportion where it shows less |
| the copy that the removal of projections leaves | `removal_grey`, a level in V, 0 to 1 | 0 | such a slab has a faint copy of the vessels above it, under its own vessels and between them alike: that grey where the scan shows the plateau of a wide vessel above it, in proportion where it shows more or less, and by the calibre of the vessel above where the weight of a tail goes by it |
""")
i = t.index("| the background of such a slab |"); j = t.index("\n", i) + 1
t = t[:j] + "| the grey at the feet of rising venules | `foot_grey`, a level in V and a length in um | 0 and 0 | such a slab has a soft grey about the place of every venule that rises from it, under a bell of that length |\n" + t[j:]
one("chain was found with its seven forms.", "chain was found with its eight forms.")
i = t.index("outside 1 to 3 and a number below 0 for `scatter_inset_um`"); i = t.rfind("\n\n", 0, i) + 2; j = t.index("\n\n", i); para = " ".join(t[i:j].split())
a = "Of the other forms it refuses a `removal_loss`, a `removal_grey`, a `left` and a `drift_back` outside 0 to 1, a number below 0 in `removal_background`, a `width_px` of more than 256 pixels and a `drift_even` of more than 256 B-scans, either of them below 0, and `looks`, `power`, `soft`, `removal_loss_power` and `removal_grey_power` that are not above 0."
assert para.count(a) == 1; para = para.replace(a, "Of the other forms it refuses a `removal_loss`, a `removal_grey`, a `left` and a `drift_back` outside 0 to 1, a number below 0 in `removal_background` and in `foot_grey`, a `foot_grey` with a level and no reach, a `width_px` of more than 256 pixels and a `drift_even` of more than 256 B-scans, either of them below 0, and `looks`, `power` and `soft` that are not above 0.")
t = t[:i] + textwrap.fill(para, 98, break_long_words=False, break_on_hyphens=False) + t[j:]
one("With the form `tail_by_calibre_um` above 0 (no preset has it) the weight rises", "With the form `tail_by_calibre_um` above 0 (`plex_3mm_matched` has it) the weight rises")
# the labels
i = t.index("**What a scan can show** (`visible_<slab>`)."); j = t.index("\n\n", i); para = " ".join(t[i:j].split())
def swap(a, b):
    global para
    assert para.count(a) == 1, a[:80]; para = para.replace(a, b)
swap("Two forms of a preset act on what a vessel is expected to show (13.3), and a third on what it stands on.", "Two forms of a preset act on what a vessel is expected to show (13.3), and two on what it stands on.")
swap("is expected with what is left of it (13.5): e, and the level of its static noise below, are each multiplied by 1 - `removal_loss` x min(a, 1)^`removal_loss_power`, with a the expected value of the cells above the slab at the same place, which the clause of the removal below reads as well.", "is expected with what is left of its flow (13.5): e is multiplied by 1 - `removal_loss` x min(a, 1), with a the expected value of the cells above the slab at the same place, which the clause of the removal below reads as well. Its static noise loses nothing, so that a thin vessel can stand above the noise beside a crossing and below it there.")
swap("With `removal_grey` such a slab stands on a grey, V x `removal_grey` x min(a, 1)^`removal_grey_power`, which is not in e (below).", "With `removal_grey` such a slab stands on a grey, V x `removal_grey` x a, times the weight of the tail by the calibre over `tail_weight` where there is one, and with `foot_grey` on that of the feet as well; neither is in e (below).")
swap("Where the removal leaves a grey, the level above the black", "Where the slab stands on such a grey, the level above the black")
t = t[:i] + textwrap.fill(para, 98, break_long_words=False, break_on_hyphens=False) + t[j:]
i = t.index("- *A tail by the calibre is weighed after the smoothing.*"); j = t.index("- *The white of a display is asked of no vessel.*"); print(t[i:j][-900:])
t = t[:i] + """- *A tail by the calibre is weighed after the smoothing.* With the form `tail_by_calibre_um`
  the labels multiply the smoothed expected value of the cells above a slab by the weight of the
  tail, where the chain smooths the weighted tail: a difference of the same 5 to 10 %. With one
  weight for every tail the two are the same.
- *What a slab loses is expected too large under a wide vessel.* With the form `removal_loss` a
  label takes the loss of the expected value of the vessels above, and the plateau of a wide vessel
  stands above one V at some A-scans, where the loss does not grow any more, and below it at
  others, where it is less. Under a level vessel of 60 um the scans of three presets with a loss of
  0.5 lose 0.93 to 0.96 of the share that the label takes on the axis of the vessel and 0.90 to
  0.98 of it at its edge (the mean of 60 scans each, on straight vessels in a flat retina). And how
  much one scan lost at a place, and how grey it is there, is in no label: the record of its shot
  has both (13.5).
""" + t[j:]
p.write_text(t)
