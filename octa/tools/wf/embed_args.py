"""Write a copy of a workflow script with the arguments of one of its launches written in.

Usage: embed_args.py SCRIPT ARGS_JSON OUT
ARGS_JSON is a file of args/ (an object with the key "args"). The copy reads ARGS where the script reads args, so
a resume needs no arguments typed again and every prompt is the one of the first launch.
"""
import json
import sys
from pathlib import Path

script, args_file, out = (Path(p) for p in sys.argv[1:4])
source = script.read_text()
args = json.loads(args_file.read_text())["args"]
end_of_meta = source.index("\n}\n", source.index("export const meta")) + 3
head, body = source[:end_of_meta], source[end_of_meta:]
count = body.count("args.")
body = body.replace("args.", "ARGS.")
out.write_text(head + "\nconst ARGS = " + json.dumps(args, indent=1, ensure_ascii=False) + "\n" + body)
print(f"{out.name}: {count} reads of args replaced; keys {sorted(args)}")
