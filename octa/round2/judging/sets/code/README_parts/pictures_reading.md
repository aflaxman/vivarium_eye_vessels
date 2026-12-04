Read with section 7, point 6 in mind: the renderer's AngioVue numbers were fitted on ROSE-1, so 6.2 and 6.3
show whether that fit holds for designs it was not made with, and only 6.1 and 6.4 compare with pictures that
the renderer was not fitted to.

- **Which form stands for which real pictures.** The two real AngioVue sets differ by half in fullness:
  Giarratano's regions have a density of {{pr_reg_density}} and a skeleton of {{pr_reg_skel}} mm/mm2, the ROSE-1
  superficial scans {{pr_svc_density}} and {{pr_svc_skel}}. No one form can stand for both.
  - The form "loss" stands where ROSE-1 stands, in every design: superficial density {{pv_svc_loss_density}},
    skeleton {{pv_svc_loss_skel}} mm/mm2, median grey {{pv_svc_loss_grey}} against {{pr_svc_grey}} (units and lobules the darker:
    {{pg_svc_loss_ul_grey}}); deep density {{pv_dvc_loss_density}} against {{pr_dvc_density}}, skeleton {{pv_dvc_loss_skel}} against
    {{pr_dvc_skel}} mm/mm2, median grey {{pv_dvc_loss_grey}} against {{pr_dvc_grey}}. None of these is flagged.
  - The form "loss" is **far too sparse and dark for Giarratano's regions**, in every design: density
    {{pv_reg_loss_density}}, skeleton {{pv_reg_loss_skel}} mm/mm2, median grey {{pv_reg_loss_grey}} against {{pr_reg_grey}}. Beside the zone,
    where the real regions hardly differ from one another, every one of the three is flagged in every design
    (second table of 6.4).
  - The form "all" is the nearer one for Giarratano: density {{pv_reg_all_density}}, skeleton {{pv_reg_all_skel}} mm/mm2,
    median grey {{pv_reg_all_grey}}; over all 21 regions no design is flagged in these three. Beside the zone the
    designs part. Units and lobules have the real skeleton ({{pg_regb_all_ul_skel}} against {{pr_regb_skel}} mm/mm2) and
    stay darker and sparser (median grey {{pg_regb_all_ul_grey}} against {{pr_regb_grey}}, density {{pg_regb_all_ul_density}} against
    {{pr_regb_density}}); sprouts and fitted have the real grey and density ({{pg_regb_all_sf_grey}}; {{pg_regb_all_sf_density}}) and
    too much skeleton ({{pg_regb_all_sf_skel}} mm/mm2).
  - The form "all" is **too full for ROSE-1**, in every design: superficial skeleton {{pv_svc_all_skel}} against
    {{pr_svc_skel}} mm/mm2; sprouts and fitted are also too bright (median grey {{pg_svc_all_sf_grey}} against {{pr_svc_grey}}
    superficial, {{pg_dvc_all_sf_grey}} against {{pr_dvc_grey}} deep).
  - So the nearer pictures for `giarratano` are in the sets `_all_svc`, for `rose1_svc` and `rose1_dvc` in the
    sets `_loss_svc` and `_loss_dvc`.
- **The slab of both against OCTA-500.** The form "loss" is near in the body of the picture in every design:
  median grey {{pv_inner_loss_grey}} against {{pr_inner_grey}}, density {{pv_inner_loss_density}} against {{pr_inner_density}}, skeleton
  {{pv_inner_loss_skel}} against {{pr_inner_skel}} mm/mm2. The form "all" is brighter and fuller ({{pv_inner_all_grey}};
  {{pv_inner_all_density}}; {{pv_inner_all_skel}}); its median grey against the plateau is flagged in every design
  ({{pv_inner_all_greyrel}} against {{pr_inner_greyrel}}). **Far in both forms:** the top of the grey scale (the makers of
  OCTA-500 stretched every picture until 1 % of its pixels are at 255; the renderer shows AngioVue's display:
  95th percentile {{pv_inner_loss_p95}} against {{pr_inner_p95}}, plateau {{pv_inner_loss_v}} against {{pr_inner_v}}; a network is given a
  picture standardised by its mean and SD, which undoes a stretch but not the clipping); and the thin ridges,
  which look {{pv_inner_loss_width}} um wide in "loss" and {{pv_inner_all_width}} in "all" against {{pr_inner_width}}, and of which
  "loss" has more ({{pv_inner_loss_ridges}} against {{pr_inner_ridges}} mm/mm2). One-sided in every design, flagged only in
  "all" of fitted: the wide vessels stand less far above the rest (the plateau lies {{pv_inner_loss_vz}} SDs above
  the mean of a "loss" picture, {{pv_inner_all_vz}} of an "all" picture, {{pr_inner_vz}} of a real one).
- **Every slab and form:** {{pv_inner_loss_levels}} grey levels, where real pictures use {{pr_inner_levels}} (OCTA-500) to
  {{pr_dvc_levels}} (ROSE-1 deep); and more length of thin ridges than the real pictures hold, flagged in every
  superficial and deep set (superficial {{pv_svc_loss_ridges}} against {{pr_svc_ridges}}, deep {{pv_dvc_loss_ridges}} against
  {{pr_dvc_ridges}} mm/mm2 in "loss"; the same in "all").
- **How vessels that look 15 to 30 um wide stand out.** Nearly every thin ridge looks that wide, on both sides,
  so the class is the capillary bed and the twigs together. A typical one is about as bright against the
  plateau as a real one in the superficial slab ({{pv_svc_loss_typ}} against {{pr_svc_typ}}), a little dimmer in the deep
  slab of "loss" ({{pv_dvc_loss_typ}} against {{pr_dvc_typ}}), brighter in the slab of both ({{pv_inner_loss_typ}} in "loss",
  {{pv_inner_all_typ}} in "all" against {{pr_inner_typ}}; flagged in "all") and dimmer in Giarratano's regions
  ({{pv_reg_loss_typ}} and {{pv_reg_all_typ}} against {{pr_reg_typ}}). The brightest tenth stands about as far above the typical
  one as in real pictures in the superficial slab ({{pv_svc_loss_top}} against {{pr_svc_top}} times) and less far in the
  slab of both ({{pv_inner_loss_top}} against {{pr_inner_top}}). **What is far is how much of them stands out in "loss":**
  the length of such ridges that are as bright as a vessel the graders mark as large is {{pv_svc_loss_out}} mm/mm2
  in the superficial slab against {{pr_svc_out}} and {{pv_dvc_loss_out}} against {{pr_dvc_out}} in the deep slab (flagged in every
  design), and {{pv_inner_loss_out}} against {{pr_inner_out}} in the slab of both (flagged in sprouts). In the form "all"
  the brighter bed raises the mean and SD of a picture and the same ridges stand out less ({{pv_svc_all_out}},
  {{pv_dvc_all_out}}, {{pv_inner_all_out}}); in the deep slab then too few of them do (share {{pv_dvc_all_outshare}} against
  {{pr_dvc_outshare}}, flagged in every design). The table of centre lines in 6.1 says the same of the slab of both in
  another way: {{trees_measured}}
- **The avascular zone** by the fixed rule: superficial {{pv_svc_loss_zone}} mm2 in "loss" and {{pv_svc_all_zone}} in "all"
  against {{pr_svc_zone}}; slab of both {{pv_inner_loss_zone}} and {{pv_inner_all_zone}} against {{pr_inner_zone}}; deep
  {{pv_dvc_loss_zone}} and {{pv_dvc_all_zone}} against {{pr_dvc_zone}}. No set is flagged (real zones differ widely). The loss
  dims the capillaries at the edge of the zone and the rule then finds a larger zone, as the renderer's maker
  noted.
- **Between the designs.** The four share the eyes and the drawn trees, and in most quantities they lie nearer
  to one another than any of them to the real pictures. Where they part, sprouts and fitted are the fuller and
  brighter pair (superficial "all": median grey {{pg_svc_all_sf_grey}} against {{pg_svc_all_ul_grey}}, skeleton
  {{pg_svc_all_sf_skel}} against {{pg_svc_all_ul_skel}} mm/mm2).
