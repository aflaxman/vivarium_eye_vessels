Read together:

- **The second label is the pilot's label carried a little further down the trees and drawn to the look.** In
  {{large2_designs}} it holds {{large2_mm}} mm/mm2 of vessel against {{pilot_mm}} above the pilot's cut. The two labels
  of an eye overlap with a Dice of {{large2_dice_with_pilot}}. Every piece of it is an artery or vein that the form shows
  ({{large2_on_visible}} of its skeleton lies on the renderer's `visible_all`).
- **It covers a quarter more of a picture than the graders' labels do: {{large2_fraction_range}} against
  {{large_fraction_real}}.** The pilot's rule covers {{large_fraction_range}}. Both causes are in the pictures, not in the two
  numbers of the rule. More length: a label that stops where the graders stopped, by their own measure, marks
  {{second_over_real_length}} times their length of centre lines per picture, because the rendered inner pictures hold more
  vessel of that look than the real ones (section 6.1); its skeleton is {{large2_skel_range}} mm/mm2 against
  {{large_skel_real}}. Wider strokes: under the label a vessel looks {{label_width_q50_second}} um wide at the median, under
  the graders' label {{label_width_q50_real}} um, so strokes drawn to the look come out wider (area over skeleton
  {{large2_stroke_range}} px against {{large_stroke_real}}).
- **The graders' cut and the graders' amount cannot both be had** as long as the trees and the look of a vessel
  are as they are. The rule keeps the cut. For the amount (`code/large2_cuts.py`; no set was made):

{{large2_cuts}}

  The graders' length of marked centre lines is reached from a lumen of {{cut_of_the_graders_length}} um (such a label
  has its half point at {{half_at_the_graders_length}} SD, the graders at {{z_star}}); the graders' share of the picture, with
  the strokes of the second rule, from {{cut_of_the_graders_fraction}} um ({{half_at_the_graders_fraction}} SD).
- **The strokes** are spread in width as the graders' are, but for their few widest: shares of the skeleton 1-2 /
  3-4 / 5+ px wide {{large2_shares}} against {{large_shares_real}}; the pilot's rule {{large_shares_pilot}}.
- **By the yardstick of the rule's own picture form** the second label stands to the rendered pictures about as
  the graders' label stands to the real ones: Dice {{try_sim_dice}} here, {{try_real_dice}} there; the pilot's label on the
  same pictures {{try_sim_dice_pilot}}.
- **What neither label has.** The graders follow a vessel on to its dim end ({{real_share_below_z_star}} of their
  labelled length lies under their own half point; a twentieth of it under {{label_z_q05_real}} SD, of the second label
  under {{label_z_q05_second}}), and {{label_under25_real}} of their labelled length looks under 25 um wide ({{label_under25_second}} of
  the second label's, {{label_under25_pilot}} of the pilot's). Both rules cut a vessel where its lumen passes one number,
  and in the rendered pictures no class of arteries and veins looks narrower than {{sim_width_floor}} um, whatever
  its lumen (4.4).
- Which of the two labels serves the test better is what the trainings are for. Nothing here predicts it.
- For another design or form: add the pair to `large2_rule.LARGE2_SETS`, run `large2_measure.py sim DESIGN FORM`,
  `large2_rule.py calibrate` (the cut is measured again on all pairs together) and `sets`.
