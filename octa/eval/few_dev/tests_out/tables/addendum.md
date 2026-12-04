# TEST ADDENDUM of a planted test (hand-made records for the table maker)

NOT the rules of the experiment: the plan of a root that the planted tests made for themselves (FEW_DEV_ROOT). Nothing in it is a result.

<!-- PLAN-JSON-BEGIN -->
```json
{
 "tests": [
  "hand"
 ],
 "inits": {
  "hand": [
   "scratch",
   "A",
   "B",
   "C",
   "D"
  ]
 },
 "ks": {
  "hand": [
   5,
   1,
   20
  ]
 },
 "draws": [
  0,
  1,
  2
 ],
 "net": "unet",
 "steps": {
  "1": 500,
  "5": 600,
  "20": 1000
 },
 "window_px": 64,
 "batch": 4,
 "lr_scratch": 0.002,
 "lr_finetune": 0.0003,
 "seed_base": 100,
 "threads": 1,
 "pretraining_seed": 0,
 "primary": {
  "hand": "dice"
 },
 "scored_ids": {
  "hand": [
   "v1",
   "v2"
  ]
 },
 "draw_ids": {
  "hand": {
   "1": [
    [
     "t100"
    ],
    [
     "t110"
    ],
    [
     "t120"
    ]
   ],
   "5": [
    [
     "t500",
     "t501",
     "t502",
     "t503",
     "t504"
    ],
    [
     "t510",
     "t511",
     "t512",
     "t513",
     "t514"
    ],
    [
     "t520",
     "t521",
     "t522",
     "t523",
     "t524"
    ]
   ],
   "20": [
    [
     "t2000",
     "t2001",
     "t2002",
     "t2003",
     "t2004",
     "t2005",
     "t2006",
     "t2007",
     "t2008",
     "t2009",
     "t20010",
     "t20011",
     "t20012",
     "t20013",
     "t20014",
     "t20015",
     "t20016",
     "t20017",
     "t20018",
     "t20019"
    ],
    [
     "t2010",
     "t2011",
     "t2012",
     "t2013",
     "t2014",
     "t2015",
     "t2016",
     "t2017",
     "t2018",
     "t2019",
     "t20110",
     "t20111",
     "t20112",
     "t20113",
     "t20114",
     "t20115",
     "t20116",
     "t20117",
     "t20118",
     "t20119"
    ],
    [
     "t2020",
     "t2021",
     "t2022",
     "t2023",
     "t2024",
     "t2025",
     "t2026",
     "t2027",
     "t2028",
     "t2029",
     "t20210",
     "t20211",
     "t20212",
     "t20213",
     "t20214",
     "t20215",
     "t20216",
     "t20217",
     "t20218",
     "t20219"
    ]
   ]
  }
 },
 "weights_sha256": {
  "hand": {
   "A": "sha-of-A",
   "B": "sha-of-B",
   "C": "sha-of-C",
   "D": "sha-of-D"
  }
 },
 "zero_shot_threshold": {
  "hand": {
   "A": 0.5,
   "B": 0.5,
   "C": 0.5,
   "D": 0.5
  }
 },
 "floors": {
  "hand": 0.01
 },
 "pair_floors": {
  "hand|C|A": null
 },
 "well_above": {
  "hand": 0.04
 }
}
```
<!-- PLAN-JSON-END -->
