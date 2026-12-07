- It is held three ways: by the commit (`git rev-parse HEAD`), by a clean tree
  (`git --no-optional-locks status --porcelain` prints nothing; without that option `git status`
  may write the index file of the checkout, which lies in the package's repository), and by one
  digest over the 52 files of its package source:
  `@@SHA_GROWER@@`. That digest is made in
  `S/wt/eyes_8afc4d2/src` by
  `LC_ALL=C find vivarium_eye_vessels -type f | LC_ALL=C sort | LC_ALL=C xargs sha256sum | sha256sum`.
- It is read only. Every process that reads it runs `/opt/vev/bin/python -B`, so that no
  compiled file is written into it. It is never moved to another commit. A `__pycache__` folder
  under its source changes the digest and stops the gate.
- Every sentence about an eye of the step says "grown by the package at commit 8afc4d2". If the
  development branch later grows other bytes for a seed, the eyes of the step are still those of
  this commit.
- The description of a network also names a version of the package, and that version is not the
  grower's. The grower's code writes what the installation in `/opt/vev` records: an
  installation in place of the main checkout, version `0.1.dev26+g76810c3c6` when this text was
  written. The grower is held by its commit and its digest, and not by that version (3.4, 3.5).
