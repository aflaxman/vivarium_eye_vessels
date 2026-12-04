## 14. What the specification and the port should take from this

In the order in which they would bite a port.

1. **Mend the pattern's removal, then turn revive off.** A dead part of a bed wider than 0.5 mm is left standing by
   `wire.prune_dead` in three judging eyes of ten and, with another drawn table, in a development eye. Rule A4 is the
   pattern's to keep: take out what lies on no way by the block rule over the built box, and pay for it in the halo
   (the halo builds of section 4.3 show what a rule costs there). With that, `revive` has nothing to do and the other
   beds are again piece for piece and blood for blood what they are without bed 0; a PROBE with revive off already has
   the pieces so. Until then every count of "vessels on no way" should be given twice, with and without the bed.
2. **Decide what a tie on the nerve head may hang on, before the head rule is written into 3.6.** As built: the nearest
   end of any drawn piece of the kind within 0.18 mm. 3.6 gives a generator the feeding and draining twigs of the
   pathways for this (`feeding`, `draining`), and 5.2 has a reach of 0.30 mm. The decision has four parts: only twigs
   below some lumen, or trunks too; whether a tie may be wider than the vessel it leaves (now 1 to 17 % are); how many
   ties one point may carry (now up to 10); and whether a tie is a root that the plan gives blood to (by judge B's solve
   a fifth of a disc field's inflow now enters through ties). A probe without twigs under 12 um shows how much hangs on
   it: the bed on the head falls from 0.86 to 0.72 of the rule.
3. **The interface (3.6).** The generator has to be called AFTER the removal of dead branches and after the ties of bare
   terminals, not at step 8 before them. The request needs: for every piece that is not drawn, of every bed and between
   beds, whether the removal left it standing, with its nodes; for every node, whether a vessel on a way stands at it;
   the pieces between beds and the lumens of the superficial pieces; the WRITTEN places of the other beds' nodes (or
   the waviness field and each node's share of it), handed and not made again by the bed; the node of the graph at each
   end of every drawn piece and whether the vessel ends there; drawn pieces 0.40 mm beyond the built box where a field
   holds the head. The return needs a role, a bed and a kind per piece and a way to say "written where it stands, not
   cut, no waviness", and two reach numbers or the larger. Items 4 to 6 of "what every generator has to keep" have to be
   worded again for a generator that removes nothing. Section 8.2 has the list item by item.
4. **Complete the amended text from the code before anyone ports from it.** Make 1.8 item 5 the code's (a tie against a
   join: 2 w + g) or change the code and build again; word 1.10 item 3 as one number (8 for an ear on another bed, plus
   the debt, plus a thousandth of the witness length) or make the code strictly lexicographic; say that the larger hash
   is the higher priority; give the depth profile and the count of pieces of a tie; say from which end a piece of a join,
   link or tie is numbered; define "mixed"; say which pieces are widened by 0.16 of their length; say where a place is
   taken with the waviness and where without; say "laid" or "made" in 1.11. Correct section 4 (which pieces carry the
   flag; `before` and `after`). Then add a reference test on a disc field: the text's probe shows that a macular field
   cannot tell.
5. **6.2, reach.** State the ear's term as "0.45 mm along the bed, a piece left standing counting nothing" and either
   bound the standing patch (item 1 does) or say that the term has no bound; count the pattern's last peel; hand drawn
   pieces 0.40 mm beyond the built box for the pieces of ties. Measured, a halo of 0.6 mm holds the bed and its links
   in 19 builds of 19 and 0.4 mm does not in one of eight.
6. **2.2 and the targets on the head.** "Spacing 30 to 42 um beyond the margin" is met by this rule only in eyes whose
   density trait is above about 1.04; an eye of mean density has 41 to 62 um, with the first rebuild's rule as well.
   Either the amount asked on and about the head is too low for the mean eye or the target is one of dense eyes; say
   which. And say what the target of "no tip of a drawn vessel bare" means inside the cup, where no bed is asked: three
   quarters of the bare tips lie there.
7. **Asked or made.** 2.2 is what is ASKED. With the walls (16 % of what is traced) and the ears (16 % of what stands
   before them) the bed makes 0.92 of it in a 3 mm field, 0.89 at 6 mm and 0.79 to 0.91 on disc fields. If 2.2 is to be
   what stands, the keeping probability has to be raised by what the build loses, eye by eye; if it is what is asked,
   the harness's expectation has to say "times about 0.9".
8. **A measured target for how straight these capillaries run and how even their pitch is.** The mending moved the bed
   from a ruler (0.4 degrees of turn over 50 um) to 10 degrees, round 1's value, with the neighbours in step, and left
   the pitch as even as it was; nobody can say from a number which of these is right. A tracing of radial peripapillary
   capillaries in a 6 mm scan at the disc (not a test part) would settle it: the turn over 50 um, the angle between
   neighbours, the SD over the mean of the distance across. My rows (`code/jw_ladder.py`) are written so that they can
   be taken on a traced graph.
9. **The generator made in `standing_interface`** has to go when the bed moves into the package: `tissue.py` makes no
   generator, and a test reads its syntax tree.
10. **Judge B's row of slivers** needs a least area of more than one pixel before it is read on a bed with sharp
    corners.
