# TEST ADDENDUM of a planted test (the harness's pilot records again (the plan's own sizes))

NOT the rules of the experiment: the plan of a root that the planted tests made for themselves (FEW_DEV_ROOT). Nothing in it is a result.

<!-- PLAN-JSON-BEGIN -->
```json
{
 "tests": [
  "giarratano",
  "octa500_3m"
 ],
 "inits": {
  "giarratano": [
   "scratch",
   "kreitner"
  ],
  "octa500_3m": [
   "scratch",
   "kreitner"
  ]
 },
 "ks": {
  "giarratano": [
   1,
   5
  ],
  "octa500_3m": [
   1,
   5
  ]
 },
 "draws": [
  0
 ],
 "net": "unet",
 "steps": {
  "1": 500,
  "5": 600
 },
 "window_px": 64,
 "batch": 4,
 "lr_scratch": 0.002,
 "lr_finetune": 0.0003,
 "seed_base": 100,
 "threads": 1,
 "pretraining_seed": 0,
 "primary": {
  "giarratano": "dice",
  "octa500_3m": "dice"
 },
 "scored_ids": {
  "giarratano": [
   "22",
   "23",
   "24",
   "25",
   "26",
   "27",
   "28",
   "29",
   "30"
  ],
  "octa500_3m": [
   "10441",
   "10442",
   "10443",
   "10444",
   "10445",
   "10446",
   "10447",
   "10448",
   "10449",
   "10450"
  ]
 },
 "draw_ids": {
  "giarratano": {
   "1": [
    [
     "1"
    ]
   ],
   "5": [
    [
     "15",
     "16",
     "19",
     "4",
     "8"
    ]
   ]
  },
  "octa500_3m": {
   "1": [
    [
     "10374"
    ]
   ],
   "5": [
    [
     "10304",
     "10314",
     "10360",
     "10375",
     "10405"
    ]
   ]
  }
 },
 "weights_sha256": {
  "giarratano": {
   "kreitner": "3154280e8766be76cae61d7d133584790a1486187f0af1337b28ced65c5755e6"
  },
  "octa500_3m": {
   "kreitner": "bbee08153cc599e06f2f4fb481c07502943495d827d9b9eb1dd9e6102deda779"
  }
 },
 "zero_shot_threshold": {
  "giarratano": {
   "kreitner": 0.5
  },
  "octa500_3m": {
   "kreitner": 0.55
  }
 },
 "floors": {
  "giarratano": 0.01,
  "octa500_3m": 0.01
 },
 "pair_floors": {},
 "well_above": {
  "giarratano": 0.04,
  "octa500_3m": 0.04
 }
}
```
<!-- PLAN-JSON-END -->
