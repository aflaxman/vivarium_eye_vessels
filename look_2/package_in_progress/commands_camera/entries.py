"""The entries of evidence of plex_3mm_matched at the places of its table, and those that say more than plex_3mm's."""
import sys

from vivarium_eye_vessels.octa.presets import _SET_ANEW, EVIDENCE

entries, plex = EVIDENCE["plex_3mm_matched"], EVIDENCE["plex_3mm"]
words = sys.argv[1:]
for place, entry in entries.items():
    if place in _SET_ANEW:
        if not words or place in words:
            print(place, "|", entry, "\n")
    elif place != "name" and entry != f"{plex[place]} Carried from plex_3mm.":
        print("MORE", place, "|", entry[-420:], "\n")
