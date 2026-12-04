# Addendum of a planted test: the runner is the harness's training of a simulated set

A root of a test of the code; no result of the experiment.

<!-- PLAN-JSON-BEGIN -->
```json
{
 "tests": [
  "giarratano"
 ],
 "roots": [
  "U"
 ],
 "set_of_test": {
  "giarratano": "g1_units_svc"
 },
 "policy": {
  "giarratano": "all"
 },
 "seeds": [
  0
 ],
 "net": "unet",
 "steps": 2000,
 "batch": 4,
 "lr": 0.002,
 "threads": 1,
 "window_px": {
  "giarratano": 88
 },
 "primary": {
  "giarratano": "dice"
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
  ]
 },
 "threshold_ids": {
  "giarratano": [
   "1",
   "2",
   "3",
   "4",
   "5",
   "6",
   "7",
   "8",
   "9",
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
   "21"
  ]
 },
 "extra_thresholds": [
  0.002,
  0.005,
  0.01,
  0.02,
  0.03,
  0.04,
  0.96,
  0.97,
  0.98,
  0.99,
  0.995,
  0.998
 ],
 "fingerprints": {
  "U": {
   "g1_units_svc": "02cec451f016bcd3ef47eec7a7fc4463"
  }
 },
 "floors": {
  "giarratano": 0.01
 },
 "pairs": [],
 "sets_dir": "sets",
 "near_reference_floors": 2.0,
 "keep_weights": false
}
```
<!-- PLAN-JSON-END -->
