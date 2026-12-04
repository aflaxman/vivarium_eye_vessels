## 6. Flow response (item 10)

Does each prototype use the speeds of the network?

- Thin-volume prototype: yes, at nominal. A segment's signal is multiplied by 1 - exp(-alpha t) with alpha = 2
  per ms times speed / 1.3 mm/s and t the time between repeated B-scans (5.0 ms AngioVue 3 mm, 3.7 ms Triton,
  3.5 ms PLEX). A segment without a speed in the table is drawn saturated, a segment with speed 0 not at all.
- Export prototype: no. Every fitted preset has its flow response switched off; speeds are not read, and a
  capillary with speed 0 is drawn at full brightness. Its alternative response (the same alpha, applied inside
  the overlap law) exists and works when switched on.

On the bench (section 5.6): a 6 um capillary at 0.01, 0.03, 0.1, 0.2, 0.3, 0.6 mm/s reads 0.08, 0.21, 0.56,
0.81, 0.92, 0.99 of the same capillary without a speed in the thin-volume prototype (AngioVue; Triton and PLEX
0.05 to 0.06, 0.15 to 0.16, 0.43 to 0.45, 0.68 to 0.70, 0.83 to 0.85, 0.97 to 0.98), and 0.98 to 1.05 at every
speed, zero included, in the export prototype at nominal. With the export prototype's response switched on:
0.13, 0.32, 0.69, 0.85, 0.95, 0.98 (chart: `sheets/chart_flow_response.png`).

In the rendered eye (designs' networks with their own speeds, superficial slab, capillaries under 9 um; number of
ridges found and their median brightness):

@INSITU_SPEED_TABLE@

What a slow or unperfused capillary looks like:

- Thin volume: at 0.1 mm/s half as bright as a saturated one, at 0.03 mm/s a fifth, at 0 gone. In the picture the
  slow capillaries are not dimmer ridges, they are missing: capillaries slower than 0.05 mm/s are 7 to 17 % of
  the capillary length of the designs and 0.9 to 1.8 % of the ridges found. The ones that are found are dim for
  another reason (their axial fill), so the speed shows only as 0.25 V against 0.35 V between the slowest and
  the fastest.
- Export: the same as any other capillary (0.64 V at under 0.02 mm/s, 0.70 V at over 0.8 mm/s, the difference
  being their lumens). Non-perfusion cannot be rendered at nominal settings.

Which is right depends on speeds that the networks do not have yet. Human capillaries run at 1.2 to 1.5 mm/s
(0.3 to 3.5; adaptive optics, research table of this project), at which both responses are saturated: then the
export prototype's nominal is the right picture of a healthy eye, and the flow response matters only for
unperfused or nearly stopped vessels. The designs' capillaries run at medians of 0.18 to 0.31 mm/s with a
quarter of their length under 0.08 to 0.13 mm/s; with those the thin-volume prototype loses 5 to 10 grey levels
of the median (section 4.2) and its slowest tenth of capillaries. The research file records no published link
from the decay rate to a speed in mm/s; both prototypes use the same linear rule, so the rule is not what
separates them.
