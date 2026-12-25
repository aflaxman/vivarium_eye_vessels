"""The upper pictures of folders of haze_net.py as prints: python ups.py FOLDER ..."""
import sys, glob, os; os.environ["LOOK2_SRC"]="/dev/shm/look2/tree_d89/src"; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p","/dev/shm/look2/tree_d89/src","/dev/shm/look2"]
import numpy as np
from PIL import Image
from numbers14 import as_print
for d in sys.argv[1:]:
    for f in sorted(glob.glob(d+"/pk_???.export.png")): Image.fromarray(as_print(np.asarray(Image.open(f)))).save(f.replace(".export.png",".png"))
    print(d,len(glob.glob(d+"/pk_???.png")))
