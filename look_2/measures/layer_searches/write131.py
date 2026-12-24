import sys
P, T = sys.argv[1], sys.argv[2]
t = open(P + "/index.html").read()
def fig(name, alt, title, text=""):
    return f'<figure><img src="img/v131_{name}.png" alt="{alt}" width="300" height="300" loading="lazy" style="image-rendering:auto"><figcaption><b>{title}</b>{text}</figcaption></figure>\n        '
rows = ""
rows += fig("real_1", "Published picture of a healthy eye, the middle 1.3 mm: long threads run from vessel to vessel and along the edge of the dark centre, with wide gaps between them", "Real eye 1", "Published picture (credit below).")
rows += fig("all_2004", "Simulated eye today, the same part: a dense even felt of short strokes begins right behind the edge of the dark centre", "Mine today", "Dense felt right up to the edge.")
rows += fig("only_2004", "The same simulated eye with the two deeper layers taken out: threads and wide gaps, as in the published picture", "The same eye, upper layer alone", "Threads and wide gaps.")
rows += fig("real_2", "Published picture of a second healthy eye", "Real eye 2")
rows += fig("all_2001", "A second simulated eye today", "Mine today")
rows += fig("only_2001", "The second simulated eye with the two deeper layers taken out", "The same eye, upper layer alone")
export = fig("export_2004", "The first simulated eye straight from the simulated camera, before it is softened like a printed figure", "Mine today, straight from the camera", "First eye. The pictures above are softened the way a printed figure is.")
W = 26
def group(y, name, real, mine, alone):
    out = f'<text x="0" y="{y + 33}">{name}</text>'
    for i, (v, fill) in enumerate(((real, "var(--ink)"), (mine, "var(--accent)"), (alone, "var(--muted)"))):
        out += f'<rect x="150" y="{y + 18 * i}" width="{v * W:.0f}" height="15" rx="2" fill="{fill}"/><text class="label" x="{150 + v * W + 7:.0f}" y="{y + 18 * i + 12}">{v:.1f}</text>'
    return out
new = f'''<section aria-labelledby="h-now">
    <h2 id="h-now">24 Dec: the deeper layers were showing through</h2>
    <p>I found why the fine net in my upper-layer pictures looks like even felt, and not like threads from vessel to vessel. My camera cut the upper layer too deep. The two layers below showed through, and their pattern has nothing to do with the vessels above.</p>
    <div class="plate">
      <h3>Around the dark centre, 1.3 mm across</h3>
      <div class="figs" style="grid-template-columns:repeat(3,minmax(0,1fr))">
        {rows}
      </div>
    </div>
    <p>Counting says the same. Real eyes have a few large gaps around the dark centre, and the net closes slowly outward. Mine has many small gaps and closes at once.</p>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>Gaps in the net for every millimetre of the edge</b><br>By distance from the edge of the dark centre</figcaption>
      <svg viewBox="0 0 660 226" role="img" aria-label="Gaps for every millimetre of edge. 0 to 0.1 mm: real 5.9, mine 11.8, mine with the upper layer alone 8.6. 0.1 to 0.2 mm: 7.8, 16.7, 9.9. 0.2 to 0.3 mm: 10.7, 18.2, 8.8.">
        <rect x="0" y="4" width="12" height="12" rx="2" fill="var(--ink)"/><text x="18" y="15">Real eyes (4)</text><rect x="150" y="4" width="12" height="12" rx="2" fill="var(--accent)"/><text x="168" y="15">Mine today (9)</text><rect x="310" y="4" width="12" height="12" rx="2" fill="var(--muted)"/><text x="328" y="15">Mine, upper layer alone (2)</text>
        {group(34, "0 to 0.1 mm", 5.9, 11.8, 8.6)}
        {group(100, "0.1 to 0.2 mm", 7.8, 16.7, 9.9)}
        {group(166, "0.2 to 0.3 mm", 10.7, 18.2, 8.8)}
      </svg>
    </figure>
    <h3>What fresh readers said tonight</h3>
    <p>Before I found this, the repairs from the last updates went into the package. Six new readers then looked at ten pictures each, four published ones and six of mine, of eyes that nobody had looked at. <b>Five of the six took mine for the real ones.</b> Before the repairs it was two of six.</p>
    <p>That is not the goal yet: every reader still saw two kinds of picture. The edge of the dark centre was named most often, which is how I came to look there. The readers are AI vision models, not doctors.</p>
    <div class="plate">
      <div class="figs">
        {export}
      </div>
    </div>
    <h3>What comes next</h3>
    <ul class="plain">
      <li>A new search is running with the cut at the border between the layers. It sets the fine lines and the grain again, because both were tuned to the old cut.</li>
      <li>In my working copy the two deeper layers have lost the web pattern as well: the deepest gathers into small trees, the one above it runs in threads.</li>
      <li>Then both go into the package, and new blind readers look at both layers.</li>
    </ul>
    <p class="note">Real eye 1: Sacconi et al. 2020, Scientific Reports, <a href="https://doi.org/10.1038/s41598-019-57034-1">doi:10.1038/s41598-019-57034-1</a>. Real eye 2: Singer, Ashimatey et al. 2020, PLOS ONE, <a href="https://doi.org/10.1371/journal.pone.0233871">doi:10.1371/journal.pone.0233871</a>. Both CC BY 4.0, cut out and enlarged. The gaps were counted on these and on published pictures in Terheyden et al. 2020 (<a href="https://doi.org/10.1371/journal.pone.0230260">doi:10.1371/journal.pone.0230260</a>) and Zheng et al. 2026 (<a href="https://doi.org/10.1167/iovs.67.10.16">doi:10.1167/iovs.67.10.16</a>).</p>
  </section>

  <details class="archive" id="archive-deep"><summary>24 Dec, 00:50 UTC: the deep layer now looks like a deep layer<span>Before and after, beside real ones, and where the larger vessels come from.</span></summary>

  '''
i = t.index('id="h-now"'); s = t.rfind("<section", 0, i); e = t.index("</section>", i) + 10
old = t[s:e].replace('id="h-now"', 'id="h-deep"').replace('aria-labelledby="h-now"', 'aria-labelledby="h-deep"')
t = t[:s] + new + old + "\n\n  </details>\n" + t[e:]
a = '<div class="updated">Updated 24 Dec 2026, 00:50 UTC'; assert t.count(a) == 1, t[t.index('<div class="updated">'):][:200]
j = t.index(a); k = t.index("</div>", j) + 6; was = t[j:k]
now = f'<div class="updated">Updated 24 Dec 2026, {T} UTC · <a href="#h-now">why my net looked like felt</a>, and what six fresh readers said.</div>'
t = t.replace(was, now)
h = '<details class="earlier"><summary>Earlier updates (98), newest first</summary>\n'; assert t.count(h) == 1
t = t.replace(h, h.replace("(98)", "(99)") + "    " + was.replace("Updated 24 Dec 2026, 00:50 UTC ·", "Earlier, 24 Dec, 00:50 UTC:").replace("#h-now", "#h-deep") + "\n")
open(P + "/index.html", "w").write(t)
print(len(t), t.count('id="h-now"'), t.count('id="h-deep"'))
