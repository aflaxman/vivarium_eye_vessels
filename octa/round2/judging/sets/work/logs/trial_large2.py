import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/judging/sets/code")
import common as c
c.SEEDS = c.SEEDS[:3]
import large2_rule as l2
l2.LARGE2_SETS = (("units", "loss"),)
l2.make_sets()
l2.try_sim()
import sheets
sheets.large2_sim_sheet()
