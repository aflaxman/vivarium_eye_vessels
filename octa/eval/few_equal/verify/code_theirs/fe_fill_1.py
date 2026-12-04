"""Fills the parts of the answer's text that waited for group c (run once; kept for the record of what was written when)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rep(t: str, old: str, new: str) -> str:
    assert t.count(old) == 1, old[:70]
    return t.replace(old, new)


p = ROOT / "answer_after.md"
t = p.read_text()
t = rep(t, "7. <<DESC-STROKE>>", """7. **The stroke-label form of the earlier simulator** (one training) stands 3.5 to 3.8 points above the authors' labels before any real label (0.825 against 0.787 and 0.790) and level with them after one, five or twenty labels (-0.3 to +0.1 points, at either rate). A lead that came from a label policy nearer to the graders' is gone after a single labelled image. The project's lumen-label set minus the stroke-label form: +0.1 to +0.4 points at 0.002 and +0.9 to +1.0 at 0.0003 with one label, +0.1 and +0.7 with five, 0.0 to +0.5 with twenty: the same picture as against the authors' labels. So the question of the first test's check, whether a lead of a project set over `kreitner` on OCTA-500 is a lead of the label rule, has this answer here: after real labels there is no lead to explain at the fast rate, and the small lead at the slow rate is the same over both label forms.""")
t = rep(t, "The earlier simulator minus random curves does the same (+0.9 to +1.5 at 0.0003 at every k; -0.1 to +0.7 at 0.002).",
        "The earlier simulator minus random curves does the same (+0.7 to +1.5 at 0.0003 over the three k; -0.1 to +0.7 at 0.002).")
t = rep(t, "in all 24 pairings of trainings, rates and k that were formed, by 0.2 to 1.2 points", "in all 24 pairings of trainings, rates and k that were formed, by 0.15 to 1.2 points")
t = rep(t, "at the slow rate every simulator reads up at k = 1 and 5 (held, but for one training of random curves at k = 5)",
        "at the slow rate every simulator reads up at k = 1 and 5 (held; of random curves, which I had not counted among them, one training reads nothing at k = 5)")
t = rep(t, "the two trainings of a set end within half a point (held but for random curves at k = 1, 0.6)",
        "the two trainings of a set end within half a point (held for the three simulators, 0.0 to 0.3; random curves 0.2 to 0.6)")
t = rep(t, "0.002 is the higher of the two on the validation part in 80 of 81 arm-draws of groups a and b, and the k training images choose it in 81 of 81.",
        "0.002 is the higher of the two on the validation part in 89 of 90 arm-draws, and the k training images choose it in 90 of 90.")
t = rep(t, "random curves +1.4 to +2.0; the earlier simulator +0.5 to +1.1; `g1_units_inner` +0.8 to +1.1; `g1lumen_units_inner` +0.3 to +0.6.",
        "random curves +1.4 to +2.0; the earlier simulator +0.5 to +1.1 (its stroke-label form +0.8 to +1.1); `g1_units_inner` +0.8 to +1.1; `g1lumen_units_inner` +0.3 to +0.6.")
t = rep(t, "At 0.002 all eight saved networks end above training from scratch in every one of the three draws (24 of 24), by 0.3 to 0.9 points",
        "At 0.002 all nine saved networks end above training from scratch in every one of the three draws (27 of 27), by 0.3 to 0.9 points")
t = rep(t, "<<OWNER>>", """**With one real labelled image on OCTA-500: yes, it is a better start than training from scratch at the same rate.** A network that was pre-trained on the project's simulated eyes ends about 3 points of Dice above a network trained from scratch when both are trained at the faster rate (0.002), and a little over 4 points above it when both are trained at the slower one (0.0003): that is the set whose labels are cut by lumen. For the set whose labels are read from the picture it is 2.3 to 2.4 and 3.1 to 3.3 points. Both pre-trainings of each set say the same, in every draw. The gain that the first test showed with one label was real, and it was under-read: its from-scratch arm ran at the better rate.

**With five: yes**, by 2.2 points at the faster rate and 2.8 at the slower (lumen labels), and by 1.5 to 1.8 points for the other set.

**With twenty: it depends on the rate, and at the better rate it is under a point.** At 0.002, which is the better rate for every arm on this test, the lumen-label set ends 0.7 to 0.8 points above scratch in every draw; the rule asks for a full point and reads nothing. At 0.0003 it is 1.2 to 1.4 points above scratch, and that is read. The picture-label set is 0.3 to 0.5 points above scratch at either rate, which is not read.

**Is it a better start than the earlier simulator or than random curves? That is not shown, and at the better rate there is little room for it.**

- Random curves help too. A network that was pre-trained on random bright curves on noise, with no anatomy at all, ends 2.0 to 2.6 points above scratch with one label at either rate, and 1.7 to 2.2 with five at the faster rate. The first test could not show this (it had +0.3) because of its two rates.
- At the faster rate the project's lumen-label set is 0.2 to 1.0 points above random curves with one label and level with them (within half a point) with five and twenty. At the slower rate it is about 2 points above them with one label and 1.4 to 1.9 with five (read up in every pairing of the pre-trainings), and 0.7 to 1.4 with twenty. So what the simulated anatomy adds shows where the training is slow and short, and hardly where it is fast.
- Against the earlier simulator of Kreitner et al. nothing can be read at any number of labels: the lumen-label set is 0.1 to 0.5 points above it at the faster rate and 0.7 to 1.0 at the slower with one label, and within about half a point with five and twenty. The picture-label set is BELOW the earlier simulator in every pairing, by up to 0.4 points with one label and by 0.3 to 0.8 with five and twenty (not read either).
- Every start is one draw of its simulated set, and another draw of the same set can move a score by a few tenths of a point (the coordinator's note; not measured here). So none of this ranks the sets.

**What I take from it.** Pre-training on simulated pictures is worth two to four points of Dice on OCTA-500 when one to five real labelled images are all there is, with this small network, and under a point when twenty are there. That stands at equal rates, at both of them and for both pre-trainings. What does not stand is that the gain comes from the simulated eyes being like eyes: at the better rate most of it is had from random curves. And by the rule that was fixed before the first test none of it speaks for more than a saving of training time, because a network from scratch has not finished learning in 500 to 1,000 steps. <<OWNER-D>>

All of it under the limits of section 7: three draws, ten validation images, one small network, two rates, one draw of every set, a third look at the same images, nothing confirmed on a test part.""")
p.write_text(t)
p = ROOT / "answer_section0.md"
t = p.read_text()
t = rep(t, "The stroke-label form of the earlier simulator against its authors' labels: no difference shown at any k (-0.0034 to +0.0005).",
        "`g1_units_inner` against random curves: 'it depends on the training' at one label (at 0.0003 two of four pairings read up), no difference shown at five and twenty. "
        "The stroke-label form of the earlier simulator against its authors' labels: no difference shown at any k (-0.0034 to +0.0005).")
p.write_text(t)
print("filled")
