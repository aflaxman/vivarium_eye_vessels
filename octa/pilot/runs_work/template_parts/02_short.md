## In short

1. **The path works.** All {{doc['compute']['simulated_trainings'] + doc['compute']['reverse_trainings']}}
   trainings of the queue ran ({{doc['compute']['simulated_trainings']}} on simulated sets,
   {{doc['compute']['reverse_trainings']}} on real labels for the reverse test); none failed, none had to be
   repeated, every saved network gives its record again, and nothing of the harness, the sets or the
   repository was changed. {{minutes(doc['compute']['cpu_s_total'])}} minutes of CPU, one thread per
   process, no process above {{f"{doc['compute']['peak_rss_mb_max']:.0f}"}} MB.
2. **Against the bar** (primary score, whole development part; section 9.1 has the table). The
   prototype sets are clear of the null set on the two tests that can tell (OCTA-500: {{R('octa500_3m')}}
   against {{B('null_set', 'octa500_3m')}}; ROSE-1 superficial: {{R('rose1_svc')}} against
   {{B('null_set', 'rose1_svc')}}). They are below the earlier simulator on OCTA-500
   ({{B('earlier_simulator', 'octa500_3m')}}) and around it on ROSE-1 superficial
   ({{B('earlier_simulator', 'rose1_svc')}}). They are below the best filter on every superficial test
   ({{B('best_filter', 'octa500_3m')}}, {{B('best_filter', 'rose1_svc')}}; Giarratano
   {{P('units_export_svc', 'giarratano')}} against {{B('best_filter', 'giarratano')}}). ROSE-1 rows:
   {{ROSE_NOTE}}.
3. **Why OCTA-500 is low: the operating point, not the ranking.** The six networks mark
   {{RS('octa500_3m', 'pred_fraction')}} of a real image where the graders mark {{LF('octa500_3m')}}. Marking
   as many pixels as the graders, the four sets with capillaries would score
   {{XR(CAP, 'octa500_3m', 'break_even_dice')}}, where the earlier simulator stands by the same reading
   ({{X('kreitner', 'octa500_3m', 'break_even_dice')}}). The likeliest cause is the `large` label, which
   cuts by a lumen that the pictures do not show: a network trained on the real labels, read the other
   way, marks
   {{f"{min(v('octa500_3m', n, 'pred_fraction') / v('octa500_3m', n, 'label_fraction') for n in SVC6):.1f} to {max(v('octa500_3m', n, 'pred_fraction') / v('octa500_3m', n, 'label_fraction') for n in SVC6):.1f}"}}
   times what that label marks in the simulated pictures. The slab (superficial against a projection
   of both plexuses) may add to it; this run cannot split the two.
4. **Capillaries against trees only.** With the picture-plane instrument the set with capillaries is
   ahead in both seeds on both tests (by {{pts(e('units_export_svc', 'trees_export_svc', 'octa500_3m', 0)['mean'])}} and
   {{pts(e('units_export_svc', 'trees_export_svc', 'octa500_3m', 1)['mean'])}} points on OCTA-500,
   {{pts(e('units_export_svc', 'trees_export_svc', 'rose1_svc', 0)['mean'])}} and
   {{pts(e('units_export_svc', 'trees_export_svc', 'rose1_svc', 1)['mean'])}} on ROSE-1 superficial; the size
   follows the trees-only set, which is the unsteady one). With the thin-volume
   instrument (one training each) they add nothing or cost
   ({{EP('units_physics_svc', 'trees_physics_svc', 'octa500_3m')}} and
   {{EP('mesh_physics_svc', 'trees_physics_svc', 'octa500_3m')}} points on OCTA-500). In every pair the
   network of the set with capillaries ranks pixels better and no longer marks capillary clumps as
   large vessels; it also marks less, and that is what the rows show.
5. **The thin twigs** change nothing that this run can see
   ({{EP('mesh_physics_svc', 'meshnotwigs_physics_svc', 'octa500_3m')}} and
   {{EP('mesh_physics_svc', 'meshnotwigs_physics_svc', 'rose1_svc')}} points, one training each).
6. **One training per set does not order sets.** A second seed moved units_export_svc by
   {{pts(SEEDR('units_export_svc', 'octa500_3m'))}} points and trees_export_svc by
   {{pts(SEEDR('trees_export_svc', 'octa500_3m'))}} on OCTA-500 ({{pts(SEEDR('units_export_svc', 'rose1_svc'))}}
   and {{pts(SEEDR('trees_export_svc', 'rose1_svc'))}} on ROSE-1 superficial). {{NROWS(1)}} of the
   {{NROWS()}} rows (a set on a test) are one training.
7. **The deep row is upside down.** On ROSE-1 deep the thin-volume set scores
   {{P('units_physics_dvc', 'rose1_dvc')}} (above the filter's {{B('best_filter', 'rose1_dvc')}}) and the
   picture-plane set {{P('units_export_dvc', 'rose1_dvc')}}: the network of the fainter pictures could not
   learn its label and kept the band round the avascular zone, which the test rewards.
8. **The reverse test.** The network trained on the real Giarratano labels reads the picture-plane
   pictures with capillaries as easily as real regions ({{V('giarratano', 'units_export_svc', 'dice')}} against
   {{RT('giarratano', 'dice')}}) and finds their label too wide; in the thin-volume pictures it leaves out
   {{f"{100 * (1 - max(v('giarratano', n, 'recall_capillary_part') for n in ('units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'))):.0f} to {100 * (1 - min(v('giarratano', n, 'recall_capillary_part') for n in ('units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'))):.0f} %"}}
   of the capillary label, on pixels that are dark. The network trained on the real OCTA-500
   labels agrees with no set's `large` label ({{VR('octa500_3m', SVC6, 'dice')}} against
   {{RT('octa500_3m', 'dice')}} on real images).
9. **What went wrong or was awkward** (section 10): the `large` rule and the deep ring rule decided
   their rows; the harness's tables show one operating point and no ranking; its own check
   (`check_protocol.py`) fails after any development run until the protocol is filled again
   ({{doc['checks']['check_protocol']['failed']}} of {{doc['checks']['check_protocol']['passed'] + doc['checks']['check_protocol']['failed']}}
   checks here); other sessions' load let only {{doc['compute']['started_beside_another_job']}} of the
   {{doc['compute']['job_starts']}} jobs run beside another.
10. **What this run cannot say** (section 9.6): anything about the simulator that is being built, an
    order of designs or instruments, a result on a test part, or whether such pictures help once a few
    real labels exist.

