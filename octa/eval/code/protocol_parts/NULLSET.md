The null set, and what each test can tell. The network of the null set has seen bright curves of
the right widths with labels of the right density, and nothing of a retina (section 6). Where it
reaches the earlier simulator, the test cannot credit a simulator's anatomy:

- Giarratano cannot tell the earlier simulator from the null set. The null set scores
  {GIARRATANO_NULL_UNET_DICE} in Dice and the earlier simulator {GIARRATANO_SIM_UNET_DICE} (earlier simulator minus null
  set, region by region: {GIARRATANO_SIM_ABOVE_NULL}; the earlier simulator is better on {GIARRATANO_SIM_BEATS_NULL}), and the null
  set is ahead in clDice ({GIARRATANO_NULL_UNET_CLDICE} against {GIARRATANO_SIM_UNET_CLDICE}) and in cl-F1@1 ({GIARRATANO_NULL_UNET_CL_F1_T1} against
  {GIARRATANO_SIM_UNET_CL_F1_T1}). Half a point of Dice is within what seeds and steps do (section 11, point 7): the two
  are level, and both are below the filter ({GIARRATANO_BEST_DICE}). The development part says the same with more
  trainings: the null set stands at {GIARRATANO_DEV_NULL_UNET} there and the earlier simulator at
  {GIARRATANO_DEV_SIM_UNET} (section 9.4). What this test rewards without labels is
  finding bright ridges of capillary width at the right density, and random curves teach that as
  well as simulated capillaries do. The few-label test on the same set does tell the two apart
  (below).
- OCTA-500 tells them apart by {OCTA500_3M_SIM_ABOVE_NULL_POINTS} points of Dice, on {OCTA500_3M_SIM_BEATS_NULL} eyes. The null set's
  network finds half of the labelled vessels (cl-rec@3 {OCTA500_3M_NULL_UNET_CL_RECALL}; it marks {OCTA500_3M_NULL_UNET_PRED_FRACTION} of the
  pixels where the graders mark {OCTA500_3M_NULL_UNET_LABEL_FRACTION}). Without labels this is the test on which a row says
  most about a simulator.
- ROSE-1 superficial tells the earlier simulator from this null set by {ROSE1_SVC_SIM_ABOVE_NULL_POINTS} points of Dice, on
  {ROSE1_SVC_SIM_BEATS_NULL} images, but the distance depends on the null set's label rule. Here only the three
  wider classes of curves are traced as centre lines, and the network then leaves most real
  capillaries out (it marks {ROSE1_SVC_NULL_UNET_PRED_FRACTION} of the pixels against a labelled {ROSE1_SVC_NULL_UNET_LABEL_FRACTION}). The quick
  null set of the check, whose few curves are all traced, scored {CHECK_NULL_ROSE1_SVC_DICE} in Dice and {CHECK_NULL_ROSE1_SVC_CL_F1} in
  cl-F1@3 on this test, where the earlier simulator has {ROSE1_SVC_SIM_UNET_DICE} and {ROSE1_SVC_SIM_UNET_CL_F1}. Hold a simulator
  against the higher of the two floors here: {CHECK_NULL_ROSE1_SVC_DICE} in Dice, and in cl-F1@3 a floor that the
  earlier simulator does not clear.
- ROSE-1 deep tells nothing: the null set ({ROSE1_DVC_NULL_UNET_CL_F1} in cl-F1@3) is above the earlier simulator
  ({ROSE1_DVC_SIM_UNET_CL_F1}), and the two mark {ROSE1_DVC_NULL_UNET_PRED_FRACTION} and {ROSE1_DVC_SIM_UNET_PRED_FRACTION} of the image where the label,
  grown to strokes, marks {ROSE1_DVC_SIM_UNET_LABEL_FRACTION}.

The quick null set of the check (11 training pictures of 128 px with 17 curves each, whose `all`
label marks {CHECK_NULL_ALL_FRACTION} of the pixels; not in the tables) scored {CHECK_NULL_GIARRATANO_DICE} on Giarratano, {CHECK_NULL_ROSE1_SVC_DICE} on ROSE-1
superficial, {CHECK_NULL_OCTA500_3M_DICE} on OCTA-500 and {CHECK_NULL_ROSE1_DVC_CL_F1} (cl-F1@3) on ROSE-1 deep. The null set of the tables
is higher on Giarratano and on OCTA-500, where its labels have the density of the real ones, and
lower on ROSE-1 superficial, for the reason given. A null set is one of a family: this one was
fixed before it was scored and was not changed after, and a floor is only as high as the null sets
that were tried.
