# Note from the coordinator, 04:17 UTC, 4 December: another numerical environment

Work package A of the port measured that the prototype as it is saves another network without numpy's AVX-512
code paths (2 to 4 nodes more or fewer of about 140,000; 18 to 82 nodes moved by up to 0.03 mm), and that the
C-library formula for a wave vector does the same. My decisions are written into the specification itself, at the
end of section 9.0 ('Decisions of the coordinator after the port was launched'), because the packages of the port
read 9.0 first and do not look for notes: the port keeps the prototype's arithmetic; Q1 is asked only in the
reference environment and Q2 to Q6 everywhere, with measured tolerances elsewhere; test 48 is worded anew; no test
of the repository may fail for want of AVX-512; the documents promise the same bed on one machine and library only;
no rule changes for this before the checkpoint, and a package of its own looks at it afterwards.
The text before the insert: capillaries_spec_v3_before_coordinator_insert_0417.md.
