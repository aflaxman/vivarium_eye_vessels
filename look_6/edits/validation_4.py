new = [
("| dark middle: width, mm | 1.46 to 1.78 | 1.39 to 1.63 | 1.37 to 1.71 |", "1.34 to 1.70"),
("| ridges up to 80 um inside the rim, mm per mm^2 | 1.0 to 1.3 | 0.5 to 0.9 | 0.5 to 1.1 |", "0.4 to 0.9"),
("| ridges up to 60 um outside the rim | 9.7 to 11.1 | 10.1 to 11.7 | 9.8 to 11.4 |", "9.5 to 11.7"),
("| ridges 150 to 300 um outside | 12.1 to 13.1 | 11.9 to 13.8 | 12.3 to 13.7 |", "12.0 to 13.5"),
("| brightness of the ridges up to 60 um outside the rim, over the mean of the field | 1.22 to 1.46 | 1.36 to 1.61 | 1.36 to 1.56 |", "1.32 to 1.57"),
("| the same 500 to 900 um outside | 1.60 to 1.79 | 1.61 to 1.69 | 1.60 to 1.71 |", "1.61 to 1.70"),
("| turn of a ridge over 60 um, median, 0.4 mm and more from the rim, degrees | 11.9 to 13.6 | 12.6 to 15.3 | 12.1 to 14.8 |", "12.4 to 14.6"),
("| ridges 500 to 900 um outside: whether they run with the rim (1) or across it (-1) | 0.19 to 0.31 | 0.19 to 0.33 | 0.02 to 0.24 |", "0.04 to 0.21"),
("| share of the places on a ridge from which it goes on for 200 um without a break | 0.33 to 0.41 | 0.31 to 0.44 | 0.36 to 0.49 |", "0.36 to 0.48"),
("| places where ridges gather, per mm^2 | 0.8 to 1.5 | 0.6 to 1.9 | 0.5 to 2.4 |", "1.1 to 2.1"),
("| the strongest of these places: how well the ridges about it run to one point (1 all of them, 0 by chance) | 0.35 to 0.40 | 0.37 to 0.44 | 0.30 to 0.46 |", "0.34 to 0.44"),
("| the eighth of them by that strength | 0.28 to 0.31 | 0.27 to 0.32 | 0.26 to 0.31 |", "0.25 to 0.31"),
("| ridges 50 to 80 um from such a place: how far they run towards it (1 all of them, 0 by chance) | 0.24 to 0.32 | 0.24 to 0.38 | 0.10 to 0.38 |", "0.19 to 0.39"),
("| the same 80 to 120 um from it | 0.30 to 0.37 | 0.27 to 0.36 | 0.28 to 0.35 |", "0.31 to 0.38"),
("| ridges that a circle of 50 um about such a place crosses | 3.2 to 4.2 | 3.3 to 4.7 | 3.2 to 4.7 |", "3.7 to 4.3"),
("| the same, a circle of 200 um | 10.0 to 13.0 | 10.0 to 13.7 | 10.8 to 14.0 |", "11.0 to 13.8"),
("| spread of the grey of the tissue 0.15 mm and more from the rim under a Gaussian of 0.3 mm, over its mean | 0.045 to 0.106 | 0.032 to 0.042 | 0.025 to 0.037 |", "0.025 to 0.039"),
("| likeness of the finest structure to that of the superficial picture, inside the dark middle, a correlation | -0.02 to 0.09 | -0.02 to 0.06 | -0.04 to 0.10 |", "-0.04 to 0.09"),
("| grains of the dark middle above the 80th percentile of its greys: length over width | 1.74 to 1.86 | 1.72 to 1.78 | 1.73 to 1.83 |", "1.72 to 1.83"),
("| the same grains, per mm^2 | 360 to 393 | 345 to 399 | 360 to 399 |", "360 to 400"),
]
E = [(old, old.rsplit(" | ", 1)[0] + " | " + value + " |") for old, value in new]
E += [("much, 0.030 of its mean for 0.065.", "much, 0.031 of its mean for 0.065.")]
