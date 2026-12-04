# TEST ADDENDUM of a planted test (guards, rules changed after a record was made)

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
   "leak": "7aaeed1f3b238270beaca685b78b84db43a99dcff23b2cbdffff96c51b75fc82"
  }
 },
 "zero_shot_threshold": {
  "planted": {
   "leak": 0.5
  }
 },
 "floors": {
  "planted": 0.02
 },
 "pair_floors": {},
 "well_above": {
  "planted": 0.04
 }
}
```
<!-- PLAN-JSON-END -->
