# TEST ADDENDUM of a planted test (a rehearsal of the queue with its real job script (runs of 4 steps))

NOT the rules of the experiment: the plan of a root that the planted tests made for themselves (FEW_DEV_ROOT). Nothing in it is a result.

<!-- PLAN-JSON-BEGIN -->
```json
{
 "tests": [
  "giarratano",
  "rose1_dvc"
 ],
 "inits": {
  "giarratano": [
   "scratch",
   "kreitner"
  ],
  "rose1_dvc": [
   "scratch",
   "g1_units_dvc"
  ]
 },
 "ks": {
  "giarratano": [
   1
  ],
  "rose1_dvc": [
   5
  ]
 },
 "draws": [
  0,
  1,
  2
 ],
 "net": "unet",
 "steps": {
  "1": 4,
  "5": 4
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
  "rose1_dvc": "cl_f1"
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
  "rose1_dvc": [
   "train_26",
   "train_27",
   "train_28",
   "train_29",
   "train_30"
  ]
 },
 "draw_ids": {
  "giarratano": {
   "1": [
    [
     "1"
    ],
    [
     "11"
    ],
    [
     "9"
    ]
   ]
  },
  "rose1_dvc": {
   "5": [
    [
     "01",
     "09",
     "14",
     "22",
     "24"
    ],
    [
     "02",
     "03",
     "04",
     "20",
     "25"
    ],
    [
     "08",
     "09",
     "13",
     "14",
     "25"
    ]
   ]
  }
 },
 "weights_sha256": {
  "giarratano": {
   "kreitner": "3154280e8766be76cae61d7d133584790a1486187f0af1337b28ced65c5755e6"
  },
  "rose1_dvc": {
   "g1_units_dvc": "3c30f6622f0896d2853017aef312c500ef2e740ad40d63ec57cdc1d9dd1bdfc6"
  }
 },
 "zero_shot_threshold": {
  "giarratano": {
   "kreitner": 0.5
  },
  "rose1_dvc": {
   "g1_units_dvc": 0.85
  }
 },
 "floors": {
  "giarratano": 0.01,
  "rose1_dvc": 0.03
 },
 "pair_floors": {},
 "well_above": {
  "giarratano": 0.04,
  "rose1_dvc": null
 }
}
```
<!-- PLAN-JSON-END -->
