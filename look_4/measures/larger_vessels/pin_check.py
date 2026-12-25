import sys, dataclasses
sys.path[:0]=["tests","src"]
import test_retina_lines as t
bed=t.bed_of_the_tissue(); print(t.digest(bed)[:12]); c=dict(bed.counts); c.pop("across_gaps"); print(t.digest(dataclasses.replace(bed,counts=c))[:12])
