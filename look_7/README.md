# Work in progress, 31 December 2026

- `package_in_progress.patch`: the package on the development branch (034ba141) with new forms of the camera, all off by default. Not finished: numbers, documents and some tests are to follow.
- `trial_camera_over_package_in_progress.patch`: three more rules on trial (removal of projections by the measured upper picture, a smoothing of its own for the deep slab, a flicker that leans to dips).
- `trial_layouts_and_first_camera.patch`: trial constants of the layout of the deep bed, against the package.
- `cameras/`, `layouts/`: the numbers of the versions. `tools/`: programs that draw and measure.

No picture of a real scan, nothing traced or averaged from one, and no numbers of single scans are here.
- `real3d/`: programs that hold the scan in depth against one real raw volume (doi:10.6084/m9.figshare.30334420.v1, not included): the fine vessels (`weave.py`), the shadows below wide vessels and the movement of rows (`shade.py`, `path.py`, `under2.py`), and the third 3D training test with its plan (`make.py`, `make2.py`, `net.py`, `read.py`, `read2.py`). Paths say SCRATCH where the working directory stood. No weights, no scans.

