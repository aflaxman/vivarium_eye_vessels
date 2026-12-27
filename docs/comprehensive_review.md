# Comprehensive review of the particle growth model

This is the review of the model as it stood at commit 091564c: vessels grown as the frozen trails of
force-steered particles, split on a clock, ended by a force threshold, remodeled by a Poiseuille
solve, and calibrated against a 33-term score. It records what was found, how firmly each finding
stands after an independent re-derivation, and why the conclusion was to replace the growth core
instead of tuning it further.

## 1. Scope and method

- **Six dimensions.** The growth core (`components/particles.py`), fields and forces
  (`components/boundaries.py`), flow remodeling and plexus layers (`components/flow.py`,
  `components/plexus.py`), measurement and calibration (`vnv/`), the realism of the generated
  vasculature, and engineering health (tests, CI, packaging, documentation, performance, leftovers).
- **Every finding was derived twice.** Each dimension was reviewed once; a second, adversarial
  reviewer then re-derived every finding with independent scripts from three sources: the code, two
  full 800-step runs of the shipped model (seeds 123456 and 11; the first reproduces the committed
  score of 47.83 exactly), and instrumented short runs of at most 150 steps. Real anatomy is the 15
  healthy eyes of the HRF fundus dataset, measured through the same code path as the simulation
  wherever the two are compared.
- **Outcome.** 107 findings: 75 confirmed, 32 partially confirmed (the core holds, but a number, an
  attribution or a universal claim was corrected), none refuted. After verification 15 are rated
  critical, 55 major, 36 minor and one a nit. The second reviewers also raised 27 points the first
  had missed; they close each part of section 3.
- **Limits.** Two full seeds; no experiment longer than 150 steps; the ROSE OCTA images were not
  available, so the 11 OCTA-derived targets could not be re-derived and statements about real
  capillary beds are unchecked.

Conventions. Lengths are in model units unless a physical unit is given; the V&V harness pins one
unit to 4.5 mm and rasterizes at 255.75 px per unit (17.6 um per pixel), and millimetre and
micrometre values use that pin. A pair written `a / b` is seed 123456 / seed 11; two values joined
by "and" are the same two seeds in that order unless the sentence says otherwise. "Arteriole-class"
means every vessel above the 0.00095 capillary cut-off. "Real eyes" always means the 15 healthy eyes
of the HRF fundus dataset. File names and line numbers are those of the reviewed commit, so
`model_spec.yaml` is the specification of the particle model reviewed here. Most of the files that
this review names (the particle components, the flow solver, the scoring modules `vnv/metrics.py`,
`vnv/compare.py` and `vnv/calibrate.py`, `docs/realism_roadmap.md`, `docs/poiseuille_flow.md`, the
tests and most specifications) have since been removed from the repository. They can be read at
commit 091564c, for example with `git show 091564c:src/vivarium_eye_vessels/components/particles.py`.
The last section says what became of each finding.

## 2. The verdict

**The texture is right, the anatomy is wrong, and the score that steered 24 rounds of tuning cannot
tell the difference.** Averaged over an image, the generated network resembles a retina: skeleton
and area density, the caliber profile, segment lengths, Horton ratios (bifurcation ratio about 3)
and capillary spacing sit near real values. Looked at as a vascular tree, it is not built like one.
Trunks loop and double back, arteries cross arteries, a first-order vein runs through the macula,
branch calibers are unrelated to the tissue the branch feeds, a third of the "finished" network is
transient, and the arteriole trees stop growing with part of the tissue unserved. None of this moves
the calibration objective, which the shipped model already satisfies as well as a real eye does.

### 2.1 What is sound and worth keeping

- **Determinism and bookkeeping.** The 800-step runs reproduce the committed numbers exactly (68,000
  particles, 63,871 frozen, score 47.83), and the particle graph is sound: 6 rooted trees, no
  orphans, no dangling parent or anastomosis ids. Draws are keyed by particle index and time, which
  the project's bit-for-bit controls rely on.
- **The representation and the ingredients.** A parent-pointer forest with per-node caliber, tree
  identity, layer and fusion links; the Murray radius and angle helpers; demand sites with a kill
  distance, tracked separately for arteries and veins; a demand-free fovea; a second lattice at
  capillary scale.
- **The flow algebra.** Laplacian assembly, Dirichlet elimination and the sparse solve are correct,
  unit-tested and cheap: the complete 64k-node graph solves in 0.11 s.
- **The measurement harness as an idea.** One image pipeline reads both sources, the basic
  estimators are numerically sound, the 19 HRF-derived targets re-derive within 1.3%, and the
  harness is decoupled from the growth code (42 tests in under 1 s).

### 2.2 What is fundamentally wrong

1. **Growth is steering, not construction.** A vessel is the trail of a point particle that a
   fixed-magnitude pull (0.35, or 0.55 with arcade guidance) drags toward unserved tissue. That pull
   matches or exceeds the peak repulsion of a single vessel (0.33-0.50), so tips cross vessels of
   their own tree and trunks loop.
2. **Nothing is a constraint.** The field boundary, the foveal zone, the plexus planes and vessel
   exclusion are soft forces that leak: 20.3% / 20.5% of the superficial arteriole-class length lies
   outside the tissue. The same repulsion doubles as the signal that ends a path.
3. **Branching and termination ignore demand.** Splits fire on a global 18-step clock, demand
   recruits the nearest tip and never a vessel wall, and a path ends when a summed force exceeds
   2.0. No surviving arteriole-class particle was laid after about step 560-580; at step 800 no
   arteriole-class tip is alive, and 160 and 296 of 1,247 demand sites still lack arterial supply.
4. **Calibers are drawn at birth and then clamped.** Of the arteriole-class particles 35.3% / 32.3%
   sit exactly at the 0.001 floor and 10.7% / 7.3% exactly at the 0.003 cap; the reported junction
   exponent of 3.00 is measured on the junctions nothing has touched since birth.
5. **The flow that drives remodeling is not a circulation.** The solve leaves out the capillary bed
   (80% of vessels, 97% of anastomoses). A uniform leak carries 71.5% / 84.5% of the arterial
   inflow, and the solve's thin, hold or thicken verdicts agree with those of the complete,
   mass-conserving graph on 48% / 45% of segments.
6. **The third dimension is governed by artefacts.** A speed clamp applied in ellipsoid-scaled
   coordinates limits vertical speed to 0.018 units/day against 0.36 in-plane. Of 433 diving paths
   27 reached their plane; the deep capillary bed hangs from 40 / 26 connectors and the intermediate
   plexus holds 2 capillary particles.
7. **The layout is wrong at step 0.** Six equal, evenly spaced roots alternate artery and vein, and
   a first-order vein, 113-127 um wide, is launched at the fovea.
8. **The objective is saturated and blind.** Scored leave-one-out, a real eye gets 26.4 +/- 20.2 on
   the 19 image-based terms; the spec seed gets 31.9. A wide trunk drawn through the fovea of a real
   mask costs 1.4 points and a looping trunk 4.4, against a real-eye spread of 18.

### 2.3 Why tuning could not fix it

- **The defects are coupled through one force field.** Removing the demand pull straightens the
  trunks and stalls colonization. Stiffer vessel walls cut same-type crossings 2.5-5 times and raise
  sharp corners 4.5 times. Each visible defect is the price of suppressing another.
- **The optimizer was blind where it mattered.** The 33 terms are low-order marginals with about 5.5
  effective dimensions among the 19 HRF ones; none encodes topology or anatomy. Once the model
  scored inside the real-eye distribution, differences of a few points between candidates were far
  below the between-eye spread, and for several terms the seed-to-seed spread exceeds the scale that
  defines a point (up to 3 times). The project's own roadmap records the effect: an eight-seed mean
  moved from 29.9 to 45.0 when the particle pool went from 500 to 501.
- **Several targets were met for the wrong reason.** Junction spacing is met by crossings, perfusion
  by capillary sprouts the model itself says do not perfuse, tortuosity by digitization bias, the
  junction exponent by untouched junctions, the capillary statistics by a bed that is 40-43%
  dead-end sprouts. Tuning toward these targets rewarded the defects.
- **The calibration is wrapped around bugs.** Correcting the speed clamp alone raises the
  superficial vessel length at step 150 by 19-38%, and a 3% change of the caliber floor moves the
  spec seed's score from 47.8 to 93.7. Line-level fixes therefore cannot ship one at a time without
  re-running the whole calibration.

Verification attached one caution. That tuning cannot salvage the growth core is a reasoned
judgement, supported by 150-step probes and by the project's history; it is not a demonstrated
result. Looping, same-type crossing and scheduled branching follow from force-steered tips. The disc
layout, caliber assignment, the floor-caliber class, the anisotropic clamp and the direction of the
containment force could each be fixed in place.

### 2.4 Where verification corrected the first diagnosis

- **Momentum is not the cause of loops and crossings.** The first reading blamed inertia. With the
  second-order update replaced by first-order heading relaxation at constant speed and the forces
  unchanged (four seeds, 150 steps), same-type crossings per 100 units did not fall: 39 in the
  baseline, 47 and 152 with relaxation factors 0.3 and 1.0. Root arcades wound more over the same
  arc length (a median of 52 degrees in the baseline against 91), and only the excursions outside
  the field went away (15% against 2%). The cause is the guidance field: a tips-only pull of fixed
  magnitude that matches or exceeds the peak repulsion of one vessel. Changing the integrator and
  keeping that pull would reproduce the loops.
- **The loops are made at the rim.** Of the 17 arcade-class paths that reverse heading, 13 first do
  so within 0.2 units of the rim or beyond it, and 36-37% of arcade-path length is laid after the
  path first reached the rim. Nothing ends or releases an arcade at the field edge, where in a real
  fundus vessels simply leave the image.
- **Contrasts shrink when both sides are traced the same way.** Several headline numbers set the
  simulation's exact tree against real trees traced from images. Traced through the same image
  pipeline, the simulation reads closer to the real eyes:

  | Statistic | Simulation, exact tree | Simulation, same pipeline | Real eyes |
  |---|---|---|---|
  | U-turn vessels per eye, HRF-sized window | 5.5 | 2.0 | 0.8 |
  | Rank correlation of branch caliber with territory | 0.07-0.10 | 0.39 | 0.46 |
  | Wide vessel per side branch (mm) | 2.2-2.4 | 1.46 | 1.13 |
  | Side-branch length (mm) | 3.2-3.5 | 1.81 | 1.02 |

  This does not rescue the model: image tracing cannot follow a vessel through the simulation's
  same-type crossings, and the exact numbers are true of the simulation. It does mean that the size
  of each contrast depends on method, and that the looping lies mostly outside an HRF-sized window.
- **The dots and dashes are drawn, not grown.** The particle graph is connected. The fragments come
  from vessels parked at the remodeler's caliber floor (0.001 units, 0.2558 px), 2.3% above the
  rasterizer's 0.25 px visibility cut-off: dropping the sub-half-pixel segments turns 753 components
  into 5. The first count of 1,566 of 1,574 fragments belongs to the whole sub-half-pixel class; 79%
  / 85% are floor-class only.
- **Divers are killed by their own dive column, and sharp corners are not force balance.** Stalled
  divers are 147 of 151 early arteriole-tip deaths, as claimed, but most of the fatal repulsion (1.4
  of 2.4) comes from the vertical connector stack of the tip's own lineage, not from the plexus it
  left (0.3). About 90% of slow segments are tips moving vertically at the limit of the anisotropic
  clamp; decoupling the clamp cut slow steps 6-12 times.
- **Smaller corrections.** Capillary sprouts capture 84-87% of hypoxic sites, not 90%. The deep
  bed's net throughput is 0.16% / 0.13% of arterial inflow, not about 1%. Taper accounts for about
  38% of an arcade's caliber loss, not 47-79%. The 28% scale error is major, not critical.
  Vivarium's keyed randomness is in active use, and most of the 130 ms per-step floor is the model's
  own 42 modifier calls.
- **Two proposed remedies were shown to be unsafe.** Putting the capillary bed into the shipped flow
  solve as it stands prunes 4,152 particles in one pass and takes the raster from 1,574 to 20,294
  components. And the constructive sketch that passes every anatomy check (section 3.5) does so
  largely because the checks are built into it.

### 2.5 The measurements that carry the argument

| Measurement | Simulation (seed 123456 / seed 11) | Real eyes |
|---|---|---|
| Root trunks turning through more than 180 degrees | 11 of 12 (6 beyond 270) | no vessel exceeds 233 degrees |
| Same-type crossings per eye | 194 / 148 | none |
| Crossings against true bifurcations, superficial arteriole class | 439 / 338 against 361 / 300 | |
| Connected components of the fundus raster | 753 / 591 | 119.9 +/- 60.3 (range 14-243) |
| Skeleton loops per 1,000 skeleton px | 7.9 / 7.4 | 3.4 +/- 0.9 |
| Distance from the fovea to the nearest vessel of at least 110 um | 1.55 / 1.84 mm | 3.04 +/- 0.54 mm |
| Next vessel along a ring around the disc is of the other type | 0.47-0.55 | 0.73, 0.67, 0.63, 0.61 at 1.8, 3, 4, 5 mm |
| Paired perfusion, as scored and by the model's own rule | 0.986 / 0.956 and 0.795 / 0.699 | |
| Capillary bed that is dead-end sprouts | 40% / 43% | |
| Score on the 19 image-based terms | 31.9 / 64.7 | 26.4 +/- 20.2 leave-one-out |
| Sum of squared z over eight structural statistics | 472-687 | mean 9.8, maximum 16.7 |

## 3. Findings by dimension

Each part gives the findings that matter most as what is wrong, the evidence and the consequence,
then the points added by verification. Section 4 lists all 107 findings.

### 3.1 Growth core (`components/particles.py`)

Twenty findings: 15 confirmed, 5 partially confirmed; after verification 2 critical, 8 major, 10
minor. The representation is sound; what fails is the growth rule itself.

**growth-core-02 (critical). Branching runs on a clock, not on demand.**
- *What is wrong.* `PathSplitter` fires every 18 steps for all tips at once. Whether a tip splits is
  a coin whose only input is caliber, and the side is random. Nothing in the split path reads the
  demand field, the field boundary or the fovea.
- *Evidence.* All 418 / 337 branch points that survive in the full runs were created on the clock.
  In short runs the new branch went to the side with more unserved tissue in 54% of decided cases
  for side branches and 57% for the minor daughters of a split, a coin flip. Vessels wider than 4 px
  carry one true branch point per 157 / 143 px of centreline, yet the scored junction spacing reads
  22.3 / 20.7 px against a real 20.7 +/- 2.0: redrawn with only their own daughters the wide vessels
  read 68.6 / 88.2 px, and 71% / 80% of the junction clusters the term counts disappear, because
  they are crossings by unrelated vessels.
- *Consequence.* A branch is as likely to be thrown into served tissue or out of the field as toward
  unserved tissue, and the calibration counted crossings as branching.

**growth-core-05 (critical). The speed clamp is anisotropic by accident.**
- *What is wrong.* The containment ellipsoid's semi-axes (2, 2, 0.1) are used as a velocity scale.
  The clamp acts on the scaled velocity while forces enter unscaled, so the vertical limit is 0.018
  units/day against 0.36 in-plane, on a shared budget.
- *Evidence.* 433 diving paths leave a trail in the two runs; 27 (6%) came within tolerance of their
  target plane. The trails are 32% / 26% of all arteriole-class particles. Of the deep bed's 26,959
  / 25,787 capillary particles, 96.9% / 99.8% hang from ten wall particles. With an isotropic clamp,
  over 150 steps, force-threshold extinctions fall from 37 / 16 to 0 / 0 and deep capillary
  particles rise from 28 / 295 to 2,347 / 4,421. Nearly every extinction in transit (46 of 48) is on
  a path born from a split made in mid-dive.
- *Consequence.* The deep plexus is a handful of sprout cascades, any vertical force stalls a tip in
  the plane (the source of most sharp corners), and the shipped calibration is fitted around the
  bug.

**growth-core-01 (major, first rated critical; partially confirmed). Tips are inertial point masses
under a speed clamp.**
- *What is wrong.* A tip carries momentum and is steered by a pull of fixed magnitude. One vessel's
  repulsion barrier (0.025-0.037 per unit mass) is below the tip's kinetic energy at the clamp
  (0.065), and the pull matches or exceeds its peak push (0.33-0.50).
- *Evidence.* Root arcades have a path length over end-to-end distance of 1.94 / 2.22 at the median
  and up to 3.5. 23% / 26% of superficial arteriole-class particles lie outside the field in plan
  view.
- *Corrected diagnosis and consequence.* Momentum explains the overshoot and the excursions outside
  the field, not the loops or the same-type crossings (section 2.4). First-order tip advance alone
  would not fix the pictures; intersection constraints and a different guidance rule have to do that
  work.

**growth-core-04 and 03 (major, first rated critical). Paths end on a force threshold, and Murray's
law holds only at birth.**
- *What is wrong.* A tip wider than 0.004 can end only when the summed force on it exceeds 2.0, a
  sum that depends on how densely the surrounding vessels were sampled. Radii follow Murray's law at
  a split; a per-step taper, the splitter's floor and the remodeler's clamps then overwrite them.
- *Evidence.* The last surviving particles of the root arcades were frozen at steps 218-516, and 99%
  of the surviving arteriole-class length was laid by step 452 / 466. Of 361 / 300 superficial
  junctions the summed cube of the child radii is within 10% of the parent's at 47% / 55%. The
  comparison figure prints a median exponent of 3.00 from 202 fitted junctions; 51% / 60% of those
  are exactly 3, and the estimator leaves out the junctions that violate the law.
- *Consequence.* For the last 30% of the run nothing arteriolar grows, so the 800-step output is a
  snapshot of a tree that has stopped; and the published exponent certifies the split rule, not the
  network.

Added by verification: loops and same-type crossings survive the removal of momentum (major); the
splitter splits tips in mid-dive (major); position updates are explicit Euler, so with the foveal
spring of 30 one bounce multiplies kinetic energy by 2.3 and the exclusion kills tips instead of
deflecting them (minor); the shipped calibration is tuned around the clamp bug (minor).

### 3.2 Fields and forces (`components/boundaries.py`)

Twenty findings: 14 confirmed, 6 partially confirmed; after verification 3 critical, 11 major, 6
minor. The ingredients are sound; how they act is structural, not a matter of tuning.

**fields-forces-04 (critical). Demand recruits the nearest tip, not the nearest node.**
- *What is wrong.* The hypoxia field looks up the nearest active tip. A demand site beside an
  existing vessel cannot make that vessel sprout, so branching is left to the clock, which does not
  know where tissue is unserved.
- *Evidence.* At step 150 a visible hypoxic site is a median 0.19 (artery) and 0.20 (vein) units
  from the nearest frozen node of its tree, but 0.39 and 0.52, respectively, from the nearest thin
  arteriole tip. At the end of the two runs 160 and 296 of 1,247 sites lack arterial supply and 100
  and 90 lack drainage, a median 0.18-0.23 from the nearest node of the missing tree, with no
  arteriole-class tip alive. A 60-line textbook colonization rule on the model's own disc, roots,
  fovea and lattice reaches 99.5% paired perfusion in 0.1-0.2 s with no same-type crossing.
- *Consequence.* Unserved tissue next to a vessel waits for a distant tip and, at the end of the
  run, for nobody.

**fields-forces-05 (critical). Perfusion is judged by two incompatible rules.**
- *What is wrong.* The growth model excludes capillary sprouts from serving a coarse demand site.
  The scored perfusion, the largest one-sided term of the objective, counts every frozen particle of
  a tree.
- *Evidence.* Paired perfusion as scored is 0.986 / 0.956; counting the arteriole class only it is
  0.795 / 0.699. With the arteriole-class value the perfusion term alone would go from 0.0 and 1.4
  points to 86 and 197, against a total score of about 48. Three rules prevent a restart: the count
  of live tips includes capillary tips, the wave judges service by any vessel, and demand recruits
  tips only.
- *Consequence.* The objective cannot see the arteriole trees, and they stop growing with a fifth to
  a third of the tissue unserved by the model's own rule.

**fields-forces-08 (critical). The arcade template is radial and the root layout hexagonal.**
- *What is wrong.* Arcade guidance pushes every wide tip straight away from the disc with a constant
  0.2. Its field lines are rays, so it cannot make a trunk arch around the macula. Six roots leave
  at multiples of 60 degrees, and root 3, a vein of the widest class, leaves along the disc-fovea
  axis.
- *Evidence.* That trunk passes 1.55 mm (7.1 px wide) and 1.84 mm (6.3 px) from the foveal centre.
  In real eyes 0.5% of the wide skeleton in a ring 1.0-2.5 mm from the disc lies within 20 degrees
  of the disc-fovea axis (none in 10 eyes); in the simulation 12.7% and 14.4% does.
- *Consequence.* A first-order vein runs through the papillomacular sector that real eyes keep free
  of large vessels, and no magnitude of the push changes the template's shape.

**fields-forces-06, 03 and 09 (major). Repulsion, steering and containment are soft forces.**
- *What is wrong.* Each frozen particle pushes a tip with a soft-core spring, so the strength of a
  vessel wall is proportional to how densely it was sampled, that is, to how slowly it was laid. The
  containment force acts along the normal of an ellipsoid with semi-axes (2, 2, 0.1), which at the
  superficial plane is 99% vertical.
- *Evidence.* The peak push of one straight same-type vessel is 0.33, 0.75 and 2.39 at particle
  spacings of 0.036, 0.016 and 0.005; all 16 head-on test cases cross. At the speed cap the hypoxia
  pull cannot turn a tip tighter than 0.37 units (0.24 with the arcade push), so a site 0.2-0.6
  units to the side is orbited, not reached; that limit describes arcade-class tips, while thin tips
  run slower and turn within 0.12-0.17. At the rim the containment pushes a superficial tip 0.029
  inward and 0.229 downward.
- *Consequence.* A stalled tip leaves a wall strong enough to kill, a cruising tip leaves one that
  can be walked through, the rim does not hold vessels in, and the same force is the model's only
  death signal.

Added by verification: nothing lets an arcade out at the field edge, so arcades that reach the rim
are steered back in, and that is where the trunk loops are made (major); the lethal repulsor for a
diver is the dive's own vertical stack (major); capillaries sprout from any frozen vessel of the
layer, arcades included (minor); the demand field counts the vertical connector stubs as perfusing
arterioles (minor).

### 3.3 Flow remodeling and plexus layers (`components/flow.py`, `components/plexus.py`)

Seventeen findings: 10 confirmed, 7 partially confirmed; after verification 2 critical, 9 major, 6
minor. The linear algebra is right; the problem being solved, and what is done with the answer, are
not.

**flow_plexus-01 (critical). The solve models a leaky arteriole tree, not the network.**
- *What is wrong.* The resistor graph holds only vessels of radius 0.001 or more. The whole
  capillary bed is replaced by a per-node conductance to a fixed-pressure tissue node, so the solve
  is two nearly independent leaky cables joined by a few bridges.
- *Evidence.* 12,924 / 10,603 of 63,871 / 60,597 frozen particles and 152 / 101 of 4,814 / 4,034
  anastomoses are in the solve. Venous outflow exceeds arterial inflow by 51% / 78%, and shear spans
  10-19 decades between its 5th and 95th percentiles. Against the complete graph, which conserves
  mass, the thin, hold or thicken verdicts agree on 48% / 45% of segments.
- *Consequence.* Where a vessel sits relative to a shunt, not what it supplies, decides whether it
  is thinned. Putting the bed into the solve is not a one-line fix: the capillary class exists only
  as "radius below 0.001", and the adaptation clip would raise every capillary to the floor.

**flow_plexus-04 (critical; partially confirmed). The adaptation floor sits on the rasterizer's
visibility threshold.**
- *What is wrong.* Shear adaptation grinds low-shear vessels down to 0.001 units, which is 0.2558
  px: 2.3% above the 0.25 px below which the rasterizer draws nothing. Such a vessel is drawn only
  where its centreline passes within 0.244 px of a pixel centre.
- *Evidence.* The whole-field superficial raster has 1,574 / 1,537 connected components against a
  mean of 119.9 for real masks binarized by the same code; drawing only vessels of at least half a
  pixel in radius leaves 8 / 5. With the floor class moved to 0.00099 the spec seed scores 47.8; at
  0.00097 it scores 93.7, through the macular clear radius (0.73 to 1.15 mm, 4.3 to 42.5 points).
  Drawn as solid 1-px lines the same vessels score 51.0.
- *Consequence.* The fragmentation in the published figures is a drawing artefact of a caliber
  clamp, the score sits 2.3% away from a cliff, and the objective cannot tell dots from lines.

**flow_plexus-02, 03, 05 and 06 (major). What is done with the answer.**
- *What is wrong.* Caliber adaptation is the wall-shear term of a vessel-adaptation model without
  the terms that make that model stable; a floor, a cap and a deadband contain it. Pruning removes
  one terminal particle per dead end every 25 steps.
- *Evidence.* Of the adaptable segments 45.3% / 40.6% are pinned at a clip and 5.0% / 7.6% are free
  to move. 81.3% / 88.4% of terminals fall below the pruning threshold whatever they serve, while a
  growing tip lays 12.5 particles per pruning pass. In the complete graph the 152 / 101
  arteriole-to-venule shunts, 3.2% / 2.5% of the bridges, carry 72.1% / 66.8% of the net
  artery-to-vein flow.
- *Consequence.* Calibers do not track load, pruning cannot remove a loop or a redundant segment,
  and short circuits that a healthy retina does not have dominate the circulation.

**flow_plexus-07 to 10 (major). The plexus layers are labels more than places.**
- *What is wrong.* A layer is a label written when a dive is decided, not a place a vessel has
  reached, and nothing spaces or pairs the connectors between the planes.
- *Evidence.* The deep capillary bed, 41-42% of all frozen particles, hangs from 40 / 26 connectors,
  two of which carry 66% / 98% of it; its net throughput is 0.16% / 0.13% of arterial inflow. In
  instrumented runs 10 of 35 resolved dive lineages delivered a capillary to a deeper plane. The
  intermediate plexus holds 2 capillaries, and 24% / 16% of arteriole-class particles carry a deeper
  label while lying above z = 0.02. Two causes separate cleanly: the demand lattice at z = 0 pulls
  the superficial sheet off its plane, and the vertical part of the three-dimensional repulsion
  lifts divers.
- *Consequence.* The fundus raster, selected by label, drops 11% / 8% of the arteriole-class
  centreline, and no plexus below the superficial one is a perfused network.

Added by verification: the minimal fix for finding 01 destroys the capillary class (major); artery
and vein identity is an inherited label, not a hydraulic side, so that in a mass-conserving solve
most "arterial" capillaries sit at venous pressure and over a third of bridges flow backwards
(major); adaptation has no notion of a growing vessel, so calibers are judged while the vessel is
still growing (major); the leak is normalised by a statistic the remodeler itself moves, so the
boundary condition drifts about threefold within a run (minor).

### 3.4 Measurement and calibration (`vnv/`)

Twenty findings: 16 confirmed, 4 partially confirmed; after verification 2 critical, 12 major, 5
minor and one nit. The pipeline is numerically sound; what it measures is not what the eye judges.

**measurement-1 (critical). The objective is saturated.**
- *What is wrong.* The score sums squared deviations from the mean of 15 eyes in units of their
  spread, so a real eye left out of the targets itself scores well above zero.
- *Evidence.* Scored leave-one-out, real eyes read 26.4 +/- 20.2 on the 19 image-based terms (range
  2.4-80.9). The spec seed reads 31.9, and three real eyes score worse; seed 11 reads 64.7. The
  totals are 47.83 and 71.11.
- *Consequence.* A total near 48 means "indistinguishable from a real eye under these statistics",
  not "near a retina". Differences of a few points between candidates, which is what the tuning
  acted on, are far below the between-eye spread.

**measurement-2 (critical). The defects the eye sees barely move the objective.**
- *What is wrong.* The 33 terms are densities, caliber and branch-length histograms, and alignment
  to an estimated disc. None encodes tree topology or anatomy.
- *Evidence.* Injected alone into all 15 real masks, a trunk through the fovea costs 1.4 points and
  a trunk that leaves the disc, loops and returns 4.4, against a real-eye spread of 18. In the
  simulated camera field there are 39 and 35 same-tree crossings, 19 and 20 visible artery-to-vein
  joins and 21-41 single-tree cycles (real eyes: 0-6); no term counts any of them. Gross disruption
  is seen: two looping trunks cost 20.4 and a tile-shuffled retina scores 122.6.
- *Consequence.* The properties for which the pictures are rejected lie outside what the objective
  can measure.

**measurement-3 (major; partially confirmed). Statistics that do separate the two sources.**
- *What is wrong.* Nothing in the objective measures topology or layout. Statistics that do were
  prototyped during the review.
- *Evidence.* Six statistics, computed by one code path on masks and rasters, separate all four
  simulated rasters (two seeds at two scales) from all 15 real eyes with no overlap:

  | Statistic | Real eyes | Simulation |
  |---|---|---|
  | Single-tree cycles per junction | 0.010 +/- 0.011 | 0.184-0.219 |
  | Terminal-branch share | 0.445 +/- 0.018 | 0.218-0.293 |
  | Void heterogeneity | 2.805 +/- 0.129 | 3.61-3.84 |
  | Fovea to nearest wide vessel (disc-fovea distances) | 0.402 +/- 0.075 | 0.134-0.212 |
  | Correlation with the real layout template | 0.724 +/- 0.115 | 0.107-0.310 |
  | Turning of wide vessels per 30 px | 11.76 +/- 1.76 | 5.56-6.57 |

- *Corrected diagnosis.* Two further candidates do not hold up: the bridged-fragment count measures
  the rasterizer's sub-pixel rule, and the take-off-angle gap vanishes when every branch at a
  junction must be at least 15 px long. All effect sizes rest on two seeds and a selection made
  after the fact.
- *Consequence.* An objective built on these would see the defects. Note the last row: within the
  camera field the model's wide vessels are now too straight.

**measurement-4 and 5 (major; 4 first rated critical). Scale and field of view.**
- *What is wrong.* The harness takes HRF for a 45-degree field, and reads the simulation over a
  field of view that is not the camera's.
- *Evidence.* The disc-fovea distance is 206.9 +/- 15.6 px in the real images and 268.5 px in the
  simulation. HRF is a 60-degree, roughly 18.5-mm field at about 23 um per working pixel, not 45
  degrees at 17.6 um. At a consistent scale the 14 fundus terms move from 23.1 to 62.7 on the spec
  seed and from 27.4 to 36.3 on seed 11, both still inside the real-eye range (maximum 67.1). Ten of
  the 14 fundus terms read the whole simulated field, 4 a window and none the camera's footprint.
- *Consequence.* Calibers, spacings and reach were tuned about 28% off, and the fundus and OCTA
  halves of the objective disagree about the unit.

**measurement-6 to 13 (major and minor). Terms that measure something other than their name.**
Branch tortuosity is chain-code bias: a perfectly straight vessel reads 1.000, 1.057, 1.082, 1.074
and 1.000 at 0, 10, 22.5, 30 and 45 degrees to the pixel grid, 1.055 on average, against a target of
1.079 (06). Fractal dimension is skeleton density restated (r = 0.99) and reads random sticks on
target (07). The OCTA capillary block is met by random straight chords, which score 2.4-3.5 on its
six superficial terms against the model's 1.88 and 1.46 (08). The artery-vein crossing target reads
the labelled disc blob, not crossings (09); the macular clear radius is the largest void near the
image centre and, in the simulation, is not read at the fovea (10); arcade alignment is blind to
direction, so a hairpin is as aligned as an outgoing arcade (11); perfusion is proximity to
capillary labels (12); the bifurcation angle reads the splitter's own Murray rule back (13).

**measurement-14, 16 and 17 (major). Thresholds and statistical practice.** A 2.4% reduction of
every caliber removes the class sitting at the remodeler floor and takes the spec seed from 47.8 to
96.5. The 19 terms have a participation ratio of 5.49. For artery length share the seed-to-seed
spread is 0.040 against a scale of 0.0134. The optimizer accepts any strictly lower total from a
single evaluation. All 15 eyes serve both as targets and as the visual comparison, and seed 909 is
in both the calibration and the "held-out" set. Single-seed score differences were therefore mostly
noise, and no data were left to say whether the fit generalises.

Added by verification: the label that inflates the crossing target also inflates the artery
thick-share and caliber-ratio targets, and the twenty-fourth pass re-tuned the model to them,
changing `artery_caliber_ratio` from 0.67 to 0.8 (major); the dots and dashes are drawn by the V&V
rasterizer, and the headline density match depends on that half-drawn class (major); box counting
depends on where the image sits on the box grid, and the two sources sit differently (minor); the
harness already computes image-side coverage statistics that expose the supply deficit and does not
score them (minor); the clipped mean of branch tortuosity hides a tail of hairpin branches that real
eyes lack (minor).

### 3.5 Realism of the generated vasculature

Fourteen findings: 10 confirmed, 4 partially confirmed; after verification 5 critical and 9 major.
This dimension measured the output against anatomy, with the same measurements applied to the real
eyes.

**realism-01 (critical). Trunks loop, double back and wander.**
- *What is wrong.* No rule ends an arteriole or venule tip when its surroundings are served, so a
  trunk keeps travelling toward whatever tissue is still unserved.
- *Evidence.* Of the 12 root trunks 11 turn through more than 180 degrees, 6 through more than 270
  and 3 through more than 360; they end at steps 217-515 after 8.5-28 mm. 18-25% of the simulated
  vessel length lies on a path from the disc more than twice the straight-line distance, against
  3-7% in real eyes. Trunk steering is 57% demand pull, 30% guidance, 9% frozen repulsion and 3%
  containment.
- *Corrected diagnosis.* The looping is mostly a whole-field defect, at and beyond the rim. Inside
  an HRF-sized window, traced the same way as the real eyes, the simulation shows 2 U-turn vessels
  per eye against 0.8.
- *Consequence.* The largest vessels of the picture have a shape no retinal vessel has.

**realism-02 (critical). Vessels of one type cross each other.**
- *What is wrong.* Same-type avoidance is a soft barrier of 0.024-0.048 per unit mass against a tip
  kinetic energy of 0.065.
- *Evidence.* 439 and 338 crossings per eye, of which 194 (100 artery over artery, 94 vein over
  vein) and 148 are same-type: 23.0 and 19.6 per 100 mm. With the demand pull acting, a tip crosses
  a vessel in 24 of 24 test cases. Skeletons of each simulated tree close 23-41 loops against a real
  median of 5 (artery) and 2 (vein).
- *Corrected diagnosis.* The repulsion is three-dimensional, so a tip can also pass over a vessel:
  in 40-43% of same-type crossings the two vessels are more than 45 um apart vertically. Artery-vein
  crossings, 59-75 in the window, are at the top of the real range, not clearly above it.
- *Consequence.* A tree does not partition its territory, which is the first thing a viewer of an
  artery and vein rendering sees.

**realism-03 and 07 (critical and major). The layout is wrong at step 0, and the two trees are not
organized relative to each other.**
- *What is wrong.* Roots are placed at equal angles with alternating type, and both trees then grow
  by one rule set on one demand lattice.
- *Evidence.* In real eyes 23.6 vessels cross a ring 1.8 mm from the disc centre; 77% of the summed
  cube of their calibers lies within 45 degrees of the vertical poles and 2.7% within 30 degrees of
  the disc-fovea axis, where the widest vessel is 55 um; each major vessel has a major vessel of the
  other type 13 degrees away. In the simulation 21.6% and 18.6% of the caliber cubed points toward
  the fovea, the widest vessel there is 129 and 121 um, and the nearest major vessel of the other
  type is 34 and 45 degrees away. Along rings around the disc the next vessel is of the other type
  with probability 0.73, 0.67, 0.63 and 0.61 at 1.8, 3, 4 and 5 mm in real eyes and 0.47-0.55 in the
  simulation, which is random order.
- *Consequence.* No arcade pairs, no arch around the macula, no interdigitating arterioles and
  venules, and a first-order vein where the real retina has its smallest vessels. No later rule
  repairs an initial condition of six symmetric spokes.

**realism-13 and 14 (critical). The objective cannot see the anatomy; the verdict.**
- *What is wrong.* None of the 33 terms counts same-type crossings, loops, turning, endings,
  pairing, alternation, disc layout or caliber against territory.
- *Evidence.* A 191-line constructive sketch (demand-terminated growth, a hard intersection test,
  template roots, Murray radii) has, across four seeds, no same-type crossing, no vessel beyond 180
  degrees, a pairing gap of 4-10 degrees, alternation of 0.62-0.91, a caliber-to-territory rank
  correlation of 0.88-0.90 and 6-9 raster pieces. On the 22 fundus terms it scores 53-60; the
  model's two seeds score 32.1 and 66.5.
- *Corrected diagnosis.* The objective ranks the looping model's fit seed 21-28 points ahead of a
  crossing-free tree, which makes the point more strongly than "cannot tell them apart". The sketch
  passes the anatomy checks largely because they are built into it, and it has unrealistic features
  of its own (uniform twig combs, branch angles near 90 degrees, 186-233 artery-vein crossings per
  eye). It shows that the constructive recipe is feasible and fast, not that it yields a realistic
  fundus.
- *Consequence.* The recommendation was to keep the framework, the particle table, typed trees,
  layers, the Poiseuille solver and the harness; to replace tip steering, scheduled splitting,
  force-threshold extinction and birth-time calibers with demand-terminated constructive growth
  under hard geometric tests, an anatomical disc and macula template and calibers computed from the
  tissue served; and to add the anatomy statistics as pass or fail gates before any further
  calibration.

Also in this dimension: at the 146 junctions with a parent of 54 um or more the minor daughter is
0.495-0.567 of the parent whatever it feeds (04); tissue more than 500 um from a visible vessel is
7-21 times the real share (05); of 391 and 331 superficial vessels 21% and 26% end blind and 31% and
25% end fused onto the other tree (06); capillary beds are straight chords with a median length of
0.24 mm, half of them dead ends (09); 171 and 155 mm of superficial arteriole-class length lie
outside the tissue (12).

Added by verification, all major: the scored perfusion and arterial supply count capillary sprouts,
and by the growth model's own rule a fifth to a third of the tissue is left unserved while arteriole
growth cannot restart; in-plane stalls and most sharp corners come from the anisotropic speed limit;
capillary sprout tips win most of the coarse hypoxia recruitments meant for arteriole and venule
tips; the containment force points almost vertically at the plexus planes and starts 0.75 mm inside
the rim; a quarter of the superficial arteriole-class length lies more than 90 um off its plane, so
same-type avoidance can also be passed vertically.

### 3.6 Engineering health

Sixteen findings: 10 confirmed, 6 partially confirmed; after verification 1 critical, 6 major, 9
minor. The suite passes (132 tests in 504 s), lint is clean and the simulation is reproducible; the
engineering protected the wrong things.

**eng-health-03 (critical). Neither the score nor any test sees topology.**
- *What is wrong.* The objective has no term for connectivity, free ends, loops or hierarchy, and no
  test asserts that the network is connected or tree-like; one test asserts that cycles exist.
- *Evidence.* Under the harness's own raster the fundus window has 753 / 591 connected components
  against 119.9 +/- 60.3 in real eyes (z = +10.5 / +7.8), 7.9 / 7.4 skeleton loops per 1,000
  skeleton px against 3.4 +/- 0.9, and 48.9 / 44.9 free ends against 26.3 +/- 6.3. Adding only the
  component and loop terms as squared z would add about 133 points to the spec seed's 47.8. The
  particle graph is 6 rooted trees with no orphan.
- *Consequence.* One graph-invariant test would have separated "broken vessels" from "sub-pixel
  calibers rendered as specks" twenty rounds earlier, and would have exposed the loops in the
  arteriole-level graph (105 / 68 cycles).

**eng-health-01 (major). The documented way to run the model cannot start.**
- *What is wrong.* The visualizer reads `cylinder_exclusion.height`, a key removed from the spec in
  a later commit, and guards the read with `except AttributeError`; a missing configuration key
  raises a `KeyError` subclass. On the same path, the end-of-run wait returns only when
  `SDL_VIDEODRIVER` is exactly `dummy`, and closing the window shuts pygame down while later steps
  still use it.
- *Evidence.* `simulate run` on the shipped spec exits 1 in setup. Without a display the 80 steps of
  a demo spec finish in about 4 s and the process then blocks until it is signalled. CI was green on
  the reviewed commit.
- *Consequence.* The model ran only through a bespoke loader that skips the visualizer, and nothing
  guarded the entry point.

**eng-health-02 and 04 (major). The spec does not define the validated model, and the tests do not
exercise it.**
- *What is wrong.* The step count that defines the validated state lives outside the spec, and the
  tests build configurations other than the shipped one.
- *Evidence.* The spec spans 4,860 steps; every published number is the state at step 800, set by
  defaults and literals in seven places outside the spec. At step 800 the arteriole and venule tree
  has stopped, but 35-38% of capillary particles are under 2.5 days old. No test loads
  `model_spec.yaml` or touches the path that produced every published number, and all 15 simulation
  fixtures differ from the shipped spec in their core settings. Nineteen tests of 10 s or more take
  87% of the run time.
- *Consequence.* "The shipped model" was the spec plus a stop rule recorded elsewhere, and a green
  suite said nothing about it.

**eng-health-08, 10 and 11 (major). Configuration, export and the framework.**
- *What is wrong.* Rejected mechanisms stay behind default-off switches, the only observer predates
  every feature of the last 24 rounds, and a table of persistent simulants does not fit a graph that
  grows and is pruned.
- *Evidence.* 162 knobs; of the 134 belonging to loaded components 27 are inert in the shipped
  model, 13 of them in nine mechanisms the roadmap records as rejected. The only observer writes six
  columns of every table row into the working directory; calibers, types, layers and anastomoses
  never leave memory, and the downstream 3D volume exists only in a notebook written for the 2025
  output. Vivarium cannot remove simulants, so vessels live in recycled slots, the origin of the
  chord bug class. About 130 ms per step is size-independent overhead, 40% of an 800-step run of 257
  s.
- *Consequence.* The model existed only as legacy defaults plus 65 overrides, and its product could
  not be exported.

Added by verification: at the validated snapshot 40-43% of the capillary bed is dead-end sprouts
awaiting regression, and the on-target OCTA terms depend on them: with the dead ends removed the
capillary spacing is 25-60% wider and the density 13-21% lower than reported (major); the score sits
on a 2.3% knife-edge between the remodeler's caliber floor and the raster's visibility cut-off
(major); seed 909 is in both the calibration set and the "held-out" set (minor); the shipped disc
repulsion has an inverted force profile and no test (minor); the contact sheet compares simulation
and real masks at mismatched magnification, 0.41 against 0.61 screen pixels per raster pixel,
through nearest-neighbour decimation (minor).

## 4. All findings

Severity is the rating after verification; where the first review rated the finding differently,
that rating follows in parentheses. Paths that start with `components/`, `vnv/`,
`model_specifications/` or `tools/` are relative to `src/vivarium_eye_vessels/`; the others are
relative to the repository root. All paths and line numbers are those of commit 091564c; most of
these files are no longer in the repository.

| Id | Severity | Verdict | Finding | File and line |
|---|---|---|---|---|
| growth-core-01 | major (critical) | partial | Tips are inertial point masses under a speed clamp. That explains the overshoot and the 23-26% of superficial arteriole-class particles outside the field, not the loops or same-type crossings, which persist when momentum is removed | `components/particles.py:365` |
| growth-core-02 | critical | confirmed | Branching fires on a global 18-step clock with a caliber-only coin and a random side; it never looks at demand, and the junction-spacing target is met by crossings | `components/particles.py:713` |
| growth-core-03 | major (critical) | partial | Calibers obey Murray's law only at the instant of a split; taper, floor and remodeler clamps then decide them, and the reported exponent of 3.00 is a survivorship artefact | `components/particles.py:504` |
| growth-core-04 | major (critical) | confirmed | Paths end when a summed force exceeds 2.0: every root arcade is dead by step 515 and arteriolar growth stops near step 560-580 (dead arcades are pruned back to their last junction) | `components/particles.py:567` |
| growth-core-05 | critical | confirmed | The speed clamp works in ellipsoid-scaled coordinates: vertical motion is limited to 0.018 units/day and shares the in-plane budget, so diving tips stall and die and the deep plexus hangs from about ten wall particles | `components/particles.py:368` |
| growth-core-06 | major | confirmed | Dichotomous splits are handed: the continuing daughter always turns counter-clockwise and the minor daughter clockwise | `components/particles.py:1093` |
| growth-core-07 | minor (major) | confirmed | Clipping daughters to min_radius breaks Murray's law and the angle formula: splits near the floor double the cross-section and open at about 120 degrees | `components/particles.py:1035` |
| growth-core-08 | minor (major) | confirmed | depth counts minor turn-offs and max_depth = 4 caps them; the column also carries several unrelated meanings | `components/particles.py:785` |
| growth-core-09 | major | partial | Comb mode kinks the trunk about 16 degrees at every tooth, gives every tooth the same relative caliber, and its teeth grow into second trunks | `components/particles.py:1028` |
| growth-core-10 | major | confirmed | Roots are six evenly spaced, alternating spokes: one vein is launched straight at the fovea and artery and vein never run as a pair | `components/particles.py:266` |
| growth-core-11 | major | confirmed | Anastomosis lets arteriole tips fuse straight onto venules; those 152 / 101 shunts are the only artery-to-vein paths the flow solve sees, and capillary fusion yields a bed of three-particle darts | `components/particles.py:1336` |
| growth-core-12 | major | confirmed | The dots and dashes are vessels parked exactly at the remodeler floor (0.001 units = 0.26 px), which the raster's majority rule draws about 43% of the time | `model_specifications/model_spec.yaml:182` |
| growth-core-13 | minor | confirmed | PathFreezer builds its KD-tree from the table read before it freezes: every consumer sees the frozen network one freeze round late | `components/particles.py:432` |
| growth-core-14 | minor | confirmed | A split or path end on a freeze round freezes a second particle on top of the one just frozen: about 10% of frozen particles are zero-length duplicates | `components/particles.py:1109` |
| growth-core-15 | minor | confirmed | Wall re-sprouting is effectively dead: capillary tips mask the 'tree has no tips' test, and a re-sprout violates Murray's law by construction | `components/particles.py:762` |
| growth-core-16 | minor | confirmed | Every rate is per step, not per unit time or length: taper, branching, freezing and noise change meaning with tip speed and with the step size | `components/particles.py:356` |
| growth-core-17 | minor | confirmed | Random draws are keyed to recycled particle slots, so same-seed comparisons between configurations compare independent realizations; one key is reused | `components/particles.py:357` |
| growth-core-18 | minor | confirmed | Column semantics rest on sentinels and conventions: layer_id is a destination, path_id -1 means both free and ended, vessel class is inferred from radius with three cut-offs | `components/particles.py:13` |
| growth-core-19 | minor | partial | About an eighth of particles.py is dead in the shipped model (PathDLA, the crowding gate, the OU branch); roughly 110 more lines are dormant but reachable through the wave | `components/particles.py:1416` |
| growth-core-20 | minor | partial | The nine test files pin helper functions and legacy sub-models; none builds the shipped component set, and all 38 tests pass with the defects above present | `tests/test_murray_calibers.py:92` |
| fields-forces-01 | major (critical) | partial | Capillary sprouts capture the coarse hypoxia signal: 84-87% of visible hypoxic site-steps recruit a tip that is forbidden to serve them | `components/boundaries.py:598` |
| fields-forces-02 | major (critical) | confirmed | The developmental wave gates the hypoxia signal, not the growth: 62-64% of the fine superficial network is laid where no demand site is visible | `components/boundaries.py:1293` |
| fields-forces-03 | major (critical) | partial | Hypoxia steers by a bounded force on an inertial, speed-clamped particle: at the speed cap the turning radius (0.24-0.37 units) exceeds every length the fields enforce; trunk reversals happen mainly on arrival at the rim | `components/boundaries.py:545` |
| fields-forces-04 | critical | confirmed | Demand recruits the nearest tip, not the nearest node: no demand-driven branching, so unserved tissue beside a vessel waits for a distant tip and, at the end, for nobody | `components/boundaries.py:534` |
| fields-forces-05 | critical | confirmed | Perfusion is judged by two incompatible rules: the scored paired perfusion (0.96-0.99) counts capillary sprouts; by the model's own rule it is 0.70-0.80 and the arteriole tree is dead for the last 30% of the run | `vnv/metrics.py:439` |
| fields-forces-06 | major (critical) | confirmed | FrozenRepulsion is not an exclusion but a soft-core sum over frozen points whose strength depends on how slowly the wall was laid; a tip at cruise speed passes through a vessel of its own tree (89-109 same-type crossings among fundus-visible segments) | `components/boundaries.py:487` |
| fields-forces-07 | major | partial | Forces are isotropic but the speed cap is not (0.36 units/day in-plane, 0.018 in z): any vertical force stalls a tip, and stalled divers are 92-97% of early arteriole-tip deaths, killed mostly by their own dive column | `components/particles.py:368` |
| fields-forces-08 | critical | confirmed | The arcade template is radial and the root layout hexagonal: the widest vein is aimed at the fovea and runs through the papillomacular sector that real eyes keep free of large vessels | `components/boundaries.py:363` |
| fields-forces-09 | major | confirmed | EllipsoidContainment pushes superficial tips down, not in: 99% of its force is vertical at the rim, and 20% of the superficial arteriole length lies outside the field | `components/boundaries.py:187` |
| fields-forces-10 | major | confirmed | The capillary bed is straight chords: sprouts are fired at lattice sites with arteriole kinematics whose step, vertex spacing, turning radius and sensing lag are all at or above the mesh size | `components/boundaries.py:1153` |
| fields-forces-11 | major | confirmed | The capillary bed never settles: 40-43% of it is dead-end sprouts awaiting regression (57-59% in the deep plexus), and the OCTA targets are met on that snapshot | `components/boundaries.py:1129` |
| fields-forces-12 | major | confirmed | The intermediate capillary bed cannot exist: there a site is hypoxic only beyond 0.10 of a vessel but may sprout only from a wall within 0.05 | `components/boundaries.py:1116` |
| fields-forces-13 | major | partial | The wave's closed loop rarely closes: no hold and no re-sprout in the baseline runs, and a stall criterion blind to arterial deficits (it held for 13 steps on one fresh seed) | `components/boundaries.py:1331` |
| fields-forces-14 | minor | confirmed | The frozen-particle KD-tree is always one freeze round behind, and nothing refreshes it after extinction, pruning or regression | `components/particles.py:432` |
| fields-forces-15 | minor | confirmed | The force cache key (time, length, first id, last id) collides and ignores state changes within a step; the per-component read-and-query pattern costs about a quarter of the run time | `components/boundaries.py:89` |
| fields-forces-16 | minor | partial | Late-run hotspots: _hypoxic_sites is rebuilt about 1.45 times per step, capillary tips query neighbours at the arteriole reach, and regress() peels leaves in a Python loop | `components/boundaries.py:438` |
| fields-forces-17 | minor | confirmed | The foveal exclusion is a spring on active tips only: a tip at cruise speed penetrates 0.066 units, is killed there, and its frozen trail stays inside the zone | `components/boundaries.py:269` |
| fields-forces-18 | minor | partial | Dead and default-broken code: the disc repulsion is inverted and inert, every magnetic branch is wrong (one raises FloatingPointError), and several knobs are read but unused | `components/boundaries.py:315` |
| fields-forces-19 | minor | confirmed | The coarse demand lattice is a single unjittered sheet at z = 0 with a kill distance of 1.5 spacings; no demand field exists between its 0.68 mm scale and the capillary lattice | `components/boundaries.py:509` |
| fields-forces-20 | major | confirmed | The dots and dashes of the fundus raster are a drawing artefact of vessels parked at the remodeler's floor caliber (0.256 px), not broken vessels | `vnv/metrics.py:135` |
| flow_plexus-01 | critical | confirmed | The flow solve models a leaky arteriole tree, not the network: 80% of vessels and 97% of anastomoses are outside it and a uniform leak carries 72-85% of the arterial inflow | `components/flow.py:281` |
| flow_plexus-02 | major (critical) | confirmed | Shear-to-median caliber adaptation is an unstable rule held in place by clips: 41-45% of adaptable segments are pinned at the floor or cap and only 5-8% are free to move | `components/flow.py:399` |
| flow_plexus-03 | major | partial | Adapted calibers do not track downstream load or any junction law; the reported junction exponent k = 3.00 is fixed by construction (51.5% / 60.5% of the fitted junctions are untouched since birth) | `docs/poiseuille_flow.md:88` |
| flow_plexus-04 | critical | partial | The adaptation floor (0.001 units = 0.256 px) is the source of the dots and dashes: 79% / 85% of raster fragments are floor-class only, and moving the class to 0.00097 takes the score from 47.8 to 93.7 | `model_specifications/model_spec.yaml:182` |
| flow_plexus-05 | major | confirmed | Pruning is a slow dead-end collector with a near-vacuous shear test, and the 800-step output is a snapshot of a tree that stopped growing near step 570 | `components/flow.py:338` |
| flow_plexus-06 | major | confirmed | In the complete graph 2-3% of the bridges, arteriole-to-venule shunts, carry 56-63% of all artery-to-vein flow | `components/flow.py:431` |
| flow_plexus-07 | major (critical) | partial | The deep capillary bed (41-42% of all frozen particles) hangs from 40 / 26 connectors, and its net throughput is 0.16% / 0.13% of arterial inflow | `components/plexus.py:118` |
| flow_plexus-08 | major | partial | Stochastic diving mostly fails: 10 of 35 resolved dive lineages deliver a capillary to a deeper plane; most failures are extinctions during the slow descent | `components/plexus.py:105` |
| flow_plexus-09 | major | partial | layer_id is a label, not a position: the intermediate plexus holds 2 capillaries, and 16-24% of arteriole-class particles carry a deep label while lying in or above the superficial sheet | `components/plexus.py:138` |
| flow_plexus-10 | major | partial | The components disagree about vertical geometry: the z = 0 demand lattice pulls the superficial sheet off its plane, 3-D repulsion levitates divers, and the planes leave the ellipsoid beyond r = 1.83 | `model_specifications/model_spec.yaml:217` |
| flow_plexus-11 | minor (major) | confirmed | The tests pass without exercising the shipped behaviour: plexus tests check labels in a different configuration, and a flow test asserts caliber polarisation | `tests/test_plexus.py:130` |
| flow_plexus-12 | major | confirmed | 'Perfused 98.6%' counts capillaries and hydraulically dead vessels; by the growth model's own criterion paired perfusion is 0.70-0.80 | `vnv/metrics.py:435` |
| flow_plexus-13 | minor | confirmed | Every bifurcation is a zero-length edge: 5-6% of the solve's edges get conductance 1.9e4 times the median and put the condition number at 3-4e9 | `components/flow.py:58` |
| flow_plexus-14 | minor | confirmed | Vessel identity is a reusable row index: recycled slots are reused within the same step while the freezer snapshot still lists them at their old positions | `components/flow.py:372` |
| flow_plexus-15 | minor | confirmed | PlexusLayers judges dive eligibility on radii read before convert_arrivals wrote the new ones | `components/plexus.py:123` |
| flow_plexus-16 | minor | confirmed | Dead and default-off code in the remodeler, scattered capillary thresholds, a stale calibration grid; performance is not a constraint | `components/flow.py:194` |
| flow_plexus-17 | minor | partial | docs/poiseuille_flow.md and the YAML comments describe a mechanism that is no longer the shipped one, and misattribute it | `docs/poiseuille_flow.md:61` |
| measurement-1 | critical | confirmed | The objective is saturated: the shipped simulation already scores inside the distribution of real eyes | `vnv/calibrate.py:183` |
| measurement-2 | critical | confirmed | Blind spots: single defects the eye sees move the objective by 1-5 points against a real-eye leave-one-out sd of 18 | `vnv/calibrate.py:54` |
| measurement-3 | major | partial | Six image statistics separate the simulated rasters from all 15 real eyes with no overlap; two further candidates (bridged fragments, take-off angle) depend on the drawing rule or the branch-length filter | `vnv/metrics.py:936` |
| measurement-4 | major (critical) | partial | Physical scale is inconsistent by 28-30%: HRF is a 60-degree, roughly 18.5-mm field at about 23 um per working pixel, not 45 degrees at 17.6 um | `vnv/metrics.py:217` |
| measurement-5 | major | confirmed | Field of view is mixed and never the camera's: 10 of 14 fundus terms read the whole simulated field, 4 a window, none the camera footprint | `vnv/calibrate.py:493` |
| measurement-6 | major | confirmed | Branch tortuosity is chain-code bias: perfectly straight vessels read 1.00-1.08 by orientation, and the targets sit on that floor | `vnv/metrics.py:612` |
| measurement-7 | minor (major) | partial | fractal_dimension is skeleton density restated (r = 0.99), cannot tell a vascular tree from random sticks, and moves by up to 0.044 with the box-grid origin | `vnv/metrics.py:553` |
| measurement-8 | major | confirmed | The OCTA capillary block is satisfied by random straight chords | `vnv/calibrate.py:98` |
| measurement-9 | major | confirmed | The av_crossing_share target is a label artefact: most green pixels are the disc blob and long uncertain runs, not crossings | `vnv/reference_data.py:144` |
| measurement-10 | major | confirmed | macular_clear_radius is a generic largest-void statistic and, in the simulation, is not read at the fovea | `vnv/metrics.py:271` |
| measurement-11 | major | confirmed | Arcade geometry: the estimated disc is biased in real eyes, alignment is blind to direction, and its two-sided target rewards non-radial wide vessels of any kind | `vnv/metrics.py:751` |
| measurement-12 | major | confirmed | perfused_fraction counts capillary sprouts the model itself says do not perfuse, within a 0.675-mm reach | `vnv/metrics.py:435` |
| measurement-13 | minor (major) | partial | The bifurcation-angle term reads the splitter's Murray rule back on 39-40% of the junctions the raster shows and cannot fail | `vnv/metrics.py:1002` |
| measurement-14 | major | confirmed | The score rests on knife-edges of the drawing and caliber-class thresholds | `vnv/metrics.py:135` |
| measurement-15 | minor | confirmed | The sub-pixel drawing rule is wrong and non-monotone, and the HRF tie rule is not the simulation's rule | `vnv/metrics.py:135` |
| measurement-16 | major | confirmed | Statistical practice: about 5.5 independent terms among 19, scales from n = 15, seed noise up to 3 times the scale, greedy acceptance on single noisy evaluations | `vnv/calibrate.py:635` |
| measurement-17 | major | confirmed | No independent test data: all 15 eyes serve as targets and as the visual comparison, seed 909 is both a calibration and a held-out seed, and held-out seeds are never scored | `vnv/contact_sheet.py:30` |
| measurement-18 | minor | confirmed | wide_junction_spacing counts pixels, not arc length, and treats crossings as branch points | `vnv/metrics.py:716` |
| measurement-19 | minor | confirmed | The test suite has no negative controls: nothing asserts that the objective rejects a non-retina | `tests/test_calibrate.py:40` |
| measurement-20 | nit | confirmed | Stale comments, an over-stated documentation claim and two latent fragilities | `vnv/metrics.py:214` |
| realism-01 | critical | confirmed | Trunks loop, double back and wander: 11 of 12 turn through more than 180 degrees, and no rule stops a tip when its tissue is served (in an HRF-sized window traced like the real eyes: 2 U-turn vessels per eye against 0.8) | `components/particles.py:300` |
| realism-02 | critical | confirmed | Arteries cross arteries and veins cross veins 194 and 148 times per eye: same-type avoidance is a soft barrier weaker than a tip's kinetic energy | `components/boundaries.py:487` |
| realism-03 | critical | confirmed | The first-order layout is wrong at step 0: six equal, evenly spaced, single-type roots, one first-order vein aimed at the fovea | `components/particles.py:268` |
| realism-04 | major (critical) | confirmed | Calibers are drawn at birth and clamped afterwards; they are never derived from what the vessel feeds | `components/particles.py:1028` |
| realism-05 | major | partial | Branching follows a clock, not demand (demand creates 0-6% of arteriole-class branches): too few side branches on trunks, side branches that cross the field, and voids a real fundus does not have | `components/boundaries.py:534` |
| realism-06 | major | partial | Vessels end blind or in direct artery-to-vein joins; a fifth of superficial segments were laid below a quarter of full speed, nine in ten of them by the anisotropic clamp, which leaves sharp corners | `components/particles.py:567` |
| realism-07 | major | confirmed | Arteries and veins are not organized relative to each other: no paired arcades and no interdigitating terminals | `whole model` |
| realism-08 | major | confirmed | The flow that drives remodeling is not a circulation: capillaries are outside the solve, 72% and 85% of arterial inflow leaks to a virtual tissue node, and the rest crosses through arteriole-caliber shunts | `components/flow.py:51` |
| realism-09 | major | confirmed | OCTA scale: capillary beds are straight chords in sprout cascades, half of them dead ends; the deep plexus hangs from a few dozen points and the intermediate plexus does not exist | `components/boundaries.py:1106` |
| realism-10 | major | confirmed | The macula has no anatomy: a first-order trunk crosses it, arterioles run tangent to the avascular zone, and small vessels converge on the fovea only by chance | `components/boundaries.py:251` |
| realism-11 | major | confirmed | Thin vessels break into dots and dashes: a fifth of the visible tree sits at a 9-um adaptation floor that is half a raster pixel wide, and the sub-pixel drawing rule is non-monotonic | `components/flow.py:428` |
| realism-12 | major (minor) | partial | A fifth of superficial arteriole-class length (171 and 155 mm) lies outside the tissue: at the plexus planes the containment force is almost vertical | `components/boundaries.py:181` |
| realism-13 | critical | confirmed | The calibration objective cannot see the anatomy: it ranks the looping model's fit seed 21-28 points ahead of a loop-free, crossing-free tree, and several targets are met for the wrong reason | `vnv/calibrate.py:54` |
| realism-14 | critical | partial | Root causes and verdict: looping, same-type crossing and scheduled branching follow from force-steered tips and call for replacing the growth core; that tuning cannot salvage it is a reasoned judgement, not a demonstrated result | `whole model` |
| eng-health-01 | major | confirmed | The documented `simulate run` of the shipped model crashes in setup; headless runs of visualizer specs hang at the end; ESC crashes the run | `components/visualizer.py:217` |
| eng-health-02 | major | partial | model_spec.yaml describes a 4,860-step run; everything validated is the state at step 800, set by defaults and literals in seven places outside the spec | `model_specifications/model_spec.yaml:30` |
| eng-health-03 | critical | confirmed | Neither the 33-term calibration score nor any test sees connectivity, free ends, loops or hierarchy: the simulation has 6 times the raster fragments and 2.3 times the loops of a real eye and still scores 'near real' | `vnv/calibrate.py:54` |
| eng-health-04 | major | confirmed | The test suite exercises hand-written legacy configurations, never the shipped model or the scoring pipeline; about 20 of 132 tests cover switched-off mechanisms | `tests/test_headless_simulation.py:27` |
| eng-health-05 | minor (major) | partial | The upstream-branch steps of the CI workflow are dead template code (one variable set, three others tested); no job builds or steps the shipped spec | `.github/workflows/build.yml:47` |
| eng-health-06 | minor | confirmed | Packaging: a console script and 8 modules that cannot import, untagged setuptools_scm versions against a v0.33.0 changelog, no python_requires, undeclared Pillow | `setup.py:99` |
| eng-health-07 | minor (major) | partial | README, CLAUDE.md and the roadmap's 'implemented' sections describe earlier models; the shipped one is documented only as a chronological narrative | `README.rst:94` |
| eng-health-08 | major | confirmed | Configuration sprawl: 162 knobs, 27 of the 134 knobs of loaded components inert in the shipped model, rejected mechanisms kept behind default-off switches, defaults that encode the legacy model | `components/particles.py:590` |
| eng-health-09 | minor (major) | partial | Performance: about 130 ms per step of size-independent overhead (40% of an 800-step run), forces evaluated twice per step, KD-trees rebuilt every step | `components/boundaries.py:83` |
| eng-health-10 | major | confirmed | No supported export of the network or of a 3D volume: SaveParticles writes six columns into the working directory, and the downstream volume exists only in an obsolete notebook | `components/observers.py:16` |
| eng-health-11 | major | partial | Vivarium's persistent-simulant table forces slot recycling (the source of the chord bug class) and its CLI, results and observer services are broken or bypassed; its keyed randomness is in active use | `whole model` |
| eng-health-12 | minor | confirmed | The force cache key (time, len, first, last) returns forces for the wrong particles on a collision and stale forces after positions change within a step | `components/boundaries.py:89` |
| eng-health-13 | minor | partial | The realization depends on the YAML order of the components that listen to time steps; the optional-key fallbacks of the V&V helpers are dead, so the tools fail on every spec but the shipped one | `vnv/simulation.py:87` |
| eng-health-14 | minor | confirmed | Visualizer: per-particle Python drawing loops, a third force evaluation per step, a duplicated method and dead keys | `components/visualizer.py:753` |
| eng-health-15 | minor | confirmed | Cookiecutter leftovers: 1,054 lines of unimportable disease-model scaffolding and unrelated tooling | `tools/make_artifacts.py:1` |
| eng-health-16 | minor | confirmed | Repository hygiene and provenance: 106 MiB of history from regenerated figures, outputs that record no code version, targets that cannot be re-derived | `docs/vnv/growth.gif` |

## What was done about it

The growth core was replaced, and with it the flow solve, the plexus layers and the scoring
harness. The model that the package holds now grows a capillary plexus over a planar mesh of tissue
sites and lets flow remodel it into an arteriole tree and a venule tree; it is described in
[model.md](model.md), and how it was tested in [validation.md](validation.md). The particle model
is in the history of the repository, last complete at commit 091564c.

The table sorts the 107 findings by what became of them. The numbers in the cells are the numbers
of the findings within their group.

- *Resolved by replacement*: the defect was in something a model of the retina, or its
  measurement, has to do; the replacement does it in another way and the defect is absent, by
  construction or as checked by a test or by the evaluation in validation.md.
- *Fixed*: corrected as the finding asked.
- *Removed with the old model*: the finding is about a mechanism or about code that no longer
  exists and has no counterpart. Nothing was repaired; where a capability went with the code, the
  paragraphs below say so.
- *Still open*: the finding stands, wholly, in part or in a new form.

| Group | Findings | Resolved by replacement | Fixed | Removed with the old model | Still open |
|---|---|---|---|---|---|
| growth-core | 20 | 01, 02, 03, 04, 10, 11, 12, 18 | 20 | 05, 06, 07, 08, 09, 13, 14, 15, 19 | 16, 17 |
| fields-forces | 20 | 02, 03, 04, 05, 06, 08, 09, 17, 19, 20 | | 01, 07, 10, 11, 12, 13, 14, 15, 16, 18 | |
| flow_plexus | 17 | 01, 02, 03, 04, 05, 06, 14 | 11 | 07, 08, 09, 10, 12, 13, 15, 16, 17 | |
| measurement | 20 | 1, 2, 3, 14 | 4, 5, 6, 9, 10, 11, 13, 15, 18, 19 | 7, 8, 12, 20 | 16, 17 |
| realism | 14 | 01, 02, 04, 06, 08, 11, 12, 13, 14 | | 09 | 03, 05, 07, 10 |
| eng-health | 16 | 02, 03, 08, 09, 11, 13 | 01, 04, 05, 07, 10 | 12, 14 | 06, 15, 16 |
| All | 107 | 44 | 17 | 35 | 11 |

**Growth.** A vessel is no longer the trail of a steered tip. It is a channel of the plexus that
tissue is supplied through, so a branch exists where tissue asks for it (02), growth ends when no
tissue is left to enter and remodelling has settled (04), and the caliber of a vessel is a function
of the tissue it supplies and never grows downstream (03). The six alternating spokes at the disc
gave way to a central artery and a central vein that surface beside the cup of the nerve head,
with a plan of branches to the rim of the disc that differs from eye to eye and in which an
artery and a vein share an exit (10), the trees meet only at capillary level (11), and there is no
caliber floor for vessels to park on (12).
Two findings stand in a new form. Several rules of the new engine still count in steps, and the
engine is not invariant to the step size (16). And a comparison of two configurations at one seed
still compares two realisations, because a change to a growth parameter changes the eye; only the
parameters of the vessel geometry act on one and the same grown network (17). The junction
exponents now follow from the caliber law, 3.7 for arteries and 3.25 for veins where the old model
reported an untouched 3.00, and miss the measured 2.65 and 2.0: a defect of the new model, listed
in model.md.

**Fields and forces.** The soft forces were replaced by properties of the construction. The mesh
is planar and a system uses an edge once, so no vessel crosses a vessel of its own type (06; 0
crossings in every eye, held by a test). There are no tissue sites and no mesh edges at the fovea,
so nothing grows into the avascular zone (17), and a vessel cannot lie outside the tissue (09).
Every tissue site is attached to both systems in each of 30 seeds, so no tissue waits for a distant
tip (04, 05). The arcades grow round a region that the plexus enters late, and no trunk is aimed
at the fovea: of eight simulated eyes two have a stretch of wide vessel in the papillomacular
sector, less than the real eyes have (0.02 against 0.15 ± 0.27 DFD per DFD^2) (08). The ten
removed findings concern the capillary
sprouts, the third dimension and the force caches. With them went the capillary bed as vessels and
the depth of the retina, which the new model does not have.

**Flow and plexus layers.** The Poiseuille solve is gone. The flow of a channel is the demand of
the tissue downstream of it, an exact sum on a tree without leak or shunt (01, 06), and the
adaptation of a channel to its flow enters where the trees are selected, not as a caliber rule
held by clips (02). Vessel elements are persistent simulants, two per tissue site, never recycled
(14). The intermediate and deep plexus have no counterpart: findings 07 to 10 are settled only in
the sense that the new model has one layer. Flow is not in physical units and no circulation from
artery to vein is computed.

**Measurement.** The 33-term objective, its calibration loop and the capillary targets taken from
OCT angiography were removed, and nothing is optimised against a score any more (1, 2, 14). In
their place: a model of camera and labeller, so that a simulated eye is read as a drawing in the
frame and field of view of a real photograph (3, 5, 15); an anatomy scorecard whose targets are
measured on the real labels by the definition used on the network, from the true landmarks (9, 10,
11, 13, 18); lengths that read 1.00 on a straight line at every angle (6); five negative controls
that the statistics must reject, a trunk through the fovea among them (19); and blind panels as
the arbiter. The image scale was settled at 5.2 um per pixel of a photograph, 20.8 um per working
pixel, for a 60 degree field (4; the estimate in this review, about 23 um, was too high). Two
findings stand. The reference is still 15 eyes of probably eight people, tolerances come from that
sample and the quantities are not independent (16). And the same 15 eyes are the source of the
targets, of the labeller's parameters and of the real images in the panels; there is no second
dataset (17). What changed there is that scorecards are reported on seeds the model was not
developed on and that the panels of validation.md used unseen seeds. The new scorecards have blind
spots of their own, and an early version of them carried wrong targets that damaged the model
before a panel caught it (validation.md, section 5).

**Realism.** The defects that led to the replacement are gone: trunks do not loop (01), vessels of
one type do not cross (02), calibers follow the tissue served (04), no vessel ends in a join with
the other tree (06), thin vessels are continuous down to 7 to 10 um (11) and no vessel lies
outside the tissue (12). In the one direct comparison, the first blind panel, the particle model
was rated 1.8 out of 10 for realism, the first version of the new model 6.6 to 6.9 and expert
masks of real eyes 9.3 to 9.5.

The new model does not pass for real either. Four blind panels were run, and the model was
refined after the third. In the fourth, in which every simulated eye was shown once and all 15
real eyes were shown, the packaged model was rated 5.8 out of 10 on black-and-white tiles and 5.7
on artery/vein tiles, against 7.3 and 8.4 for expert masks of real eyes. An earlier growth model
(that of the second panel, with the path model of the third) was level with it at 5.6 and 6.0,
and the model that the package held before the refinement had 5.0 and 5.0. One of the 24 ratings
of the packaged model said "real", by one judge on one artery/vein tile: the first such rating in
four panels and the only one among 258 ratings of simulated images, which is not evidence that
the eyes pass for real. The judges were AI vision models, not clinicians, and in the fourth panel
they separated real from simulated less well than before: 14 of their 45 ratings of real masks
said "simulated", where the third panel had none, in part because the third panel had shown some
trees twice, which helped them. One judge still separated all 33 tiles correctly. The fourth
panel judged the model before the changes that were made in answer to it: the spread of vessel
calibers between eyes was narrowed (next paragraph), the template of the growth engine began to
lean round the fovea, so that the larger vessels sweep in from the side of the disc, and the
watersheds of the raphe were moved together (validation.md, 4.8 and 4.9). By the last two a seed
is another eye now, and no panel has judged the eyes as they are.

Four findings stand in a new form. What is said of them here was read on the eyes that the panel
saw, with the narrowed spread, before the template leaned; the numbers of now are in validation.md,
sections 3.5 and 3.6. The layout at the disc (03): the calibers of the trunks agree
with real labels and every eye now has a cup and a plan of its own, but the trunks meet in one
point as a star of straight spokes or leave it as a smooth bar, where real trunks form an
irregular knot beside a hollow cup; it is still the first thing the judges name, and veins wider
than 31 and 52 um at the disc are now too many (10.4 and 8.0 against 8.4 and 6.4). Branching
(05): vessels still branch too often (unbranched runs of 0.114 against 0.138 DFD); how evenly
tissue is covered is now inside the range of the real eyes in the mean and in all but 1 of 30
eyes. Arteries and veins (07): they alternate and leave the disc together, the gap between the
two vessels of a couple now varies along their course, and the number of crossings of the two
systems is within one tolerance of the real one (48.0 against 44.4 ± 8.3); but judges still find
rails in some eyes, and temporal to the fovea they find a vessel that seems to link the superior
and the inferior system, a fault that is new with the refinement. The macula (10): no trunk runs
through it and small vessels point at the fovea, but it is a sunburst of twigs round a round free
zone, and wide vessels keep too far from the fovea (0.48 against 0.35 DFD for vessels over
60 um). The refinement brought one more fault that the review could not have listed: the trait
that lets eyes differ in caliber made some of them too sparse and some too heavy when they were
drawn (the vessel area of 7 of 30 drawings lay outside the range of the real masks), and two of
the eight eyes of the fourth panel were its sparsest tiles. After that panel the spread of the
trait was narrowed until the vessel area differs between drawings as it does between the real
masks. Such drawings are rarer now (5 of the 30) and still occur, the trunks differ less
between eyes than real ones do (those of the arteries about two thirds as much, those of the
veins four fifths as much or more), and no panel has judged the change (validation.md,
section 3.7). Finding 09, the capillary scale, was removed
with the layers: capillaries are not modelled as vessels.

**Engineering.** The documented `simulate run` works with and without a display, is tested and runs
in CI from a built wheel (01, 04, 05). The specification defines the model that is validated, and
development ends by the engine's own criterion (02). Tests hold the invariants of the trees (03).
The model has 127 and 42 parameters in two commented tables, and a name that it does not have is
refused, in a specification and by the engine itself (08). A run takes about 12 s where the
800-step run of the old model took 4 to 9 minutes (257 s in this review, 8 to 9 minutes by its
changelog) (09). The network is written as a table with its description and, on request, as a
voxel volume (10). The framework's command line, results directory and persistent simulants are
used as intended (11), and the order of the components in the specification no longer matters
(13). README, CLAUDE.md and two new documents describe the code that exists (07). Three findings
are open in part. Packaging (06): the scripts and data files are tested and the supported Python
versions are declared, but the repository still has no version tags beside a changelog that
numbers releases. Leftovers of the project template (15): the unused packages are gone,
`environment.sh` and `artifact_requirements.txt` remain. Hygiene (16): outputs now record
version, seed and parameters and the reference measurements can be derived again, but the
version that is recorded is that of the installed package, which an editable installation fixes
on the day it is made (after a pull the package has to be installed again for the record to name
the code that ran); the history keeps its size and the figures in `docs/vnv/` are still
regenerated in place.

**Where this departs from the review.** The review recommended keeping the framework, the particle
table, the typed trees, the layers, the Poiseuille solver and the harness, and replacing the rules
of growth (section 3.5). The framework, trees of parent pointers with a type and a caliber per
node, the determinism of a seed and the idea of one image pipeline for real and simulated eyes
were kept. The particle table, the layers, the solver and the scoring harness were not. The caution
that verification attached to the verdict (section 2.3) stands as written: that tuning could not
have salvaged the particle model remains a reasoned judgement, because the alternative was built
and the tuning was not tried further.
