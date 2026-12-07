# Note from the coordinator, 02:26 UTC on 5 December 2026, for whoever builds the volume maker

1. The protocol (version 2) answers the reader's findings 1 to 8 only: the rest did not reach its author (my fault: a
   text was cut). AN ADDENDUM 1 IS BEING WRITTEN NOW. It will answer findings 9 to 17 and set measured ranges. It will
   lie at protocol/addendum_1.md with its own digest when it is final; a draft under protocol/addendum_work/ is no
   addendum and binds nobody.
2. One of the unanswered findings concerns you directly (finding 14): check C2 as written cannot pass for the random
   and the held family, because their noise is multiplied by a factor f (0.5 to 2) and C2 asks it to lie within 10 %
   of the chain's unscaled zone noise. The reader's fix: C2 compares the noise divided by f. Build it so, say so under
   departures, and do not stop for it. The same finding: K(s) below the outer zone is not given (the formula gives 0,
   the sentence says the zone goes on): take the zone to go on, and say so. And C1 as written tests the code, not the
   family: report the correlation of the tail itself between neighbouring samples beside it.
3. Amendment A12 of COORDINATOR.md stands: every range and bound in one table of numbers; the noise's correlation
   between neighbouring depth samples as a parameter (0 is the protocol's value), with a length over which it falls;
   no cache of volumes before protocol/READY_FOR_THE_CACHE.md exists.
4. What the addendum is likely to change, so that the table has a place for it (numbers not final): the fade length
   of the tail up to a few millimetres or none; the factor on the tail weight wider on both sides, with the weight
   never above 1; the axial width up to about 36 um; the noise's correlation between neighbouring samples up to about
   0.8, falling with distance; C2 as two bounds (neighbours, and three samples apart).
