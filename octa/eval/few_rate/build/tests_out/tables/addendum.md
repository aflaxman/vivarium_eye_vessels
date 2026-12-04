# TEST ADDENDUM (hand-made records for the table maker); nothing of the experiment

<!-- PLAN-JSON-BEGIN -->
```json
{
 "first_addendum_sha256": "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff",
 "tests": [
  "giarratano"
 ],
 "inits": {
  "giarratano": [
   "scratch",
   "nullcurves",
   "kreitner",
   "g1_units_svc"
  ]
 },
 "draws": [
  0,
  1,
  2
 ],
 "net": "unet",
 "steps": {
  "1": 20,
  "20": 40
 },
 "window_px": 64,
 "batch": 4,
 "lr_scratch": 0.002,
 "lr_finetune": 0.0003,
 "seed_base": 100,
 "threads": 1,
 "pretraining_seed": 0,
 "variants": {
  "base": {
   "what": "b",
   "steps_factor": 1,
   "lr_scratch": 0.002,
   "lr_pretrained": 0.0003
  },
  "rate": {
   "what": "r",
   "steps_factor": 1,
   "lr_scratch": null,
   "lr_pretrained": 0.002
  },
  "long": {
   "what": "l",
   "steps_factor": 4,
   "lr_scratch": 0.002,
   "lr_pretrained": 0.0003
  },
  "slow": {
   "what": "s",
   "steps_factor": 1,
   "lr_scratch": 0.0003,
   "lr_pretrained": null
  }
 },
 "blocks": [
  {
   "name": "k20",
   "test": "giarratano",
   "k": 20,
   "cells": [
    [
     "base",
     "scratch"
    ],
    [
     "rate",
     "nullcurves"
    ],
    [
     "rate",
     "kreitner"
    ],
    [
     "rate",
     "g1_units_svc"
    ],
    [
     "slow",
     "scratch"
    ]
   ]
  },
  {
   "name": "k20 long",
   "test": "giarratano",
   "k": 20,
   "cells": [
    [
     "long",
     "scratch"
    ],
    [
     "long",
     "nullcurves"
    ],
    [
     "long",
     "kreitner"
    ],
    [
     "long",
     "g1_units_svc"
    ]
   ]
  },
  {
   "name": "k1",
   "test": "giarratano",
   "k": 1,
   "cells": [
    [
     "base",
     "scratch"
    ],
    [
     "rate",
     "nullcurves"
    ],
    [
     "rate",
     "kreitner"
    ],
    [
     "rate",
     "g1_units_svc"
    ]
   ]
  }
 ],
 "planted": [
  [
   "base",
   "giarratano",
   20,
   0,
   "kreitner"
  ]
 ],
 "primary": {
  "giarratano": "dice"
 },
 "scored_ids": {
  "giarratano": [
   "22",
   "23"
  ]
 },
 "draw_ids": {
  "giarratano": {
   "1": [
    [
     "1"
    ],
    [
     "2"
    ],
    [
     "3"
    ]
   ],
   "20": [
    [
     "1",
     "2"
    ],
    [
     "2",
     "3"
    ],
    [
     "1",
     "3"
    ]
   ]
  }
 },
 "weights_sha256": {
  "giarratano": {
   "nullcurves": "nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn",
   "kreitner": "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
   "g1_units_svc": "gggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggg"
  }
 },
 "floors": {
  "giarratano": 0.01
 },
 "pair_floors": {},
 "well_above": {
  "giarratano": 0.04
 },
 "chance_of_a_cell": 0.211
}
```
<!-- PLAN-JSON-END -->
