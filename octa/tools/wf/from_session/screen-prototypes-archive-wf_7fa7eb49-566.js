export const meta = {
  name: 'screen-prototypes-archive',
  description: 'Independent screening of the staged copy of the OCTA working material before it is pushed to a public branch: data-use rules, third-party content and secrets, completeness',
  phases: [
    { title: 'Screen', detail: 'three reviewers with different lenses on the staged tree, read-only' },
  ],
}

const N = args.scratch
const S = N + '/backup/stage'
const SRC = N + '/octa'

const CONTEXT = `THE SITUATION
A research project simulates the blood vessels of the human retina and OCT angiography (OCTA) pictures of them. Its package lives in a PUBLIC GitHub repository. Two days of working material (prototypes, specifications, measuring harnesses, logs, small result tables) exist only on this machine, under ${SRC}/ (14 GB, most of it pictures, arrays, networks and downloaded data). The owner has approved pushing a SCREENED COPY of that material to a separate branch of the public repository, without files derived from ROSE and without anything from the raw volume, whose record states no licence. Whatever goes onto that branch is published and cannot be taken back.

A staging script made the copy that is to be pushed: ${S}/octa/ (about 6,300 files, 63 MB; list with sizes and hashes in ${S}/MANIFEST.tsv; what was left out and why, in counts, in ${S}/LEFT_OUT.md; the script is ${N}/backup/stage.py: read it first, it is short). Its rules: only .py .sh .js .patch .diff (code), .md (documents), .txt .log up to 100 kB, .yaml .yml, and .json .jsonl .csv up to 256 / 100 kB whose NAME says they are a summary and which hold no long list of numbers; never anything from folders named data, dl, repos, venv, restricted, rose_page, fulltext, txt, pdf (and some more); in the folder rawlaw only code and prose; no data file with "rose" in its path; no images, arrays, networks or network weights at all.

THE RULES THE COPY MUST KEEP
1. ROSE and ROSE-O (OCTA images with expert labels, released on request "for academic research use only"): no ROSE image or label, and nothing that holds their pixels or the traced lines of their labels in any form (an array, a list of coordinates, a run-length code, text art, base64, a table with one row per pixel or per vessel piece), may be in the copy. NUMBERS measured on ROSE (statistics, fitted parameters, scores of a test, also per image) may be published with a citation, and prose about what was measured is fine.
2. The raw OCT volume of a healthy fovea (figshare 30334420, Jie et al. 2026; folder ${SRC}/data/mgh_fc_octa_fovea, files tomRaw / tomDark) states no licence: nothing derived from its voxels may be in the copy (no picture, profile, array, per-voxel or per-A-line list). Numbers measured on it in prose or small tables are fine. Most of that work is in the folder rawlaw; a first look at the volume was also made under continuity/verify.
3. Other real data sets on this machine (${SRC}/data/inventory_checked.md lists them: OCTA-500, OCTAGON, AROMA, Giarratano's regions with hand tracings, UT-FSOCTA, DRAC, and more) were downloaded under their own licences, some of which forbid passing the data on: nothing that holds their pixels or their labels (as arrays, coordinate lists of traced vessels, layouts) may be in the copy. Summary numbers are fine.
4. No text of a published article beyond short quotations, no downloaded web page, no code or documentation copied from another repository (third-party clones are under ${SRC}/research/repos and ${SRC}/data/_repos; fetched files under folders named dl, dl_imaging, *fetched*).
5. No secret (token, key, password, cookie, credential, proxy setting with credentials), and no personal detail of a private person: no email address or name of the account owner or of any private person. Addresses that are already public as part of the package (its own __about__.py), commit trailers with a noreply address, and names of authors in citations are fine.
6. The simulated material is the project's own and may be published: code, parameters, measurements on simulated eyes, logs.

HOW TO WORK
- Read-only on ${S}/ and on ${SRC}/: change nothing there. Write your own scratch files under the folder your task names.
- The machine is busy (four cores shared by many jobs, among them network trainings that have priority): run every scan at nice 15, one process at a time, nothing that loads PyTorch, nothing that takes more than a few minutes. Python: /opt/vev/bin/python -I.
- Do not trust the staging script's rules: your job is to find what they let through. Open files; do not judge by names alone. But be systematic: rank all 6,300 files by what makes a file suspect for your lens (size, share of digits, longest line, longest run of numbers, base64-looking runs, words such as rose, mask, label, skeleton, pixel, layout, trace, tomRaw) and go down the ranking until several dozen in a row are clean; then sample the rest at random (at least 150 files, spread over every top folder and every kind of file).
- A finding names a path (relative to ${S}/octa/) or a pattern of paths, says what is in it (quote a line or two, never a block of restricted data), and says how sure you are. When in doubt, say remove: a file that is left out costs little, a file that should not be public costs a great deal.
- Put nothing that identifies a person or this project into any web request; you should need no web request at all.`

const FINDINGS = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    how_searched: { type: 'string', description: 'the rankings and samples used, how many files were opened, what was not looked at' },
    remove: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          path_or_pattern: { type: 'string', description: 'a path relative to the staged octa folder, or a glob of such paths' },
          rule_broken: { type: 'string', enum: ['ROSE', 'raw volume', 'other real data set', 'third-party text or code', 'secret', 'personal detail', 'other'] },
          what_is_in_it: { type: 'string' },
          sure: { type: 'string', enum: ['certain', 'likely', 'in doubt'] },
        },
        required: ['path_or_pattern', 'rule_broken', 'what_is_in_it', 'sure'],
      },
    },
    rules_to_add: { type: 'array', items: { type: 'string' }, description: 'changes to the staging rules that would have caught these and their like' },
    checked_and_clean: { type: 'array', items: { type: 'string' }, description: 'kinds of file or folders examined and found clean, with how many were opened' },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'how_searched', 'remove', 'rules_to_add', 'checked_and_clean', 'verdict'],
}

const COMPLETE = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    present: { type: 'array', items: { type: 'string' }, description: 'the main pieces of work found in the copy, each with its folder' },
    ran_from_the_copy: { type: 'string', description: 'what was run from a clean copy of the staged files alone, the command, and what came out' },
    needed_but_left_out: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          path: { type: 'string', description: 'relative to the source folder octa/' },
          needed_by: { type: 'string' },
          why_left_out: { type: 'string' },
          bytes: { type: 'integer' },
          holds_real_data: { type: 'string', enum: ['no: parameters or simulated only', 'numbers measured on real data', 'yes or unclear'] },
          what_is_in_it: { type: 'string' },
        },
        required: ['path', 'needed_by', 'why_left_out', 'bytes', 'holds_real_data', 'what_is_in_it'],
      },
    },
    not_worth_keeping: { type: 'array', items: { type: 'string' }, description: 'bulk in the copy that helps nobody (duplicates, shadow copies), as patterns, with sizes' },
    readme_points: { type: 'array', items: { type: 'string' }, description: 'what a reader of the branch has to be told to find their way and to run things' },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'present', 'ran_from_the_copy', 'needed_but_left_out', 'not_worth_keeping', 'readme_points', 'verdict'],
}

phase('Screen')
const [dataUse, thirdParty, complete] = await parallel([
  () => agent(
    `${CONTEXT}

YOUR LENS: DATA DERIVED FROM REAL PICTURES (rules 1, 2 and 3). Scratch folder: ${N}/backup/review_data/.
Find every staged file that holds pixels, labels, traced lines, layouts, profiles or per-voxel values of a real data set in any form, with ROSE and the raw volume first. Places to look hard, beside your rankings: every .json, .jsonl and .csv (590 + 8 files): open each one whose numbers are more than a few hundred; .txt and .log files that print arrays, matrices or lists of coordinates; .py files with long literals (an array pasted into code, a base64 string, a dictionary of coordinates); .md files with tables of hundreds of rows or with embedded data; anything under forms/, grader/, continuity/, rawlaw/, eval/, pilot/, twigs/ that was computed from real pictures (layouts of traced vessels, widths per stretch, grey values per pixel, masks). For each folder that works on ROSE or the raw volume, read the code that writes its outputs to see what kinds of files it writes and where, and check that none of those is staged. Check also the other way: the script leaves out data files with "rose" in the path; are there ROSE-derived data files whose path does not say so (svc, dvc, thick, thin, train_01 and the like)? For the raw volume: files under continuity/verify or elsewhere that were computed from tomRaw.
Deliver ${N}/backup/review_data/report.md and the structured result.`,
    { label: 'screen:data-use', phase: 'Screen', schema: FINDINGS },
  ),
  () => agent(
    `${CONTEXT}

YOUR LENS: THIRD-PARTY TEXT AND CODE, SECRETS, PERSONAL DETAILS (rules 4 and 5). Scratch folder: ${N}/backup/review_third/.
1. Third-party code: hash every staged .py, .sh, .js and compare with every file under ${SRC}/research/repos, ${SRC}/data/_repos and every folder named dl, dl_imaging or *fetched* under ${SRC}/ (exact hashes, then a fuzzy comparison of the staged files most similar by shared lines); look for licence headers, author lines and docstrings of other projects; look at code that looks unlike the rest (other naming style, argparse boilerplate of a published repository, model definitions copied from a paper's repository: eval/code/models.py and its copies are worth a close look: say where each architecture comes from and whether code was copied or written from the description).
2. Third-party text: .md and .txt files that hold the text of articles, abstracts copied whole, web pages, READMEs of data sets or of other repositories, dumps of literature services (PubMed, Europe PMC, arXiv), tables copied from papers. Short quotations with their source are fine; an abstract copied whole is not. Rank by the marks of such text (long prose paragraphs with citation numbers, 'et al.' density, section words of an article, copyright lines, DOIs in a row) and open down the ranking. The research folders (research/, tools_depth_flow/, tools_imaging/, tools/) and the files *.sources.json / *.searches.json / *.notes.md need a close look: do the source lists hold copied abstracts, or the project's own summaries?
3. Secrets: tokens, keys, passwords, cookies, authorisation headers, proxy addresses with credentials, signed URLs (query strings with signatures or tokens), contents of environment dumps (printenv, os.environ), ssh material, the contents of any credentials or config file of a tool. Search by patterns AND by reading the logs that record commands and their output (strace or env logs, curl -v output, pip or uv logs with index URLs, git remote output).
4. Personal details: every email address in the copy (list them with their files; say which are public parts of the package or of a citation and which are not), names of private persons (not authors of cited works), the account owner's name or address, user names in paths (/home/<name>), host names of internal machines, session or account identifiers that should not be public (say what each is; a link to a chat session is not a secret but list where it occurs).
Deliver ${N}/backup/review_third/report.md and the structured result.`,
    { label: 'screen:third-party-and-secrets', phase: 'Screen', schema: FINDINGS },
  ),
  () => agent(
    `${CONTEXT}

YOUR LENS: IS THE COPY COMPLETE AND USABLE? Scratch folder: ${N}/backup/review_complete/. The purpose of the branch: if this machine is lost, the work can be taken up again from the branch and the package repository alone (data sets can be downloaded again; simulated networks and pictures can be built again from code and seeds; trainings can be run again).
1. What is there: find in the copy the two specifications (design/capillaries_spec.md, design/instrument_spec.md and their first versions; design/v3 in progress), the prototype of the capillary pattern that stands (round3/combined/proto with design.md), the shared kit (design/kit), the renderers (round3/render_v1; round2/judging/render and its update), the measuring codes of the judges (round2/judging/anatomy/code, round3/judging/anatomy_b/code), the harness of the pre-training test (eval/code, eval/protocol.md, eval/splits.json), the macular harness and the two designs (macula/), the engine study (macula/engine with its patch), the experiments on real layouts and on graders (forms/, grader/), the raw-volume experiment's code and reports (rawlaw/), the workflow scripts and the run table (tools/wf), the logs. Say what is missing.
2. Run something from the copy alone: copy ${S}/octa/round3/combined/proto and ${S}/octa/design/kit to a fresh folder under your scratch, take the growth engine from the package repository at commit c632059 (a worktree of it is at ${N}/wt/engine_pin; use its src by PYTHONPATH and nothing else from the machine), build the 3 mm field of eye 6001 as the prototype's README says, and compare with the delivered network ${SRC}/round3/combined/networks (the prototype is deterministic: same bytes are expected; the prototype caches grown eyes beside itself: point the cache into your scratch). One process at nice 15; this takes a minute or two. If it fails because a file is not in the copy, that file is a finding.
3. Needed but left out: the staging script leaves out every .json and .csv whose name does not say it is a summary, and everything over its size limits. Find the left-out files that staged code READS as input (parameters, fitted numbers, presets, splits, configuration, tokens for documents): grep the staged code for file names and loads (json.load, read_text, open, np.load, pd.read_*), resolve them against ${SRC}/, and list those that exist there and are not in the copy. For each: is it small text that holds only parameters or simulated material (then it should be added), numbers measured on real data (may be added if it holds no pixels or traced lines), or real data (stays out)? Arrays, networks and pictures stay out whatever reads them; say only which of them cannot be built again from the copy.
4. Bulk that helps nobody: shadow copies and before/after copies of whole code folders, logs of thousands of lines of progress output, duplicated packages. Give patterns and sizes; leaving them out is optional.
5. What a README of the branch must say for a reader to find the way.
Deliver ${N}/backup/review_complete/report.md and the structured result.`,
    { label: 'screen:complete', phase: 'Screen', schema: COMPLETE },
  ),
])

return { dataUse, thirdParty, complete }
