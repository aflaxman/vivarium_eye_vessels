## 1. What was done, and how

**Tool.** The colleague's (`octa/forms/code/`), called and not changed. Its tests were run again first:
`test_forms.py quick` 44 of 44 (30 comparisons, 0 pixels differ), `test_layouts.py` 9 of 9. What I added is in
`code/` and has tests of its own: `test_fit.py` 26 of 26 (my faster measure of the cost statistics equals
`stats.measure` number for number under each form on a region and a scan; my unit V with 20,000 draws is within
0.4 % of `forms.unit_v`); `test_surface.py` 13 of 13 (the fit code alone on made-up rows with a planted point).

**The fit** (written into `log.md` at 21:44, before any fit).
- *Surface.* Rendering every candidate on every scan is out of reach on one shared processor (a scan costs
  17 s of scene and 3 to 4 s a rendering with its measurement). So per set, form and statistic a response
  surface is built once: every picture is rendered at a few points of a Latin hypercube in the box of the
  form's free numbers (regions: 21 fit regions x 24 points, 504 rows per form; scans: 10 fit scans spread over
  the fit part x 8 points, 80 rows per form; a point is shared by two or three pictures; one seed a point),
  and (rendered - real of the same picture) is regressed on a number per picture plus a polynomial in the
  free numbers. The degree (first, with squares, with products) is the one that predicts left-out pictures
  best, chosen on rendered rows only.
- *Cost.* The miss of a statistic is the mean over the pictures of (rendered - real), over the SD of the
  statistic between the real pictures of the fit part. **cost = sum of squared misses; no weights.** Scans:
  ridges over V, judge's beading, grain of wide vessels, edge of wide vessels, V over W. Regions: ridges over
  W, judge's beading. An AngioVue fit sums over ROSE-1 scans and Giarratano regions with the same numbers.
- *Kept out of the cost, to test with*: closed share at equal length, width of ridges, free ends per mm,
  beading along strands (the continuity measure: another code than the judge's), bead correlation, gaps,
  cut for 15 mm/mm2, length at 0.4 W, dimmest tenth of ridges. The floor is neither (section 7).
- *Minimum and interval.* Random search and polish on the surfaces; the interval of a number is the 2.5 to
  97.5 % range of a bootstrap over the pictures (pictures drawn again, surfaces fitted again, minimum found
  again), so it carries the spread between pictures AND the noise of the surface. A number whose interval is
  its box is not decided.
- *P* has the levels 1, 2, 3; the estimator's start value (AngioVue 1, Triton 3, PLEX Elite 3) stays unless
  another P lowers the least cost by more than 1 (the renderer update's rule).

**Forms and free numbers.**

| name here | law of a look | looks | free numbers |
|---|---|---|---|
| W-D17 | mean of P Weibull variates (I2) | D17, limit `looks_max` | speckle_cv, overlap_b, speckle_depth_um, smooth_px, looks_max (scans), P |
| W-I1 | the same | I1, limit `looks_max` | the same |
| W-light | the same | the band's stretch law, no limit, tail down the slab; band numbers held (AngioVue 0.4 + hypot(h, 10.7) / 6.9 um; Triton, PLEX 0.5 + hypot(h, 6) / 2.9 um) | speckle_cv, overlap_b, smooth_px, P, tail under a capillary, a factor on the tail of vessels of 19 um and more (scans) |
| LN-D17 | log-normal (D4), the specification as it stands | D17, limit 8, no correlation along depth | speckle_cv, overlap_b, smooth_px |

Boxes: AngioVue CV 0.30 to 0.90, B 0.08 to 0.50, depth 0 to 22 um, smoothing the preset's + 0 to 0.40 px, limit 4 to
14; Triton and PLEX Elite CV 0.15 to 0.60, B 0.20 to 0.80, depth 0 to 20 um. Floor and display: stage 1's (what
the renderer update fitted for `vl` and the export), the same for every form.

**Layouts.** Giarratano: hand tracings with lumens from ridge widths (`hand_w`), regions 1 to 21 fitted, 22 to 30
checked. ROSE-1 training folder: the tracer's layouts with lumens from widths (`self_w`); 10 of the 20 fit scans
carry the surfaces, the 10 check scans the check. OCTAGON: `self_w`, 10 of 24 fit eyes, 12 check eyes. Assumed, as
in stage 1: a traced line is a lumen of 6.5 um at 50 um of depth unless its own ridge is wider than the
picture's typical ridge; a wide vessel is the judge's wide mask + 2 um.
