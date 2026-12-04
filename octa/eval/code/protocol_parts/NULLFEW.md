The null set with few labels. On Giarratano the null set's network was trained further as the
earlier simulator's was, on the same draws with the same steps (Dice; in brackets the difference to
scratch on the same draws; the last column is the difference between the two pre-trained networks on
the same draws, `code/report.py --pair kreitner nullcurves`):

| k | from scratch | after the NULL SET | after the earlier simulator | earlier simulator minus NULL SET |
|---|---|---|---|---|
| 1 | {GIARRATANO_FEW1_SCRATCH} | {GIARRATANO_FEW1_NULL} ({GIARRATANO_NULLGAIN1}) | {GIARRATANO_FEW1_PRE} ({GIARRATANO_GAIN1}) | {GIARRATANO_PAIR1} |
| 2 | {GIARRATANO_FEW2_SCRATCH} | {GIARRATANO_FEW2_NULL} ({GIARRATANO_NULLGAIN2}) | {GIARRATANO_FEW2_PRE} ({GIARRATANO_GAIN2}) | {GIARRATANO_PAIR2} |
| 5 | {GIARRATANO_FEW5_SCRATCH} | {GIARRATANO_FEW5_NULL} ({GIARRATANO_NULLGAIN5}) | {GIARRATANO_FEW5_PRE} ({GIARRATANO_GAIN5}) | {GIARRATANO_PAIR5} |
| 10 | {GIARRATANO_FEW10_SCRATCH} | {GIARRATANO_FEW10_NULL} ({GIARRATANO_NULLGAIN10}) | {GIARRATANO_FEW10_PRE} ({GIARRATANO_GAIN10}) | {GIARRATANO_PAIR10} |
| 20 | {GIARRATANO_FEW20_SCRATCH} | {GIARRATANO_FEW20_NULL} ({GIARRATANO_NULLGAIN20}) | {GIARRATANO_FEW20_PRE} ({GIARRATANO_GAIN20}) | {GIARRATANO_PAIR20} |

Pre-training on the null set is worth about a point with one, two and five regions and nothing from
ten on: a part of the earlier simulator's gain at one to five regions is what any network brings
that has already learned to find bright curves. What the earlier simulator adds beyond that is the
last column: {GIARRATANO_PAIR1} with one region, {GIARRATANO_PAIR2} with two and {GIARRATANO_PAIR5} with five, positive in
every one of the three draws at k = 1 and 2 and in two of the three at k = 5, and nothing from ten
regions on. So with few labels Giarratano does tell the earlier simulator from the null set, which it
cannot do without labels; with three draws the size of the difference is uncertain by nearly its own
amount. The null set's network is worse after one labelled region ({GIARRATANO_FEW1_NULL}) than before any
({GIARRATANO_NULL_UNET_DICE}), more clearly than the earlier simulator's (section 7). And a null set's pre-training is
not worth the same whatever its labels: the quick null set of the check, whose labels are a third as
dense, lost {CHECK_NULL_FEW_LOSS} points to scratch over the five k, where this one gains or holds level.
