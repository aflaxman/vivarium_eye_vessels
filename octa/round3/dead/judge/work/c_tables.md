# The rule tests, the break tests and the spot checks (code/jd_csum.py)


## The text against the code: tables held against each other (code/jd_cols.py)

| comparison | nodes: md5 equal / every column equal (rows) | segments: md5 equal / every shared column equal (rows) / columns only in one | layer file equal |
|---|---|---|---|
| bytes_e6701_f3 | True / True (120871) | True / True (126816) / [] | True |
| bytes_e6702_f6 | True / True (343180) | True / True (359792) / [] | True |
| bytes_e6801_m4 | True / True (192916) | True / True (202489) / [] | True |
| bytes_e6802_d45 | True / True (157781) | True / True (164286) / [] | True |
| bytes_e6803_m4 | True / True (184397) | True / True (193572) / [] | True |
| bytes_e6921_f3 | True / True (122092) | True / True (128023) / [] | True |
| copy_leave_vs_prototype_probe_e6001_f3 | True / True (130754) | False / True (137809) / ['mended'] | True |
| copy_leave_vs_prototype_probe_e6001_f6 | True / True (384154) | False / True (404912) / ['mended'] | True |
| copy_leave_vs_prototype_probe_e6002_f3 | True / True (121461) | False / True (127655) / ['mended'] | True |
| copy_switched_back_vs_prototype_e6002_f3 | True / True (137179) | False / True (143623) / ['mended'] | True |
| copy_vs_prototype_bound1_e6001_f3 | True / True (130754) | False / True (137809) / ['mended'] | True |
| copy_vs_prototype_bound1_e6001_f6 | True / True (384154) | False / True (404912) / ['mended'] | True |
| copy_vs_prototype_bound1_e6002_f3 | True / True (121461) | False / True (127655) / ['mended'] | True |
| delivered_vs_copy_e6001_f3 | True / True (130754) | True / True (137809) / [] | True |
| delivered_vs_copy_e6001_f6 | True / True (384154) | True / True (404912) / [] | True |
| delivered_vs_copy_e6002_f3 | True / True (121461) | True / True (127655) / [] | True |
| delivered_vs_textalone_e6001_f3 | True / True (130754) | True / True (137809) / [] | True |
| delivered_vs_textalone_e6001_f6 | True / True (384154) | True / True (404912) / [] | True |
| delivered_vs_textalone_e6002_f3 | True / True (121461) | True / True (127655) / [] | True |
| delivered_vs_textedge_e6001_f3 | True / True (130754) | True / True (137809) / [] | True |
| delivered_vs_textedge_e6001_f6 | True / True (384154) | True / True (404912) / [] | True |
| delivered_vs_textedge_e6002_f3 | True / True (121461) | True / True (127655) / [] | True |

## C1: copies and text

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| asis0_e6002_f3 | [0.0, 0.0]; 3.0; 1.0 | 12.71; 447.1 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.412 | [42, 1]; 0 | - |
| copy_e6001_f3 | [0.0, 0.0]; 3.0; 1.0 | 12.8; 391.1 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.558 | [57, 0]; 0 | - |
| copy_e6001_f6 | [0.0, 0.0]; 6.0; 1.0 | 29.41; 589.5 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.73 | [113, 34]; 0 | - |
| copy_e6002_f3 | [0.0, 0.0]; 3.0; 1.0 | 11.59; 367.9 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.965 | [44, 1]; 0 | - |
| orderalone_e6001_f3 | [0.0, 0.0]; 3.0; 1.0 | 12.69; 391.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.558 | [57, 0]; 0 | - |
| orderalone_e6001_f6 | [0.0, 0.0]; 6.0; 1.0 | 29.63; 586.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.73 | [113, 34]; 0 | - |
| orderalone_e6002_f3 | [0.0, 0.0]; 3.0; 1.0 | 11.91; 374.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 13, 'mm': 0.1395511143669719, 'by_bed': {'1': 0.1396}}; 0.952 | [44, 1]; 0 | - |
| p10_e6001_f3 | [0.0, 0.0]; 3.0; 1.0 | 12.1; 389.9 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.558 | [57, 0]; 0 | - |
| p10_e6001_f6 | [0.0, 0.0]; 6.0; 1.0 | 24.05; 584.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.73 | [113, 34]; 0 | - |
| p10_e6002_f3 | [0.0, 0.0]; 3.0; 1.0 | 10.75; 384.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.965 | [44, 1]; 0 | - |
| probe05_e6001_f3 | [0.0, 0.0]; 3.0; 1.0 | 13.56; 389.1 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.558 | [57, 0]; 0 | - |
| probe05_e6001_f6 | [0.0, 0.0]; 6.0; 1.0 | 26.95; 578.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.73 | [113, 34]; 0 | - |
| probe05_e6002_f3 | [0.0, 0.0]; 3.0; 1.0 | 13.39; 392.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 13, 'mm': 0.1395511143669719, 'by_bed': {'1': 0.1396}}; 0.952 | [44, 1]; 0 | - |
| switched_e6002_f3 | [0.0, 0.0]; 3.0; 1.0 | 12.89; 449.5 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.412 | [42, 1]; 0 | - |
| textalone_e6001_f3 | [0.0, 0.0]; 3.0; 1.0 | 11.62; 408.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.558 | [57, 0]; 0 | - |
| textalone_e6001_f6 | [0.0, 0.0]; 6.0; 1.0 | 26.17; 616.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.73 | [113, 34]; 0 | - |
| textalone_e6002_f3 | [0.0, 0.0]; 3.0; 1.0 | 12.16; 381.9 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.965 | [44, 1]; 0 | - |
| textedge_e6001_f3 | [0.0, 0.0]; 3.0; 1.0 | 13.44; 403.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.558 | [57, 0]; 0 | - |
| textedge_e6001_f6 | [0.0, 0.0]; 6.0; 1.0 | 26.8; 611.4 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.73 | [113, 34]; 0 | - |
| textedge_e6002_f3 | [0.0, 0.0]; 3.0; 1.0 | 11.08; 372.5 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.965 | [44, 1]; 0 | - |

## C1: hash seeds

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| h1_e6701_f3 | [0.0, 0.0]; 3.0; 1.0 | 9.79; 365.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.228 | [68, 4]; 0 | - |
| h1_e6702_f6 | [0.0, 0.0]; 6.0; 1.0 | 21.89; 570.9 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.813 | [115, 32]; 0 | - |
| h1_e6801_m4 | [0.5, 0.0]; 4.0; 1.0 | 15.21; 469.1 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.214 | [91, 25]; 0 | - |
| h1_e6802_d45 | [4.856, 0.584]; 4.5; 1.0 | 13.43; 449.4 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.691 | [104, 52]; 52 | - |
| h1_e6803_m4 | [0.5, 0.0]; 4.0; 1.0 | 14.17; 453.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.384 | [107, 27]; 0 | - |
| h1_e6921_f3 | [0.0, 0.0]; 3.0; 1.0 | 11.07; 369.9 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.85 | [77, 3]; 0 | - |
| h4242_e6701_f3 | [0.0, 0.0]; 3.0; 1.0 | 10.06; 376.4 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.228 | [68, 4]; 0 | - |
| h4242_e6702_f6 | [0.0, 0.0]; 6.0; 1.0 | 23.3; 570.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.813 | [115, 32]; 0 | - |
| h4242_e6801_m4 | [0.5, 0.0]; 4.0; 1.0 | 12.35; 466.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.214 | [91, 25]; 0 | - |
| h4242_e6802_d45 | [4.856, 0.584]; 4.5; 1.0 | 16.44; 449.5 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.691 | [104, 52]; 52 | - |
| h4242_e6803_m4 | [0.5, 0.0]; 4.0; 1.0 | 16.35; 455.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.384 | [107, 27]; 0 | - |
| h4242_e6921_f3 | [0.0, 0.0]; 3.0; 1.0 | 10.95; 371.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.85 | [77, 3]; 0 | - |

## C1: halos

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| halo0.6_e6701_f3 | [0.0, 0.0]; 3.0; 0.6 | 9.57; 331.1 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.228 | [65, 3]; 0 | [126816, 126816] / [0, 0] / [5, 5] / {'deep': [0, 10]} / 46.62428222338111 ; FIELD PROPER: [0, 0] / [0, 0] |
| halo0.6_e6801_m4 | [0.5, 0.0]; 4.0; 0.6 | 12.21; 438.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.214 | [72, 14]; 0 | [202489, 202489] / [0, 0] / [0, 0] / {} / None |
| halo0.6_e6803_m4 | [0.5, 0.0]; 4.0; 0.6 | 12.76; 426.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.384 | [79, 10]; 0 | [193572, 193572] / [0, 0] / [0, 0] / {} / None |
| halo0.6_e6921_f3 | [0.0, 0.0]; 3.0; 0.6 | 8.21; 327.9 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.85 | [69, 2]; 0 | [128019, 128023] / [11, 15] / [15, 15] / {'deep': [26, 30]} / 73.54808538068424 ; FIELD PROPER: [0, 0] / [0, 0] |
| halo0.8_e6701_f3 | [0.0, 0.0]; 3.0; 0.8 | 9.89; 349.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.228 | [65, 0]; 0 | [126816, 126816] / [0, 0] / [0, 0] / {} / None |
| halo0.8_e6801_m4 | [0.5, 0.0]; 4.0; 0.8 | 12.16; 448.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.214 | [85, 17]; 0 | [202489, 202489] / [0, 0] / [0, 0] / {} / None |
| halo0.8_e6803_m4 | [0.5, 0.0]; 4.0; 0.8 | 14.58; 434.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.384 | [78, 19]; 0 | [193572, 193572] / [0, 0] / [0, 0] / {} / None |
| halo0.8_e6921_f3 | [0.0, 0.0]; 3.0; 0.8 | 9.82; 354.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.85 | [64, 1]; 0 | [128023, 128023] / [0, 0] / [0, 0] / {} / None |
| halo1.5_e6701_f3 | [0.0, 0.0]; 3.0; 1.5 | 15.82; 436.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.228 | [77, 4]; 0 | [126816, 126816] / [0, 0] / [0, 0] / {} / None |
| halo1.5_e6801_m4 | [0.5, 0.0]; 4.0; 1.5 | 17.86; 529.1 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.214 | [118, 42]; 0 | [202489, 202489] / [0, 0] / [0, 0] / {} / None |
| halo1.5_e6803_m4 | [0.5, 0.0]; 4.0; 1.5 | 24.36; 524.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.384 | [124, 38]; 0 | [193572, 193572] / [0, 0] / [0, 0] / {} / None |
| halo1.5_e6921_f3 | [0.0, 0.0]; 3.0; 1.5 | 16.15; 427.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.85 | [79, 3]; 0 | [128023, 128023] / [0, 0] / [0, 0] / {} / None |

## C2: a patch at the edges

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| cut1.5_e6801_p | [1.948, -2.07]; 3.0; 1.0 | 11.23; 369.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.129 | [78, 28]; 0 | [115696, 115696] / [0, 0] / [0, 0] / {} / None |
| cut1.5_e6803_p | [3.02, 2.0]; 3.0; 1.0 | 8.52; 348.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 15 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.854 | [113, 45]; 32 | [94585, 94585] / [0, 0] / [0, 0] / {} / None |
| cut1.9_e6801_p | [2.348, -2.07]; 3.0; 1.0 | 10.21; 365.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.861 | [78, 28]; 0 | [114242, 114242] / [0, 0] / [0, 0] / {} / None |
| cut1.9_e6803_p | [3.42, 2.0]; 3.0; 1.0 | 10.66; 349.1 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 19 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.384 | [112, 44]; 34 | [92278, 92278] / [0, 0] / [0, 0] / {} / None |
| cut2.45_e6801_p | [2.898, -2.07]; 3.0; 1.0 | 10.77; 357.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.483 | [74, 30]; 0 | [110686, 110686] / [0, 0] / [0, 0] / {} / None |
| cut2.45_e6803_p | [3.97, 2.0]; 3.0; 1.0 | 9.04; 346.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 21 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.064 | [101, 43]; 34 | [88710, 88710] / [0, 0] / [0, 0] / {} / None |
| cut2.9_e6801_p | [3.348, -2.07]; 3.0; 1.0 | 9.01; 353.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.327 | [72, 31]; 0 | [107241, 107241] / [0, 0] / [0, 0] / {} / None |
| cut2.9_e6803_p | [4.42, 2.0]; 3.0; 1.0 | 7.95; 356.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 21 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.909 | [104, 45]; 34 | [85112, 85112] / [0, 0] / [0, 0] / {} / None |
| cut_-1.9_0_e6801_p | [-1.452, -2.07]; 3.0; 1.0 | 10.66; 371.5 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.136 | [65, 2]; 0 | - |
| cut_-1.9_0_e6803_p | [-0.38, 2.0]; 3.0; 1.0 | 10.12; 357.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.366 | [67, 3]; 0 | - |
| cut_0_-2.9_e6801_p | [0.448, -4.97]; 3.0; 1.0 | 7.82; 346.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.577 | [51, 13]; 0 | - |
| cut_0_-2.9_e6803_p | [1.52, -0.9]; 3.0; 1.0 | 10.59; 366.5 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.764 | [110, 38]; 0 | - |
| cut_0_1.9_e6801_p | [0.448, -0.17]; 3.0; 1.0 | 11.39; 367.4 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.98 | [56, 6]; 0 | - |
| cut_0_1.9_e6803_p | [1.52, 3.9]; 3.0; 1.0 | 8.45; 354.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.107 | [64, 16]; 0 | - |
| cutref_e6801_p | [2.348, -2.07]; 5.0; 1.0 | 17.65; 503.5 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 10 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.83 | [128, 55]; 19 | - |
| cutref_e6803_p | [3.42, 2.0]; 5.0; 1.0 | 16.49; 501.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 42 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.206 | [131, 46]; 42 | - |

## C2: the fovea at the edges

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| z1.9_e6702_z | [1.9, 0.0]; 3.0; 1.0 | 9.26; 362.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.952 | [99, 50]; 0 | [113728, 113728] / [0, 0] / [0, 0] / {} / None |
| z1.9_e6927_z | [1.9, 0.0]; 3.0; 1.0 | 16.74; 375.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.668 | [94, 23]; 0 | [128173, 128173] / [0, 0] / [0, 0] / {} / None |
| z2.6_e6702_z | [2.6, 0.0]; 3.0; 1.0 | 9.41; 354.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 4 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.054 | [111, 58]; 22 | [103923, 103923] / [0, 0] / [0, 0] / {} / None |
| z2.6_e6927_z | [2.6, 0.0]; 3.0; 1.0 | 10.31; 363.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.697 | [107, 41]; 7 | [121589, 121589] / [0, 0] / [0, 0] / {} / None |
| z2.9_e6702_z | [2.9, 0.0]; 3.0; 1.0 | 10.11; 341.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 21 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.042 | [113, 58]; 37 | [98945, 98945] / [0, 0] / [0, 0] / {} / None |
| z2.9_e6927_z | [2.9, 0.0]; 3.0; 1.0 | 12.29; 350.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 5 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.688 | [107, 35]; 14 | [115753, 115753] / [0, 0] / [0, 0] / {} / None |
| zref_e6702_z | [1.9, 0.0]; 5.0; 1.0 | 17.24; 506.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 21 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.746 | [133, 59]; 37 | - |
| zref_e6927_z | [1.9, 0.0]; 5.0; 1.0 | 18.92; 521.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 5 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.708 | [139, 37]; 14 | - |

## C2: the edge of the tissue

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| edge_e6802_tc | [-3.6, 3.2]; 3.0; 1.0 | 12.75; 347.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.124 | [68, 8]; 0 | - |
| edge_e6802_td | [0.8, -4.0]; 3.0; 1.0 | 10.78; 336.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.11 | [66, 14]; 0 | - |
| edge_e6802_tl | [-4.3, 0.0]; 3.0; 1.0 | 9.02; 350.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.865 | [70, 4]; 0 | - |
| edge_e6802_tu | [0.8, 4.0]; 3.0; 1.0 | 9.87; 346.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.779 | [52, 2]; 0 | - |
| edgebefore_e6802_tc | [-3.6, 3.2]; 3.0; 1.0 | 9.6; 311.4 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.124 | [68, 8]; 0 | - |
| edgebefore_e6802_td | [0.8, -4.0]; 3.0; 1.0 | 14.7; 313.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.11 | [66, 14]; 0 | - |
| edgebefore_e6802_tl | [-4.3, 0.0]; 3.0; 1.0 | 9.25; 321.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.865 | [70, 3]; 0 | - |
| edgebefore_e6802_tu | [0.8, 4.0]; 3.0; 1.0 | 11.84; 321.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.779 | [52, 2]; 0 | - |

## C2: tiles of a 12 mm field

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| tile_e6803_mm | [-3.0, -3.0]; 6.0; 1.0 | 20.32; 533.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.882 | [76, 17]; 0 | - |
| tile_e6803_mp | [-3.0, 3.0]; 6.0; 1.0 | 21.26; 539.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.082 | [74, 9]; 0 | - |
| tile_e6803_pm | [3.0, -3.0]; 6.0; 1.0 | 28.3; 530.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 4 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.094 | [136, 49]; 17 | - |
| tile_e6803_pp | [3.0, 3.0]; 6.0; 1.0 | 22.85; 536.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 38 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.032 | [139, 49]; 42 | - |

## C3: without sleeves

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| nosleeve_e6701_m4 | [0.5, 0.0]; 4.0; 1.0 | 26.53; 423.1 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.212 | [54, 1]; 0 | - |
| nosleeve_e6801_m4 | [0.5, 0.0]; 4.0; 1.0 | 14.54; 414.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.205 | [81, 25]; 0 | - |
| nosleeve_e6803_m4 | [0.5, 0.0]; 4.0; 1.0 | 20.64; 407.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | - | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.316 | [94, 25]; 0 | - |

## C3: spot checks on shaping eyes

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| spotafter_e6911_m4 | [0.5, 0.0]; 4.0; 1.0 | 28.11; 465.7 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.151 | [89, 30]; 0 | - |
| spotafter_e6916_f6 | [0.0, 0.0]; 6.0; 1.0 | 33.73; 564.9 | [0, 0.0] / [0, 0.0] / [240, 2.492] | 0.7651; 2.4924; 3 places of drawn veins only | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.956 | [90, 21]; 0 | - |
| spotbefore_e6911_m4 | [0.5, 0.0]; 4.0; 1.0 | 24.73; 490.6 | [386, 4.125] / [636, 6.776] / [636, 6.776] | 0.6217; 3.0857; one node of a live vessel | [45, 4.137] / 0 / 0 / 0 | {'pieces': 557, 'mm': 6.234165063698234, 'by_bed': {'1': 6.1951, '4': 0.0391}}; 0.789 | [89, 29]; 0 | - |
| spotbefore_e6916_f6 | [0.0, 0.0]; 6.0; 1.0 | 43.3; 579.9 | [0, 0.0] / [0, 0.0] / [240, 2.492] | 0.7651; 2.4924; 3 places of drawn veins only | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.956 | [90, 20]; 0 | - |

## C3: fields away from the macula

| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |
|---|---|---|---|---|---|---|---|---|
| far_e6701_pa | [-3.0, 2.0]; 3.0; 1.0 | 20.09; 365.3 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.866 | [61, 6]; 0 | - |
| far_e6701_pc | [2.6, 3.0]; 3.0; 1.0 | 17.25; 353.9 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.623 | [112, 59]; 1 | - |
| far_e6702_pa | [-3.0, 2.0]; 3.0; 1.0 | 21.55; 354.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.693 | [57, 4]; 0 | - |
| far_e6702_pc | [2.6, 3.0]; 3.0; 1.0 | 17.71; 353.4 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.545 | [104, 59]; 1 | - |
| far_e6801_pa | [-3.0, 2.0]; 3.0; 1.0 | 32.79; 370.0 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.641 | [55, 1]; 0 | - |
| far_e6801_pc | [2.6, 3.0]; 3.0; 1.0 | 22.0; 352.6 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 3 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.675 | [107, 49]; 11 | - |
| far_e6802_pa | [-3.0, 2.0]; 3.0; 1.0 | 15.56; 356.1 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.752 | [68, 5]; 0 | - |
| far_e6802_pc | [2.6, 3.0]; 3.0; 1.0 | 11.27; 353.8 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.605 | [112, 56]; 1 | - |
| far_e6803_pa | [-3.0, 2.0]; 3.0; 1.0 | 17.66; 358.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.059 | [58, 2]; 0 | - |
| far_e6803_pc | [2.6, 3.0]; 3.0; 1.0 | 15.56; 351.4 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.724 | [96, 46]; 2 | - |
| far_e6804_pa | [-3.0, 2.0]; 3.0; 1.0 | 14.66; 365.5 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 1.386 | [58, 1]; 0 | - |
| far_e6804_pc | [2.6, 3.0]; 3.0; 1.0 | 11.68; 341.2 | [0, 0.0] / [0, 0.0] / [0, 0.0] | none | [0, 0.0] / 0 / 0 / 0 | {'pieces': 0, 'mm': 0.0, 'by_bed': {}}; 0.763 | [113, 52]; 2 | - |

## The same bytes from fresh processes with other hash seeds

- e6701_f3: hash seeds ['0', '1', '4242']: nodes, segments and layer file the same bytes: True
- e6702_f6: hash seeds ['0', '1', '4242']: nodes, segments and layer file the same bytes: True
- e6801_m4: hash seeds ['0', '1', '4242']: nodes, segments and layer file the same bytes: True
- e6802_d45: hash seeds ['0', '1', '4242']: nodes, segments and layer file the same bytes: True
- e6803_m4: hash seeds ['0', '1', '4242']: nodes, segments and layer file the same bytes: True
- e6921_f3: hash seeds ['0', '1', '4242']: nodes, segments and layer file the same bytes: True

## The removal alone on graphs cut inside a box built with a halo of 1.5 mm (pieces of what is saved decided otherwise; a cut of 0.5 mm is the default box)

- halo1.5_e6701_f3: cut 0.3 mm inside (a halo of 1.2 mm left): 0 pieces, 0.0 mm ; cut 0.5 mm inside (a halo of 1.0 mm left): 0 pieces, 0.0 mm ; cut 0.7 mm inside (a halo of 0.8 mm left): 0 pieces, 0.0 mm ; cut 0.9 mm inside (a halo of 0.6 mm left): 0 pieces, 0.0 mm ; cut 1.1 mm inside (a halo of 0.4 mm left): 0 pieces, 0.0 mm 
- halo1.5_e6801_m4: cut 0.3 mm inside (a halo of 1.2 mm left): 0 pieces, 0.0 mm ; cut 0.5 mm inside (a halo of 1.0 mm left): 0 pieces, 0.0 mm ; cut 0.7 mm inside (a halo of 0.8 mm left): 0 pieces, 0.0 mm ; cut 0.9 mm inside (a halo of 0.6 mm left): 0 pieces, 0.0 mm ; cut 1.1 mm inside (a halo of 0.4 mm left): 0 pieces, 0.0 mm 
- halo1.5_e6803_m4: cut 0.3 mm inside (a halo of 1.2 mm left): 0 pieces, 0.0 mm ; cut 0.5 mm inside (a halo of 1.0 mm left): 0 pieces, 0.0 mm ; cut 0.7 mm inside (a halo of 0.8 mm left): 0 pieces, 0.0 mm ; cut 0.9 mm inside (a halo of 0.6 mm left): 0 pieces, 0.0 mm ; cut 1.1 mm inside (a halo of 0.4 mm left): 0 pieces, 0.0 mm 
- halo1.5_e6921_f3: cut 0.3 mm inside (a halo of 1.2 mm left): 0 pieces, 0.0 mm ; cut 0.5 mm inside (a halo of 1.0 mm left): 0 pieces, 0.0 mm ; cut 0.7 mm inside (a halo of 0.8 mm left): 0 pieces, 0.0 mm ; cut 0.9 mm inside (a halo of 0.6 mm left): 0 pieces, 0.0 mm ; cut 1.1 mm inside (a halo of 0.4 mm left): 0 pieces, 0.0 mm 

## Same tissue of the C queues (second judge's same_tissue.py)

| pair | region | pieces (each way) | without the same piece | another lumen (largest um) | another label | by bed (without, other lumen) | farthest inside the edge um |
|---|---|---|---|---|---|---|---|
| cut1.5_e6801_p | saved | [115696, 115696] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| cut1.5_e6803_p | saved | [94585, 94585] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| cut1.9_e6801_p | saved | [114242, 114242] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| cut1.9_e6803_p | saved | [92278, 92278] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| cut2.45_e6801_p | saved | [110686, 110686] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| cut2.45_e6803_p | saved | [88710, 88710] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| cut2.9_e6801_p | saved | [107241, 107241] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| cut2.9_e6803_p | saved | [85112, 85112] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo0.6_e6701_f3 | saved | [126816, 126816] | [0, 0] | [5, 5] (0.028705339396821808) | [0, 0] | {'deep': [0, 10]} | 46.62428222338111 |
| halo0.6_e6701_f3 | field | [79786, 79786] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo0.6_e6801_m4 | saved | [202489, 202489] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo0.6_e6803_m4 | saved | [193572, 193572] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo0.6_e6921_f3 | saved | [128019, 128023] | [11, 15] | [15, 15] (1.4130675256768428) | [0, 0] | {'deep': [26, 30]} | 73.54808538068424 |
| halo0.6_e6921_f3 | field | [80816, 80816] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo0.8_e6701_f3 | saved | [126816, 126816] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo0.8_e6801_m4 | saved | [202489, 202489] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo0.8_e6803_m4 | saved | [193572, 193572] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo0.8_e6921_f3 | saved | [128023, 128023] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo1.5_e6701_f3 | saved | [126816, 126816] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo1.5_e6801_m4 | saved | [202489, 202489] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo1.5_e6803_m4 | saved | [193572, 193572] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| halo1.5_e6921_f3 | saved | [128023, 128023] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| oldhalo0.6_e6701_f3 | saved | [126963, 126963] | [0, 0] | [5, 5] (0.028705339396821808) | [0, 0] | {'deep': [0, 10]} | 46.62428222338111 |
| oldhalo0.6_e6701_f3 | field | [79846, 79846] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| oldhalo0.6_e6921_f3 | saved | [128019, 128023] | [11, 15] | [15, 15] (1.4130675256768428) | [0, 0] | {'deep': [26, 30]} | 73.54808538068424 |
| oldhalo0.6_e6921_f3 | field | [80816, 80816] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| tiles_e6803_mm_mp | saved | [39432, 39432] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| tiles_e6803_mm_pm | saved | [36653, 36653] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| tiles_e6803_pp_mm | saved | [2615, 2615] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| tiles_e6803_pp_mp | saved | [38390, 38390] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| tiles_e6803_pp_pm | saved | [35348, 35348] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| z1.9_e6702_z | saved | [113728, 113728] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| z1.9_e6927_z | saved | [128173, 128173] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| z2.6_e6702_z | saved | [103923, 103923] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| z2.6_e6927_z | saved | [121589, 121589] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| z2.9_e6702_z | saved | [98945, 98945] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
| z2.9_e6927_z | saved | [115753, 115753] | [0, 0] | [0, 0] (0) | [0, 0] | {} | None |
