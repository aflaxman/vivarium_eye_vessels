## 6. Labels

`labels(scene, shot, slabs, fine, policies)` returns a dictionary of arrays on the grid of the exported
picture and, with `fine=True`, each soft or boolean label also on the fine grid of the field (4 `a_scans` a
side, key `<name>_fine`). Everything comes from the network and from the record of the shot; nothing is
detected in the picture. `LABELS` holds, for each name, dtype, unit, definition and the slabs it exists
for; the data set writes it as `labels.json`. Module, grids and the geometry are the export prototype's;
slab membership by lumen is the thin volume's. Nothing of this section is built: `labels.py` is work
package 8.

**The principle (D21; new in version 3 as a rule, and what version 2 already did).** A label of a data
set is drawn from the truth of the simulation: from the geometry that was acquired (6.1 to 6.3) and, for
what a picture shows, from the value that the picture is expected to have at a place (6.4), which is a
function of the network, the scene and the settings of the scan and never of the noise that was drawn.
Four things follow.

- **Exact labels** (6.2) are geometry.
- **`visible`** (6.4) is the truth less what this scan cannot show.
- **A policy label** (6.5) is the truth, chosen and drawn as the graders of one public set choose and
  draw. Its rule may read the picture, that is the expected picture value, the noise level of the place
  and the mean and spread of the grey of the picture, **to choose among true vessels and to give a stroke
  its width; it never marks a pixel that no true vessel explains**. A policy is data, a record of numbers
  and words, not code: its numbers and its form are replaced without a change of the code that draws
  (6.5), which is how the experiments that are planned (6.10) will change it.
- **A rule that reads the picture alone** (a grey cut, a tracer of ridges with a threshold) is a
  measuring instrument. It says what the graders of a real set mark, and it calibrates a policy against
  them (6.7). It is kept with the validation code (`vnv/octa_graders.py`, 6.8) and labels no data set.

Why (the grader check, on 30 trainings of labels read from the picture, the truth only taking marks
away): **a label that is a function of the picture is a filter, and a network taught it learns the
filter.** Measured: the marks of such a network on 30 real development pictures agree with the marks of
its rule at a Dice of 0.82 to 0.83 (ROSE-1 superficial) and 0.95 to 0.96 (Giarratano), and with the
graders at 0.68 and 0.86, where the rule itself has 0.66 and 0.87. On ROSE-1 superficial no label read
from the picture beats the label drawn from the network once a real number sets the threshold (D21). The
one label that marks what a grader marks and is drawn from the truth, the large-vessel label by lumen
(D22, 6.7), is the one that gained. Shown by this: labels by those rules of the picture do not close the
gap to a real label. Not shown: that a label which marks what a grader marks, drawn from the truth, would
not; the experiment that would show it is planned and has not run (6.10).

The sections: 6.1 to 6.4 and 6.6 as in version 2; 6.5 the policies as data; 6.7 the calibration of the
large-vessel label; 6.8 the measuring instruments; 6.9 what is read again when the renderer changes; 6.10
what stays a start value and what would settle it.
