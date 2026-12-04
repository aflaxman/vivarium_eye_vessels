"""The values that fill the marks of the sections of the findings (work/sf_*.md). Every number here was copied by the
second judge from work/sj_digest.txt, work/sj_fault.md or the first judge's tables after their last run; the table of
the fault is read from work/sj_fault.md as it is.   python sj_fill.py  ->  work/sf_fill.json"""
import json
from pathlib import Path

J = Path(__file__).resolve().parents[1]
F = {}
F["FAULT_TABLE"] = (J / "work" / "sj_fault.md").read_text().strip()
# ---- section 2
F["B6"] = ("by the rows 256 vessels, 21.48 mm on no way in the field proper of 5 of the 14 eyes whose 6 mm field was saved before the mend (6701: 15 vessels, 1.54 mm; 6801: 59, 4.65; 6803: 77, 5.88; 6927 and 6928 together: 105, 9.41); "
           "by the count on the built graph 2800 pieces, 29.43 mm in what 7 of 22 fields save (those five, and eyes 6931 and 6935 with 3.22 and 4.73 mm). Eye 6928 holds three parts there, 7.88 mm together, one of them an island 0.53 mm across "
           "that its smaller fields do not reach")
F["BDN"] = "14"
F["AFTER_ROWS"] = ("22 of 3 mm, 22 of 4 mm, 22 of 6 mm, 14 at the nerve head, 6 odd fields of 3 mm: 86 fields of 22 eyes. (One ring of 0.113 mm in the saved MARGIN of eye 6803's 3 mm field and one island in the margin of a nerve-head field "
                   "are counted by the rows before and after alike; section 2.4)")
F["N_FROZEN"] = "177"
F["NOFLOW_AFTER_SHORT"] = ("8 vessels in 7 eyes carry nothing after the mend, each of them there before the mend too; before it 148 vessels in the 6 mm fields, 68 in the 4 mm fields and 10 in the 3 mm fields did")
F["TIPS_D"] = "34 to 57"
F["RIM3"] = "42 vessels, 4.51 mm in 11 of 22 fields; less the rim 25 vessels, 2.00 mm in 10"
F["RIM4"] = "65 vessels, 7.54 mm in 15 of 22; less the rim 40 vessels, 3.81 mm in 14"
F["RIM6"] = "101 vessels in 15 of 22; less the rim 47 vessels in 13"
F["N6ROWS"] = "22"
F["NOFLOW_AFTER"] = "8"
F["NOFLOW_WHERE"] = ("eyes 6922, 6923, 6924, 6927, 6928, 6933 one each, eye 6931 two; 0.08 to 0.37 mm each; counted once though some show in two fields of an eye")
# ---- section 3
F["A1_F3M4S"] = "2,828,541"
F["A1_F3M4F"] = "1,776,164"
F["A1_NEYES6"] = "14, 8 and 14"
F["A1_REST_N"] = "42"
F["A1_REST_P"] = "4,943,987"
F["N_AFTER_FIELDS"] = "86"
F["WHOSE"] = ("Built again with the DELIVERED bound (the prototype without bed 0, bound 0.5 mm; first judge's queue, C3), the same two fields differ from their default build in the same pieces and the same lumens to the digit (5 lumens; "
              "11 and 15 pieces and 15 lumens): it is growth's reach that a halo of 0.6 mm cuts, not the removal's")
F.update({"C3N": "81", "C3S": "11.2 (32.8)", "C3M": "365 (462)", "C3R": "1.3 (3.1)", "C4N": "29", "C4S": "16.1 (28.1)", "C4M": "466 (497)", "C4R": "2.5 (5.4)",
          "C45N": "16", "C45S": "16.3 (21.6)", "C45M": "468 (498)", "C45R": "2.3 (3.3)", "C6N": "35", "C6S": "23.6 (61.1)", "C6M": "578 (636)", "C6R": "3.3 (7.3)",
          "C6S_SHORT": "23.6 s and 578 MB"})
# ---- section 4
F["T6N"] = "22 (14 by files, 8 by the records)"
F["T6F"] = "7 (eyes 6701, 6801, 6803, 6927, 6928; 6931, 6935)"
F["T6P"] = "2055 pieces, 21.48 mm in the 14 fields held piece by piece (all of it in a field proper); 2.97 and 4.63 mm in eyes 6931 and 6935 by the removal's record"
F["T6BED"] = "superficial, but for 0.06 mm (eye 6931) and 0.21 mm (eye 6935) of the intermediate bed and 0.002 mm between beds"
F["T6W"] = ", 0.543 and 0.530 (6928); eyes 6931 and 6935: 0.72 and 0.73 by my count"
F["T6ADD"] = "6 pieces, 0.066 mm (eye 6803); 12 pieces, 0.134 mm (eye 6927)"
F["TDN"] = "14"
F["TDF"] = "1 (eye 6803)"
F["TDP"] = "220; 2.29 (0), in the margin"
F["TDADD"] = "3 pieces, 0.033 mm (eye 6803: the part of its tie that this field saves)"
F["H3_6"] = "0.86 and 0.90 (0.58 to 1.29; 14 eyes)"
F["H3_D"] = "0.75 and 0.76 (0.45 to 1.14; 14 eyes)"
F["H3_DELIV"] = "0.56 (0.41 to 0.73; 6 mm, 8 eyes)"
F["H3_3"] = "0.84"
F["H3_4"] = "0.91"
F["NOFLOW_SUMS"] = ("before the mend 10 in the 3 mm fields, 68 in the 4 mm fields, 148 in the 6 mm fields (14 eyes) and 2 at the nerve head carry nothing; after it 1, 4, 3 and 2, which are 8 vessels of 7 eyes, every one of them there before the mend")
# ---- section 5, 6
F["RENDER"] = ("taken up by the first judge's queue for one eye (6701, 6 mm, both orders, the preset `plex_6mm`, one scan each, the networks built with the prototype's own solve so that slow blood shows more weakly) and looked at by me in two crops of 1.6 mm (`pictures/render/e6701_crops.png`; I am an AI vision model). At 12 um a pixel and with the noise of that preset the capillaries lie near the noise in both pictures. The place of the largest gap of order A reads a little darker than the same place in order B, and I could not tell it from the other cells between vessels; the place of the island reads the same in both. One eye, one scan, unfinished code: a look, and nothing is concluded from it")
F["RENDER_NOTE"] = "one eye (6701), one scan in each order, two crops; a look and no measurement (section 5.3)"
F["BOXFLOW"] = ("the part of eye 6801 (4.5 mm, on one node of a live vessel) runs at 1.395 mm/s where its bed has 1.633, with 11 % of its length below a tenth of the bed's mean (the bed itself: 16 %) and none below a hundredth: carried by round 1's capillaries it runs like its bed. The part of eye 6803 (5.9 mm, on drawn veins only) runs at 0.417 mm/s where its bed has 1.440, with 40 % of its length below a tenth and 8 % below a hundredth: slow, and two fifths of it all but standing. (The mended bed with \"revive\" carried the same two parts at 0.024 and 0.157 mm/s by its judge's report; joins left them at 0.180 and 1.136 mm/s in the mean, 0.117 and 0.135 in the median: section 4.4.)")
# ---- section 8, 9, 10
F["FAR_N"] = "12"
F["FAR_RESULT"] = "0 / 0 / 0 in all twelve; nothing in what is saved or in the built box"
F["SPOT"] = "eye 6911 at 4 mm and eye 6916 at 6 mm, before and after: both as the builder says; row 14"
F["SPOT6916"] = "the 6 mm field of eye 6916 built before and after the mend"
F["SPOT6916_VERDICT"] = ("reproduced to the digit as a count: 11 vessels, 1.913 mm left standing in the built box by the removal's record (240 pieces, 2.49 mm by the judge's count; on 3 places of drawn veins only, about (4.9, 4.3)), none of it in what is saved. "
                         "NOT as a reading: the part is wider than the bound (1.03 mm) only with smaller branches that the rule takes in the same step; what stands is 0.77 mm across and the same rule asked again takes it; and all of it lies outside the box "
                         "to which the 6 mm field grows its beds: the tile of 6 mm about (3, 3), which has the place in its field proper, holds no dead branch there (sections 7.2 and 8). "
                         "And eye 6911 at 4 mm holds the two parts that the builder names (0.572 and 0.622 mm across, 3.69 and 3.09 mm, each on one node of a live vessel) before the mend and nothing after it")
F["NOSLEEVE"] = "the 4 mm fields of eyes 6801, 6803 and 6701 built with `sleeve_scale` 0, no bed 0, bound 0.5 mm; records only"
F["NOSLEEVE_VERDICT"] = ("reproduced on three parts of other kinds: without sleeves nothing lies on no way in what is saved or in the built box of any of the three fields (with sleeves: 442, 558 and 147 pieces), the part on drawn veins only and the "
                         "island among them; the length not drawn in what is saved grows by 10 to 14 %")
F["A1_PIECES"] = "11,191,791 pieces in 105 comparisons, each both ways"
F["NBOUND"] = "2"
F["ALLBEDS"] = "98 um before the mend and 101 um after in the median of 8 eyes (6 mm); 98 um delivered"
F["BKEEP"] = ""
F["ORDERFLOW"] = "at 0.51 of the bed's mean speed in the median of 8 eyes (0.23 to 0.84), 50 % of the length below a tenth of it (0.33 to 0.59); 6 mm fields"
F["G6801"] = "297"
F["G6803"] = "311"
F["D6801"] = "8"
F["D6803"] = "29"
F["FOLDER_MB"] = "235 MB at 16:01 UTC, 190 MB of them the grown eyes of the cache; no network is kept in it"
# ---- the rule's own measure and the rule asked again (work/sj_left.json, made by code/sj_leftsum.py)
F.update(json.loads((J / "work" / "sj_left.json").read_text())["marks"])
(J / "work" / "sf_fill.json").write_text(json.dumps(F, indent=1) + "\n")
print("written", len(F), "values;", "TBD:", [k for k, v in F.items() if v == "TBD"])
