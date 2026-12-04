# Note from the coordinator, 02:20 UTC, 4 December: the two noises of the waviness (streams warp_x, warp_y)

The integrator of the port's first wave found that specification v3 says two things about these two noises: the
table of 6.1 gives their keys as 'E; wave, draw' (tissue.waves WITHOUT a component, as the layer model's noises),
while the head of 3.2 and the text of 6.1 say that no noise of the pattern is made without a component and that one
for which none is named has component 0.

Decided: THE TABLE HOLDS. warp_x and warp_y are two streams, each one noise made with tissue.waves without a
component. Reasons: the table is where the keys of every stream are stated one by one; two streams for two noises
is what a noise without components needs (with components one stream would do); and the plan of an eye (work
package D) needs only the first commit of work package A, in which tissue.waves has no component. The sentence on
component 0 is about the noises that the prototype made with hashing.Noise; the waviness was made there with a
seeded generator and is new tissue in the package under either reading (the reference test feeds the prototype's
waviness in, so the checkpoint does not depend on this). Whoever amends the text: say so at the head of 3.2 and in
6.1.
