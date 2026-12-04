"""Write a variant file: mkvar.py NAME 'NOTE' 'PLEXUS_JSON' ['GEOMETRY_JSON'] -> variants/NAME.json"""
import json
import sys
from pathlib import Path

name, note, plexus = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
geometry = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
path = Path(__file__).resolve().parent.parent / "variants" / f"{name}.json"
path.write_text(json.dumps({"name": name, "note": note, "plexus": plexus, "geometry": geometry}, indent=1) + "\n")
print(path.name, json.dumps(plexus), json.dumps(geometry))
