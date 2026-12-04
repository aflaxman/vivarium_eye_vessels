| left out because | files | MB |
|---|---|---|
| kind of file not copied (.png) | 49121 | 2911.8 |
| environment, cache or nested repository | 29005 | 0.0 |
| folder of downloads, third-party code, an environment or restricted data | 25275 | 9908.3 |
| table whose name does not say it is a summary | 13293 | 342.8 |
| a data file named after a real data set | 3355 | 48.0 |
| kind of file not copied (.npz) | 1951 | 1508.8 |
| kind of file not copied (.out) | 1635 | 3.5 |
| a data file with ROSE in its path | 1284 | 15.7 |
| kind of file not copied (.err) | 931 | 0.0 |
| kind of file not copied (.parquet) | 878 | 4192.3 |
| kind of file not copied (.pkl) | 434 | 3668.7 |
| kind of file not copied (.npy) | 377 | 537.2 |
| kind of file not copied (.pt) | 329 | 134.4 |
| a link | 285 | 0.0 |
| tables file over the size limit | 229 | 333.3 |
| kind of file not copied (.dropped) | 221 | 0.0 |
| named by the review | 165 | 9.4 |
| kind of file not copied (no suffix) | 100 | 0.0 |
| kind of file not copied (.measured) | 76 | 0.0 |
| kind of file not copied (.done) | 50 | 0.0 |
| measured on the raw volume: only code and prose are copied | 49 | 0.4 |
| csv whose name does not say it is a summary | 28 | 0.2 |
| a list of more than 256 numbers | 20 | 3.7 |
| kind of file not copied (.verdict) | 17 | 0.0 |
| texts file over the size limit | 16 | 18.8 |
| kind of file not copied (.sha256) | 15 | 2.8 |
| kind of file not copied (.of_this_freeze) | 14 | 0.0 |
| kind of file not copied (.lock) | 10 | 0.0 |
| a list of more than 200 records | 8 | 1.0 |
| a download, a dump of a literature service, a licence text or a scratch note, by its name | 5 | 0.7 |
| kind of file not copied (.list) | 5 | 0.0 |
| kind of file not copied (.tsv) | 4 | 0.0 |
| more than 300 lines of one shape with numbers | 4 | 0.4 |
| kind of file not copied (.jobs) | 3 | 0.0 |
| kind of file not copied (.status) | 3 | 0.0 |
| more than 4,000 digits inside strings | 2 | 0.2 |
| more than 5,000 numbers | 2 | 0.4 |
| not valid JSON | 2 | 0.0 |
| a run of more than 300 numbers | 1 | 0.0 |
| an unbroken run of more than 400 characters | 1 | 0.1 |
| kind of file not copied (.5mm) | 1 | 0.0 |
| kind of file not copied (.failed) | 1 | 0.0 |
| kind of file not copied (.gz) | 1 | 2.3 |
| kind of file not copied (.orig) | 1 | 0.0 |
| kind of file not copied (.started) | 1 | 0.0 |
| kind of file not copied (.v1) | 1 | 0.0 |

Kept: 12168 files, 138.5 MB.

Addresses of persons were replaced by '<address removed>' in 1 files (1 places).
Names of scans and subjects of real data sets were replaced by '<name of a scan removed>' in 14 files (23 places).
Passages written for the owner of the project were cut from 1 files (2 passages).

`LEFT_OUT_BY_CONTENT.tsv` names every file that a rule on names or contents left out.

Second snapshot. The table above and the three lines under it are what the staging script counted when this copy was made. Among the files 'named by the review' are the ten that the last check of the first snapshot took out, eleven files of the new material (`staging/extra_deny.txt`) and files that are no part of this work, which a list that is not published names. After the staging 100 files that have not changed since the first snapshot took the bytes they have there, as the first round mended them (`staging/carried_over_from_the_first_snapshot.txt`, `staging/mended_in_the_first_snapshot.tsv`), and 51 files that are new or have changed were mended by pattern; with what the checks named (below), `staging/mended_when_staged.tsv` has 66 files; the count of kept files and megabytes above is that of the copy as it is. The 2 passages are those that the staging script cut from the checked inventory. Passages of the table of runs (`octa/tools/wf/RUNS.md`) on a matter that is no part of this work are left out: 17 passages, each marked by one line, and 3 headings were shortened (`staging/runs_md_cuts.tsv` gives the counts); the table of runs was cut before the staging.

After the checks of the second snapshot. Two independent checks went over this copy before it was pushed. What they named as to be removed or mended was done: one more file was left out, a second listing of the processes of the machine (it is counted above among the files 'named by the review'); numbers of single pictures of ROSE-1 were taken out of four more documents and from two documents a second time, the names of two single pictures out of three documents, and identifiers of scheduled tasks of the session out of the table of runs (`staging/mended_when_staged.tsv`). A last reading of what had been changed after the checks named five more places in five of those documents: two numbers of one single picture of ROSE-1 in two, and the lowest and the highest of single pictures of ROSE-1 in three; they were taken out and marked. What a check left for the owner of the project to decide is not in this copy unless the first snapshot holds it in the same form. Left out for that reason:

- Six tables of the new material that hold statistics of ROSE-1 under a general name: `octa/forms/fit/out/presets_fitted.json`, `octa/forms/fit/out/fit__angiovue_3mm__A_noedge.json`, `octa/forms/fit/out/fit__angiovue_3mm__B_noedge.json`, `octa/forms/fit/out/fit__angiovue_3mm__real_l8_d14.json`, `octa/forms/fit/out/fit__angiovue_3mm__real_noedge_d14.json`, `octa/forms/verify/out/check_cost.json`. The first of them also holds one number of the raw volume without its citation. With them went the five files that hold the same numbers in another form, the logs of four of the fits and one table written out as a document: `octa/forms/fit/out/fit__angiovue_3mm__A_noedge.log`, `octa/forms/fit/out/fit__angiovue_3mm__B_noedge.log`, `octa/forms/fit/out/fit__angiovue_3mm__real_l8_d14.log`, `octa/forms/fit/out/fit__angiovue_3mm__real_noedge_d14.log`, `octa/forms/verify/out/check_cost.md`. Tables and logs of this kind that the first snapshot holds are here as they are there. `staging/left_out_after_the_check.txt` lists the eleven; the count of kept files above is without them.
- The sections of six files of the instrument's diff: `src/vivarium_eye_vessels/octa/dataset.py`, `src/vivarium_eye_vessels/octa/labels.py`, `src/vivarium_eye_vessels/octa/presets.py`, `tests/test_octa_dataset.py`, `tests/test_octa_labels.py` and `tests/test_octa_presets.py`. Since the first snapshot they have gained numbers measured on public data sets that have terms of their own (statistics over a set, each with its citation) and the text that the data set command writes about those sets. The diff of the first snapshot is here unchanged, and the diff of the branch as it was at the second snapshot is here without those six sections (`package_side_branches/`).
- The range that a mean over the validation pictures of ROSE-1 takes when one picture is left out: with the mean it gives the value of a single picture. It was taken out of 11 files of the tests with few labels (`octa/eval/few_rate/`, `octa/eval/few_equal/`) and of the test of the trees (`octa/macula/transfer_by_trees/`), and each place carries a mark; `staging/mended_when_staged.tsv` names the files. The same ranges of OCTA-500 and of the regions of Giarratano et al. stand.
- The list of the places and lengths of the passages that were cut from the table of runs: `staging/runs_md_cuts.tsv` gives counts only.

In this copy, because the first snapshot holds the same in the same form, although a check put it to the owner: one number of ROSE-O with its citation and one target text on the regions of Giarratano et al. in the diff of the capillary port (both stand in the capillary specification of the first snapshot); mean scores on test parts that a log quotes from the protocol (`octa/eval/protocol.md`); the numbers by which ROSE-1 counts its pictures, where no number measured on a picture stands beside them; nine copies of one file of the package's metadata; and one line with a link to a chat session in nine workflow scripts (`staging/LISTED.tsv`).
