"""The exact numbers of every entry as runs [first, last] (both ends included), so that whoever
merges the lists need not take the span of a list of single seeds for a range.

An entry whose numbers are 'a' or 'a to b' has the one run of its span. Every other entry is named
here by its text. `HOW` says for the few entries whose runs are not the whole truth why not.
"""

import re


def singles(*numbers: int) -> list[list[int]]:
    found: list[list[int]] = []
    for number in sorted(set(numbers)):
        if found and number == found[-1][1] + 1:
            found[-1][1] = number
        else:
            found.append([number, number])
    return found


def scans(eyes: range, factor: int, last: int, other: dict[int, int] | None = None) -> list[list[int]]:
    other = other or {}
    return [[factor * eye, factor * eye + other.get(eye, last)] for eye in eyes]


RUNS: dict[str, list[list[int]]] = {
    "6007, 6008": [[6007, 6008]],
    "100 e + q for e in 6001..6008, q in 0..5 (600100 to 600805; 48 numbers)": scans(range(6001, 6009), 100, 5),
    "100 e + q for e in 7001..7006, q in 0..5 (700100 to 700605; 36 numbers)": scans(range(7001, 7007), 100, 5),
    "100 e + q for e in 6201..6208, q in 0..5 (620100 to 620805; 48 numbers)": scans(range(6201, 6209), 100, 5),
    "0, 1, 2": [[0, 2]],
    "3, 4": [[3, 4]],
    "31 (second word of the key [eye, 31])": [[31, 31]],
    "1, 2": [[1, 2]],
    "8401 to 8430; 8451, 8452": [[8401, 8430], [8451, 8452]],
    "8111, 8112": [[8111, 8112]],
    "2001, 57": singles(57, 2001),
    "3011, 4242": singles(3011, 4242),
    "101, 102, 103 (Triton) and 201, 202, 203 (Zeiss)": [[101, 103], [201, 203]],
    "1, 2, 3": [[1, 3]],
    "7, 8": [[7, 8]],
    "4101 + i for tile i in 0..47, raised by 100 for each refused rendering (4101 to 4148; 4207; 4226 to 4726 in steps of 100)": [
        [4101, 4148],
        *singles(4207, 4226, 4326, 4426, 4526, 4626, 4726),
    ],
    "10 x seed + a for seed in 6001..6032, a in 0..3 (60010 to 60323; 128 numbers)": scans(range(6001, 6033), 10, 3),
    "0, 1 (2 for the null set and the earlier simulator)": [[0, 2]],
    "6201, 6202, 6301, 6302": [[6201, 6202], [6301, 6302]],
    "10 x seed + a for seed in 6301..6324, a in 0..4 (63010 to 63244)": scans(range(6301, 6325), 10, 3, {6322: 2, 6324: 4}),
    "10 x seed + a for seed in 6501..6524, a in 0..4 (65010 to 65244)": scans(range(6501, 6525), 10, 3, {6522: 2, 6524: 4}),
    "2001 to 2012, 101 to 108, 0, 7": [[0, 0], [7, 7], [101, 108], [2001, 2012]],
    "11, 103, 2001, 0, 7008, 7009, 204, 68 (with 6001 to 6008: eighteen eyes)": [
        *singles(0, 11, 68, 103, 204, 2001),
        [6001, 6008],
        [7008, 7009],
    ],
    "6701, 6702": [[6701, 6702]],
    "2001 to 2006; 2011, 2012": [[2001, 2006], [2011, 2012]],
    "6001 to 6008, 6101 to 6104, 6701, 6702, 6801 to 6804": [[6001, 6008], [6101, 6104], [6701, 6702], [6801, 6804]],
    "70, 238, 7": singles(7, 70, 238),
    "2026 to 2031; 3001 to 3004": [[2026, 2031], [3001, 3004]],
    "20261205, 20261206": [[20261205, 20261206]],
    "0 to 17, 2^63, 10^30": [[0, 17]],
    "15, 123456, 11, 202, 909, 4242, 101 to 108, 0, 41, 42, 97, 2718, 4096, 31415, 65536, 271828, 999983, "
    "20261128, 2147483647, 4294967295, 500, 777, 8675309": singles(
        15, 123456, 11, 202, 909, 4242, *range(101, 109), 0, 41, 42, 97, 2718, 4096, 31415, 65536, 271828,
        999983, 20261128, 2147483647, 4294967295, 500, 777, 8675309,
    ),
    "30000 to 30599; 40000 to 40399": [[30000, 30599], [40000, 40399]],
    "11, 202, 909, 4242 (panel 1); 5, 808, 1234, 2718, 31415 (panel 2); 7, 4096, 65537, 271828, 161803 (panel 3)": singles(
        11, 202, 909, 4242, 5, 808, 1234, 2718, 31415, 7, 4096, 65537, 271828, 161803
    ),
    "1013, 2237, 4099, 6007, 65539 (black and white); 31339, 161807, 271829 (arteries and veins)": singles(
        1013, 2237, 4099, 6007, 65539, 31339, 161807, 271829
    ),
    "5387, 86249, 919, 104743, 7927 (family v3b_g3); 6143, 99991, 1319, 7907, 15485863 (family supply_g3)": singles(
        5387, 86249, 919, 104743, 7927, 6143, 99991, 1319, 7907, 15485863
    ),
    "123456, 11, 202, 909, 4242, 15, 103, 8675309": singles(123456, 11, 202, 909, 4242, 15, 103, 8675309),
    "100 + k for frame k in 0..7 (100 to 107)": [[100, 107]],
    "11, 15, 31, 77, 202, 909, 4242, 86": singles(11, 15, 31, 77, 202, 909, 4242, 86),
    "1-40,77; 21, 22, 23 and 24, 25; 0-99; 0-9; 3; 2001-2004; 11,12": [[0, 99], [2001, 2004]],
    "7, 42, 909, 2024, 123456, 31, 77, 5150 (calibration); 11, 202, 909, 4242 (held out)": singles(
        7, 42, 909, 2024, 123456, 31, 77, 5150, 11, 202, 4242
    ),
    "6001, 1, 2 (and 3)": [[1, 3], [6001, 6001]],
    "0 to 2 (draws of E27, E27b, E27c); 0 to 5 (draws of E35)": [[0, 5]],
    "0, 1": [[0, 1]],
    "11, 2001, 103 (grown); 2001, 2002 (a data set)": [*singles(11, 103), [2001, 2002]],
    "57, 2001 (scans); 11, 2001 (a vessel data set)": singles(11, 57, 2001),
    "0, 1, 11, 2^63 + 1, 2^64 + 1, 10^30, 10^4299": [[0, 1], [11, 11]],
    "4, 3": [[3, 4]],
    "1 to 5; 11, 12; 101": [[1, 5], [11, 12], [101, 101]],
    "5, 50, 100000": singles(5, 50, 100000),
}

HOW = {
    "4101 + i for tile i in 0..47, raised by 100 for each refused rendering (4101 to 4148; 4207; 4226 to 4726 in steps of 100)": (
        "at least these: more tiles were rendered again with a seed raised by 100 than the texts name"
    ),
    "0 to 17, 2^63, 10^30": "exact below 2^53; the seeds 2^63 and 10^30 are not in the runs",
    "0, 1, 11, 2^63 + 1, 2^64 + 1, 10^30, 10^4299": "exact below 2^53; four larger seeds are not in the runs",
}


def runs_of(entry: dict[str, object]) -> tuple[list[list[int]], str]:
    text = str(entry["numbers"])
    if text in RUNS:
        runs = RUNS[text]
    elif re.fullmatch(r"\d+( to \d+)?", text):
        runs = [[int(entry["from"]), int(entry["to"])]]
    else:
        raise KeyError(f"no runs for the entry {text!r}")
    if min(run[0] for run in runs) != entry["from"] or max(run[1] for run in runs) != entry["to"]:
        raise ValueError(f"the runs of {text!r} do not span {entry['from']} to {entry['to']}")
    if any(run[0] > run[1] for run in runs):
        raise ValueError(f"a run of {text!r} is turned round")
    return [list(run) for run in runs], HOW.get(text, "exact")
