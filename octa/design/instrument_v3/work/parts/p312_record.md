### 3.12 The record of a shot

`shot.record` holds, under these keys (as built; the entries of the parts that are not built yet hold
what they hold when nothing of the kind happened, so that the labels can be written against the final
layout): `preset` (its name) and `preset_changes` (the fields in which it differs from the preset of that
name, in plain values; all fields for a preset of another name); `seed`; `acquisition` (the settings, as
a dict); `beam_um`; `plateau_gain` (the unit V of the shot) and `white`; `network` (`seed`, `anat` and
`traits` of the description of the network, as copies); `volumes`, for each volume `fast_axis` ("x" or
"y"), `events` (line, kind, strength or gain, width, step in um, hold), `offset_px` and `offset_um` (the
displacement of every B-scan, along x and along y, in fine pixels and in um) and `blinks`; `strips`
(axis, line, step, hold); the maps on the grid of the A-scans `reflectance_log10` (and, from package 6,
`reflectance_parts`: signal, vignette, tilt, floaters), `rise` (bright lines), `line_gain` (dark lines),
`blink`, `displacement_um` (largest over the volumes, strips included), `doubling_um` (two volumes:
distance between the places the two volumes took for an A-scan); by slab the masks `replica`,
`replica_left`, `removed_flow`; and `counts`: the `lumen_fraction` of each slab, `lumen_outside_slabs`
(the share of the lumen under the beam, summed over A-scans and cells, that lies in none of the slabs
asked for; a slab that is only computed for the white of the device does not count as asked for),
`lumen_unseen` (the share of the lumen of each slab that no A-scan sees, 3.7; on a device with two
volumes the mean of the shares of the volumes), `segments_without_speed`, `segments_with_speed_0`.
Package C adds `forms` (`look_law`, `speckle_pairs`, `looks_rule`, `speckle_depth_um`, `looks_max`,
`tail_by_calibre_um`: what the picture was made with, also where the preset has its defaults), and
package 7 `limited` (3.5).
