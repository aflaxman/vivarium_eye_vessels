"""pictures_table.py : the measures on pictures as a table (medians over the pictures of a column): real, sprouts as delivered, v1, now"""
import json
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
P = json.load(open(R + "measured.json"))["measures_on_pictures (work/lookr.py; codes of the twig and the continuity experiments and of the sprouts designer, none a judge's; octa/round3/render_v1)"]
rows = [("spread of line brightness between crossings (V)", "superficial", "spread_V"), ("vessels that stand out per circle", "superficial", "stand_out"),
        ("closed share of the dark ground at 15 mm/mm2 of line", "superficial", "closed_share_at_15"), ("largest connected piece over all line at 15 mm/mm2", "superficial", "largest_piece_at_15"),
        ("alignment between strands, blocks of 300 um, at 14 mm/mm2", "superficial", "alignment_between_300_at_14"), ("share of the line in links at 14 mm/mm2", "superficial", "share_in_links_at_14"),
        ("bright centres of the deep slab per mm2", "deep", "bright_centres_per_mm2"), ("deep slab: closed share of the dark ground at 15 mm/mm2 of line", "deep", "deep_closed_share_at_15"),
        ("deep slab: alignment between strands, blocks of 300 um, at 14 mm/mm2", "deep", "deep_alignment_between_300_at_14"), ("deep slab: share of the line in links at 14 mm/mm2", "deep", "deep_share_in_links_at_14")]
def cell(label, dev, slab, form, key):
    v = P.get(label, {}).get(f"{dev} {slab} form {form}", {})
    if key not in v:
        return "n/a"
    return f"{v[key]:.2f}" if key == "stand_out" else f"{v[key]:.1f}" if key == "bright_centres_per_mm2" else f"{v[key]:.3f}"
for dev, name in (("triton_3mm", "Topcon Triton (real: OCTAGON, 16 healthy scans)"), ("plex_3mm", "Zeiss PLEX Elite (real: AROMA, 16 scans graded Good, training folders; the renderer has no loss for this device, so its form loss is its form all)")):
    print(f"\n**{name}**\n")
    print("| Measure | real | sprouts as delivered, form all / loss (eyes 6001, 6002) | v1, form all / loss (eyes 6001, 6002) | now, form all / loss (eyes 6001 to 6004) | now through the probe, form all / loss (eye 6001 without drawn pieces under 15 or 20 um and without the nerve fibre bed) |")
    print("|---|---|---|---|---|---|")
    for title, slab, key in rows:
        print(f"| {title} | {cell('real', dev, slab, 'all', key)} | " + " | ".join(f"{cell(l, dev, slab, 'all', key)} / {cell(l, dev, slab, 'loss', key)}" for l in ("sprouts", "v1", "final", "probe")) + " |")
