## 1. The rule in plain words

### 1.1 What the engine has, and what the studied stage does

A tissue site of the engine is perfused, in each of the two systems, through one neighbouring site: that
pair is its *channel*. The flow of a channel is the demand of its site and of everything perfused through
it; the lumen of a row of the node table is the geometry's function of that flow (23.5 um at 0.485 mm2 in an
eye of average calibre; a channel under 0.07 mm2 is no row).

The studied stage (S, `ref40_f15_tm1_nt_hold`) runs when development has ended: 40 rounds; in each, each
system in turn; in three sweeps and one look-ahead sweep the sites within 2.4 mm of the fovea whose channel
carries less than 0.485 mm2 (and carried less when the stage began) choose their channel again among the
neighbours at lower pressure, under the fine law (gain 1.5) and with the foveal template turned for thin
channels (`refine_template` -1). A channel that carried 0.485 mm2 when the stage began keeps its parent.
Nothing says where a thin site may go: it may hang itself on any photographed vessel beside it, and the
blood of that vessel then is other blood.

### 1.2 The bound (B-, B0)

1. **Held channels.** A channel that carries 0.485 mm2 or more when the stage begins is *held*. Flow only
   grows towards the root, so the held channels of a system are one tree that contains the root: the vessels
   that a photograph shows.
2. **Territories.** Every other site (a *thin* site) hangs on exactly one held channel: the first held site
   on its way to the root. The *territory* of a held site is the set of thin sites that hang on it: the bush
   that leaves the photographed vessel at that site. A territory is a set of tissue sites, fixed when the
   stage begins.
3. **The rule.** A thin site may choose only a neighbour of its own territory, or the held site of that
   territory. Everything else is the studied stage (the reach, the rounds, the fine law, the template, the
   draw of half the sites per sweep, the hysteresis). In the code this is one line of `_remodel`: a candidate
   neighbour with another label than the site's own is no candidate.
4. **Why the flow of a held channel is then what it was.** A site that moves takes a parent inside its
   territory, so its way to the root still meets the same held site first; by induction every territory is
   the same set of sites after any number of sweeps. The flow of a held channel is the demand of its own
   territory and of the territories behind it: the same sites, the same sum. It is the same *sum*, not the
   same floating-point number: the engine adds in an order that follows the tree, so the last digit can
   differ (section 1.4 has the size: at most 6 parts in 10^16).
5. **No new vessel of a photograph** (`refine_bound` 2, the form of B- and B0). Inside a large territory the
   thin channels may gather, and one of them may come to carry 0.485 mm2. A sweep after which a channel that
   is not held carries 0.485 mm2 or more is mended at once: every site that moved in that sweep and now
   hangs on such a channel (or is one) goes back to the parent it had, and that is repeated until no such
   channel is left. Every parent of before and after a sweep lies at a lower pressure of the field in which
   the sweep chose, so any mixture of old and new parents is a tree. With this the channels of 0.485 mm2 and
   more are the same channels after the stage as before it: none falls out, none is added. (`refine_bound` 1
   is the rule without this cap: tried on the development eyes, section 1.5.)
6. **The order.** The studied stage runs before the engine's own closing step (the step that takes venous
   vessels out of the plexus edges of arterial ones), so that the step can mend what the stage did. The
   bounded stage runs AFTER that step: what it holds is then the unchanged eye itself, with the random
   numbers the unchanged eye drew, and since no channel becomes or stops being a vessel, the step has nothing
   to mend afterwards. (A channel that the stage makes a vessel in the edge of a vessel of the other system,
   which can only happen without the cap, selects again inside its territory under the resistance of the
   closing step.)
7. **What a thin channel that hangs directly on a trunk may do.** Its territory is the bush at that one site
   of the trunk. It can regroup with the few sites of that bush and with nothing else; a trunk beside the
   zone gathers nothing, because nothing may come to it.
8. **Beyond the reach.** Sites beyond 2.4 mm do not select, as in the studied stage. A territory may straddle
   the reach (its held site, or some of its thin sites, lie beyond 2.4 mm): the thin sites inside move, those
   outside do not, and the flows of thin channels just outside can change. No flow of a held channel changes
   anywhere, so nothing is carried to the nerve head.
9. **Flow and lumen stay one rule.** Nothing is set: after every sweep the flows are summed again from the
   demand of the sites, and the node table is the geometry's function of the state, as for any eye.

### 1.3 The slack (B*)

The strict bound gains almost nothing (section 1.5 and section 5.6), because more than half of what the
studied stage does is to move tissue from one photographed vessel to another (section 1.4). B* therefore lets
the bound give by a stated amount, `refine_slack` = 0.3:

- a thin site may choose any neighbour, as in the studied stage;
- after every sweep the flow of every held channel of the eye must lie between 0.7 and 1.3 of the flow it had
  when the stage began, and at or above 0.485 mm2; if one does not, the moves of that sweep that caused it are
  undone: a site that moved and thereby came to hang on a held channel that now carries too much, or left
  one that now carries too little, goes back to the parent it had; repeated until every held channel is
  within its limits (each round undoes at least one move; with none left the channels are those of before the
  sweep, which were within the limits). The limits are met to nine digits: a flow is a sum whose last digit
  depends on the order of its terms, and the sites of the macula all have the same demand, so a limit is
  often met exactly;
- the cap of point 5 stays.

By construction: every photographed channel keeps its parent and stays photographed; none is added; its flow
changes by at most 30 %, and the lumen that goes with that flow by at most +7.4 % (artery) or +8.4 % (vein)
and -9.2 % or -10.4 % (the lumen goes with the power 1/3.69 or 1/3.25 of the flow), less where the floor of
0.485 mm2 is nearer. A trunk beside the zone can gather a third of its own blood at most. (The rows of the
node table can differ further, as under the strict bound: section 5.3.)
