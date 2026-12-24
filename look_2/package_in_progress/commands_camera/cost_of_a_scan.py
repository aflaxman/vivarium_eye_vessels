"""Seconds and megabytes of a scan of 3 mm with its labels, of one field with side trees, in a process of its own: the scene, the acquisition, what the scan
could show and the labels, as a data set takes them. cost_of_a_scan.py PREFIX [looks_max=N] [one_border] [plex_3mm]
one_border: the deep slab begins where the superficial one ends, which leaves the labels one pair of maps less."""
import resource

from common import *

def mark(name):
    with open("/proc/self/status") as status:
        return next(float(line.split()[1]) for line in status if line.startswith(name)) / 1024.0


device = presets.PRESETS["plex_3mm" if "plex_3mm" in sys.argv[2:] else "plex_3mm_matched"]
for word in sys.argv[2:]:
    if word.startswith("looks_max="):
        device = dataclasses.replace(device, looks_max=float(word.split("=")[1]))
    if word == "one_border":
        deep = dataclasses.replace(device.slabs["deep"], top=device.slabs["superficial"].bottom)
        device = dataclasses.replace(device, slabs={**device.slabs, "deep": deep})


def step_of(what, call):
    began, busy = time.perf_counter(), time.process_time()
    found = call()
    print(f"  {what:12s} {time.perf_counter() - began:6.2f} s, {time.process_time() - busy:6.2f} s of work; peak so far {mark('VmHWM:'):6.0f} MB", flush=True)
    return found


net = interchange.load(sys.argv[1])
print(f"{sys.argv[1]}, {device.name} {sys.argv[2:]}, looks_max {device.looks_max}, load {open('/proc/loadavg').read().split()[0]}")
scene = step_of("scene", lambda: scene_of(net, device))
print(f"  {scene.counts['segments_in_field']:,} pieces; {int(scene.occupied.sum())} cells with lumen")
for seed in (1, 2):
    shot = step_of(f"scan {seed}", lambda: acq.acquire(scene, seed, Acquisition()))
    step_of("shown", lambda: truth.shown(scene, shot, -4, 64))
    step_of("labels", lambda: lab.labels(scene, shot))
print(f"  kept for beams {scene.cached_nbytes / 2**20:.0f} MB; unseen lumen {({k: round(v, 3) for k, v in shot.record['counts']['lumen_unseen'].items()})}")
