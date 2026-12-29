"""new_queue.py OLD NEW TREE : a queue like /dev/shm/d/q_OLD for another state of the package: every job of it with the folders rows_, measured_, watch_, numbers_ of the letter NEW in the place of OLD, and the tree TREE in the place of tree_final. Nothing of the old queue is changed."""
import os, re, sys
old, new, tree = sys.argv[1:4]; a, b = f"/dev/shm/d/q_{old}/done", f"/dev/shm/d/q_{new}"
for d in ("todo", "doing", "done", "log"): os.makedirs(f"{b}/{d}")
for d in ("rows", "measured", "watch", "numbers"): os.makedirs(f"/dev/shm/d/{d}_{new}", exist_ok=True)
for f in sorted(os.listdir(a)):
    t = open(f"{a}/{f}").read(); t = re.sub(rf"/dev/shm/d/(rows|measured|watch|numbers)_{old}\b", rf"/dev/shm/d/\1_{new}", t).replace("/dev/shm/d/tree_final", tree); open(f"{b}/todo/{f}", "w").write(t)
print(len(os.listdir(f"{b}/todo")), "jobs in", b)
