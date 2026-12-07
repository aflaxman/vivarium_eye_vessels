"""Finding 1 made again on the function that decides the cuts: the harness of before
(followup/mend/before) and the harness as it stands. No queue is started."""
import json, os, sys, tempfile
from pathlib import Path

where = sys.argv[1]
sys.path.insert(0, where)
tmp = Path(tempfile.mkdtemp(prefix="cut_"))
os.environ["EXP3D_RUNS"] = str(tmp / "runs")
import run_queue

run_queue.BUDGET = tmp / "budget.txt"
found = {"harness": where}
if "least" in run_queue.decided_cut.__code__.co_varnames[:1]:
    found["no budget file, nothing asked"] = run_queue.decided_cut(0)
    found["no budget file, 3 cuts asked by hand"] = run_queue.decided_cut(3)
    (tmp / "budget.txt").write_text("0.01\n")
    found["a budget of 0.01 hours that appears afterwards"] = run_queue.decided_cut(0)
else:
    run_queue.write_first_start()
    found["no budget file at the first start"] = run_queue.decided_cut()
    found["a number of cuts can be asked by hand"] = False
    (tmp / "budget.txt").write_text("0.01\n")
    found["a budget of 0.01 hours that appears afterwards"] = run_queue.decided_cut()
    found["and the queue says"] = run_queue.budget_refusal()
print(json.dumps(found))
