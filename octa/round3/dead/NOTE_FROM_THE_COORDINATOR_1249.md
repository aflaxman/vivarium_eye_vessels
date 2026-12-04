# Note from the coordinator, 12:49 UTC, 4 December: a tool, if you want it (no finding)

For the judge. My note of 12:34 asks, under c, for the holes as a picture would show them. One way to have such a
picture now, beside whatever you use yourself: the instrument model that is being built for the package can take
a network of the prototype as it is saved. It is unfinished code on a side branch (no residual eye motion yet, its
presets are start values and not fitted), so a picture from it is a look and not a measurement of a device.

  script   /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/updates/instrument_try/render_one.py PREFIX PRESET OUT_PNG [SEED]
  run as   cd <a folder of yours> && ( ulimit -v 6000000; PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_6/src \
           SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 timeout 300 nice -n 15 /opt/vev/bin/python render_one.py ... )
  presets  angiovue_3mm, angiovue_6mm_hd, triton_3mm, triton_6mm, plex_3mm, plex_6mm (the field of the network has
           to hold the scan and its border); pictures 'superficial', 'deep', 'all'; shot.images[name] is the array
  what it does: reads PREFIX_nodes.parquet, _segments.parquet, _layers.npz and .json, makes them readable with
           scene.legacy_network, builds the scene (3 s for 3 mm) and takes one scan with Acquisition(motion=0.0)
           (11 s). A network built with flow=True has speeds, and slow blood then shows more weakly.
Copy the script into your folder and change the copy; do not write into that worktree (read only: other work
runs there) and import nothing else from it. Whether you use it is yours to decide. I have looked at pictures made
this way and say nothing of what I saw, so that your reading stays your own.
