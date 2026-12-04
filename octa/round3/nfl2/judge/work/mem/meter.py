import resource, runpy, sys
script, args = sys.argv[1], sys.argv[2:]
sys.argv = [script] + args
try:
    runpy.run_path(script, run_name="__main__")
finally:
    print("PEAK_RSS_MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), script, file=sys.stderr)
