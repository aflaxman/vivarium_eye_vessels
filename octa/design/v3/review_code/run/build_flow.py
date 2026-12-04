import os, sys
from pathlib import Path
import grow
grow.CACHE = Path(os.environ["REVIEW"]) / "work" / "cache"
import assemble as A
A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix=sys.argv[1], flow=True)
