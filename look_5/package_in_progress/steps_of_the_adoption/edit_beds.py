"""The new numbers of the beds, written into a tree: python edit_beds.py TREE"""
import sys,re; P=sys.argv[1]+"/src/vivarium_eye_vessels/retina/bed_params.py"; s=open(P).read()
NEW={"line_lumen":"1.05","line_lumen_sd":"0.06","line_lumen_tie":"0.92","middle_line_lumen":"0.84","deep_line_lumen_sd":"0.25","deep_line_wiggle_deg":"10.0","deep_line_wander_deg":"26.0","deep_line_wander_lengths":"(0.20, 0.45)","side_tree_arch":"0.6","side_tree_away":"0.12","side_tree_keep_um":"18.0","side_tree_every":"0.42","side_tree_every_branch":"0.50","side_tree_knee_powers":"(1.0, 1.07)","side_tree_rim_slope":"0.03"}
for k,v in NEW.items():
    m=re.findall(rf"^    {k}=(.*),$",s,flags=re.M); assert len(m)==1,(k,m); s=re.sub(rf"^    {k}=.*,$",f"    {k}={v},",s,flags=re.M); print(k,m[0],"->",v)
open(P,"w").write(s)
