# TEST ADDENDUM (the real plan with three plants: two draws of Giarratano k = 1 and one SHA-256); nothing of the experiment

<!-- PLAN-JSON-BEGIN -->
```json
{
 "first_addendum_sha256": "83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b",
 "tests": [
  "rose1_svc",
  "giarratano"
 ],
 "inits": {
  "rose1_svc": [
   "scratch",
   "nullcurves",
   "kreitner",
   "g1s_units_svc",
   "r2_units_all_svc"
  ],
  "giarratano": [
   "scratch",
   "nullcurves",
   "kreitner",
   "g1_units_svc",
   "g1_sprouts_svc"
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
  "20": 1000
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
   "what": "the first test's own constants, made again here",
   "steps_factor": 1,
   "lr_scratch": 0.002,
   "lr_pretrained": 0.0003
  },
  "rate": {
   "what": "RATE: a saved network continued at the rate of training from scratch; its run from scratch is the base one",
   "steps_factor": 1,
   "lr_scratch": null,
   "lr_pretrained": 0.002
  },
  "long": {
   "what": "LONG: the first test's rates for four times the steps, from scratch and from a saved network",
   "steps_factor": 4,
   "lr_scratch": 0.002,
   "lr_pretrained": 0.0003
  },
  "slow": {
   "what": "SLOW (control): from scratch at the rate of a saved network, the first test's steps",
   "steps_factor": 1,
   "lr_scratch": 0.0003,
   "lr_pretrained": null
  }
 },
 "blocks": [
  {
   "name": "rose1_svc k20: base scratch, RATE, SLOW",
   "test": "rose1_svc",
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
     "g1s_units_svc"
    ],
    [
     "rate",
     "r2_units_all_svc"
    ],
    [
     "slow",
     "scratch"
    ]
   ]
  },
  {
   "name": "giarratano k20: base scratch, RATE, SLOW",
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
     "rate",
     "g1_sprouts_svc"
    ],
    [
     "slow",
     "scratch"
    ]
   ]
  },
  {
   "name": "rose1_svc k20: LONG",
   "test": "rose1_svc",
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
     "g1s_units_svc"
    ],
    [
     "long",
     "r2_units_all_svc"
    ]
   ]
  },
  {
   "name": "rose1_svc k1: base scratch, RATE",
   "test": "rose1_svc",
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
     "g1s_units_svc"
    ],
    [
     "rate",
     "r2_units_all_svc"
    ]
   ]
  },
  {
   "name": "giarratano k1: base scratch, RATE",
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
    ],
    [
     "rate",
     "g1_sprouts_svc"
    ]
   ]
  }
 ],
 "planted": [
  [
   "base",
   "rose1_svc",
   20,
   0,
   "scratch"
  ],
  [
   "base",
   "rose1_svc",
   20,
   0,
   "g1s_units_svc"
  ],
  [
   "base",
   "giarratano",
   1,
   0,
   "kreitner"
  ]
 ],
 "primary": {
  "rose1_svc": "dice",
  "giarratano": "dice"
 },
 "scored_ids": {
  "rose1_svc": [
   "train_26",
   "train_27",
   "train_28",
   "train_29",
   "train_30"
  ],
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
  ]
 },
 "draw_ids": {
  "rose1_svc": {
   "1": [
    [
     "07"
    ],
    [
     "13"
    ],
    [
     "25"
    ]
   ],
   "20": [
    [
     "02",
     "04",
     "05",
     "07",
     "08",
     "09",
     "10",
     "11",
     "12",
     "13",
     "14",
     "15",
     "16",
     "17",
     "20",
     "21",
     "22",
     "23",
     "24",
     "25"
    ],
    [
     "01",
     "02",
     "03",
     "04",
     "05",
     "06",
     "07",
     "08",
     "10",
     "11",
     "12",
     "13",
     "15",
     "16",
     "17",
     "18",
     "19",
     "20",
     "21",
     "23"
    ],
    [
     "01",
     "03",
     "04",
     "05",
     "08",
     "09",
     "10",
     "11",
     "12",
     "13",
     "14",
     "15",
     "16",
     "18",
     "19",
     "21",
     "22",
     "23",
     "24",
     "25"
    ]
   ]
  },
  "giarratano": {
   "1": [
    [
     "22"
    ],
    [
     "31"
    ],
    [
     "9"
    ]
   ],
   "20": [
    [
     "1",
     "10",
     "11",
     "12",
     "13",
     "15",
     "16",
     "17",
     "18",
     "19",
     "2",
     "20",
     "21",
     "3",
     "4",
     "5",
     "6",
     "7",
     "8",
     "9"
    ],
    [
     "1",
     "10",
     "11",
     "12",
     "13",
     "14",
     "15",
     "16",
     "17",
     "18",
     "19",
     "20",
     "21",
     "3",
     "4",
     "5",
     "6",
     "7",
     "8",
     "9"
    ],
    [
     "1",
     "10",
     "11",
     "12",
     "13",
     "14",
     "15",
     "17",
     "18",
     "19",
     "2",
     "20",
     "21",
     "3",
     "4",
     "5",
     "6",
     "7",
     "8",
     "9"
    ]
   ]
  }
 },
 "weights_sha256": {
  "rose1_svc": {
   "nullcurves": "0000000000000000000000000000000000000000000000000000000000000000",
   "kreitner": "f33a3cf0aa28520fe8afc4ba429f474794912e4b4f967da2c945cd454c3f2ef2",
   "g1s_units_svc": "b9ca6fc28041ce341e81eb0bfdf67d715aa314aecfa09ac4f38439472b2812ae",
   "r2_units_all_svc": "83f86562702f69a99995f6619bdf5fb017f498dec7250d76038540b2f7ae1192"
  },
  "giarratano": {
   "nullcurves": "3347c19bf25df8e19be9925b69cdfc51fa686811d0a0f2b6b74a03b419c83096",
   "kreitner": "3154280e8766be76cae61d7d133584790a1486187f0af1337b28ced65c5755e6",
   "g1_units_svc": "4bea00e1f81602d764bdc48ad7ef83883ad8bd5240cd6cc1b9bc0048d25dee1b",
   "g1_sprouts_svc": "c476b58c25dafd36c19dae5cca79eb09007c0eb4503b0d930e3735efabd5f771"
  }
 },
 "floors": {
  "rose1_svc": 0.01,
  "giarratano": 0.01
 },
 "pair_floors": {},
 "well_above": {
  "rose1_svc": 0.04,
  "giarratano": 0.04
 },
 "chance_of_a_cell": 0.211
}
```
<!-- PLAN-JSON-END -->
