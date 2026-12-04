
**The reach of a displacement in a scan out of focus** (new; the reviews of the built core found the
gap). The 8 A-scans of the fine grid beyond the field are counted for the beam of the preset, whose
filter ends 5 to 7 fine pixels from its centre: 24 fine pixels of displacement then stay inside the grid.
A defocus widens the beam: at the 20 um that the randomiser draws at most its filter ends 15 (A3), 11
(A6), 16 (T3), 9 (T6), 15 (P3) and 13 (P6) fine pixels out, and a B-scan displaced by 24 would read up
to 7 fine pixels beyond the grid, where everything is 0. So the limit of the sum above is not the
constant 24 but

    reach = min(24, 4 x `A_SCANS_BEYOND` - int(4 s + 0.5))      s: the sigma of the beam of the scan along its
                                                                wider axis, fine pixels (3.4); int(4 s + 0.5)
                                                                is where its filter ends

fine pixels per axis (`motion.reach_px(preset, beam_um)`): 24 for every scan in focus, and 17, 21, 16, 23,
17 and 19 (A3 to P6) at a defocus of 20 um, which is still more than the largest single step of an event
(`offset_um`: 12 fine pixels on A3 and P3, 8 on A6, 10 on P6, 5 on T3, 2.6 on T6). The grid and the border
of 2.1 stay as built. Where the limit cuts a displacement the
record says so (`limited`: the number of A-scan lines whose offset was cut). T-A13 has a displaced,
defocused line at the edge of a field.
