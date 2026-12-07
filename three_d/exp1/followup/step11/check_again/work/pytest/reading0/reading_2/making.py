"""A made-up making of the reading, number 2, for tests of the harness."""
import argparse
import json
import pathlib
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--runs")
parser.add_argument("--out")
args = parser.parse_args()
planted = pathlib.Path(args.runs) / "what_making_2_gives.json"
rows = {"S1": {"word": "pass", "mean": 0.25}}
if planted.exists():
    rows = json.loads(planted.read_text())
if rows == "an error":
    sys.exit("a made-up error of making 2")
if rows != "nothing":
    pathlib.Path(args.out).write_text(rows if isinstance(rows, str) else json.dumps(rows))
