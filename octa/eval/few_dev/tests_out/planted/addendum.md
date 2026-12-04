# TEST ADDENDUM of a planted test (a leak planted on synthetic pictures)

NOT the rules of the experiment: the plan of a root that the planted tests made for themselves (FEW_DEV_ROOT). Nothing in it is a result.

<!-- PLAN-JSON-BEGIN -->
```json
{
 "tests": [
  "planted"
 ],
 "inits": {
  "planted": [
   "scratch",
   "noise",
   "leak"
  ]
 },
 "ks": {
  "planted": [
   2,
   4
  ]
 },
 "draws": [
  0,
  1,
  2
 ],
 "net": "unet",
 "steps": {
  "2": 30,
  "4": 30
 },
 "window_px": 64,
 "batch": 4,
 "lr_scratch": 0.002,
 "lr_finetune": 0.0003,
 "seed_base": 100,
 "threads": 1,
 "pretraining_seed": 0,
 "primary": {
  "planted": "dice"
 },
 "scored_ids": {
  "planted": [
   "v00",
   "v01",
   "v02",
   "v03"
  ]
 },
 "draw_ids": {
  "planted": {
   "2": [
    [
     "p02",
     "p03"
    ],
    [
     "p02",
     "p04"
    ],
    [
     "p01",
     "p02"
    ]
   ],
   "4": [
    [
     "p01",
     "p02",
     "p03",
     "p07"
    ],
    [
     "p00",
     "p02",
     "p03",
     "p06"
    ],
    [
     "p00",
     "p01",
     "p03",
     "p06"
    ]
   ]
  }
 },
 "weights_sha256": {
  "planted": {
   "noise": "99ca4fb0bd88a8ac3cc15e4566c064bf476e95d64a627b49e67e3b981854a7ec",
   "leak": "ad9a983e236d69e968a34fdb914f4618c1743065ed4398af9640ed804081fe48"
  }
 },
 "zero_shot_threshold": {
  "planted": {
   "noise": 0.5,
   "leak": 0.5
  }
 },
 "floors": {
  "planted": 0.01
 },
 "pair_floors": {},
 "well_above": {
  "planted": 0.04
 }
}
```
<!-- PLAN-JSON-END -->
