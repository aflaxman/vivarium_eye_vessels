"""A table of the build records of one folder of networks: per field what the bed made, the ears, the nerve head, the check of ways.

    python tab.py DIR [DIR ...]"""
import json, sys
from pathlib import Path

for folder in sys.argv[1:]:
    print("==", folder)
    for path in sorted(Path(folder).glob("*.build.json")):
        name = path.name[: -len(".build.json")]
        meta_path = Path(folder) / f"{name}.json"
        if not meta_path.exists():
            continue
        rec = json.loads(path.read_text())
        g = json.loads(meta_path.read_text())["growth"]
        n = g["nfl"]
        st, ears, check, head, tips, links = n["length_in_what_is_saved_step_by_step"], n.get("ears", {}), n.get("check_of_ways", {}), n.get("nerve_head", {}), n.get("tips", {}), n.get("links", {})
        hs = head.get("length_step_by_step", {})
        on_head = ears.get("on_the_nerve_head", {})
        made = n["made"]["length_in_what_is_saved_mm"]
        print(f"{name:22s} made/asked {st['bed_made_over_asked']:.3f} cap {st.get('capillaries_on_ears_mm', st.get('capillaries_after_the_removal_mm'))} joins {st.get('joins_on_ears_mm', st.get('joins_after_the_removal_mm'))} links {made['links']:.1f} ties {made.get('ties', 0) + made.get('ties_of_tips', 0):.1f}"
              f" | no ear {100 * ears.get('share_of_the_bed_on_no_ear_in_what_is_saved', float('nan')):.1f}% | check: bed {check.get('pieces_of_the_bed_on_no_way')} anchors {check.get('pieces_of_links_and_ties_on_no_way')}"
              f" left by others in saved {check.get('in_what_is_saved_mm', 0):.2f} mm, still dead {check.get('still_on_no_way_in_what_is_saved', {}).get('mm', 0):.2f} mm"
              f" | {rec['seconds_make']} s (bed {rec.get('seconds_nfl')}) {rec['peak_memory_mb']} MB")
        if head.get("places_on_the_head"):
            asked = hs.get("asked_by_rule_2_2_in_what_is_saved_mm", 0)
            bed = hs.get("capillaries_on_ears_mm", 0) + hs.get("joins_on_ears_mm", 0)
            print(f"{'':22s} head: places {head['places_on_the_head']} ties {head['ties']} made {ears.get('ties_made')} | bed on the head {bed:.1f} mm of {asked:.1f} asked ({bed / max(asked, 1e-9):.2f}) ties {hs.get('ties_mm')} mm | on no ear {100 * on_head.get('share_on_no_ear', 0):.1f}%"
                  f" | tips bare {tips.get('bare_tips_in_the_built_box')} given {tips.get('tips_given_a_tie')} left {tips.get('tips_left_bare_in_the_built_box')} (head {tips.get('left_bare_on_the_nerve_head')})")
