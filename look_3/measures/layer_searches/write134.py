import sys
P, T = sys.argv[1], sys.argv[2]
t = open(P + "/index.html").read()


def fig(name, alt, title, text=""):
    return f'<figure><img src="img/{name}.png" alt="{alt}" width="300" height="300" loading="lazy" style="image-rendering:auto"><figcaption><b>{title}</b>{text}</figcaption></figure>\n        '


rows = fig("v132_before_2002", "Simulated eye as it was on 21 Dec: an even net of closed meshes between the larger vessels", "Mine on 21 Dec", "The spiderweb.")
rows += fig("v132_pushed_2002", "The same simulated eye with the package as it is now", "The package now", "The same eye.")
rows += fig("v134_new_2002", "The same simulated eye with the new settings: vessels of all sizes branch down into a fine mesh", "New", "The same eye.")
rows += fig("v132_real_1", "Published picture of a healthy eye, 3 mm across", "Real eye 1", "Published picture (credit below).")
rows += fig("v132_before_2007", "A second simulated eye as it was on 21 Dec", "Mine on 21 Dec")
rows += fig("v132_pushed_2007", "The second simulated eye with the package as it is now", "The package now")
rows += fig("v134_new_2007", "The second simulated eye with the new settings", "New")
rows += fig("v132_real_2", "Published picture of a second healthy eye", "Real eye 2")
taken = fig("v134_sim_127", "Simulated eye with a small dark centre and large vessels from above and below", "Simulated", "All four readers who had this one called it real.") + fig("v134_sim_128", "Simulated eye with a larger dark centre and many parallel vessels below it", "Simulated", "All four readers who had this one called it real.")
taken += fig("v134_export_2002", "The first simulated eye straight from the simulated camera", "Simulated eye 1, straight from the camera", "All other simulated pictures here are softened the way a printed figure is.") + fig("v134_export_2007", "The second simulated eye straight from the simulated camera", "Simulated eye 2, straight from the camera")


def bars(data, wide, top, form):
    out = ""
    for i, (name, v, fill) in enumerate(data):
        y = 8 + 32 * i
        out += f'<text x="0" y="{y + 15}">{name}</text><rect x="210" y="{y}" width="{v / top * wide:.0f}" height="20" rx="2" fill="{fill}"/><text class="label" x="{217 + v / top * wide:.0f}" y="{y + 15}">{form.format(v)}</text>'
    return out


marks = bars((("Mine on 21 Dec", 1.33, "var(--muted)"), ("The package now", 4.28, "var(--accent)"), ("New", 4.94, "var(--accent)"), ("Real eyes", 5.00, "var(--ink)")), 380, 7.0, "{:.1f}")
called = bars((("My new pictures", 25 / 36 * 100, "var(--accent)"), ("Published real ones", 8 / 24 * 100, "var(--ink)")), 380, 100.0, "{:.0f}%")
new = f'''<section aria-labelledby="h-now">
    <h2 id="h-now">24 Dec: as much like tiny trees as real eyes</h2>
    <p>On 21 Dec you wrote that my capillaries looked like spiderwebs, and real ones like tiny veins and arteries. Six new readers have now marked pictures from 1 (a web) to 7 (tiny trees), without being told where a picture came from. My new pictures got 4.9, the real ones 5.0.</p>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>From web (1) to tiny trees (7)</b><br>Mean of 18 marks for each kind of picture</figcaption>
      <svg viewBox="0 0 660 136" role="img" aria-label="Mine on 21 Dec 1.3, the package now 4.3, new 4.9, real eyes 5.0.">
        {marks}
      </svg>
    </figure>
    <div class="plate">
      <h3>The upper layer, 3 mm across: two simulated eyes in three stages, and two real ones</h3>
      <div class="figs strip">
        {rows}
      </div>
    </div>
    <h3>Which ones are real? Most readers now get it the wrong way round</h3>
    <p>Six other readers sorted ten pictures each into real and simulated. Four of them took all my pictures for the real ones, and all the published ones for the simulation.</p>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>How often a picture was called real</b><br>36 looks at my pictures of nine new eyes, 24 looks at four published pictures</figcaption>
      <svg viewBox="0 0 660 72" role="img" aria-label="My new pictures 69 percent, published real ones 33 percent.">
        {called}
      </svg>
    </figure>
    <p>They are still not the same. All six readers saw two families of pictures. The published ones have smoother large vessels and smooth arcs round the dark centre, mine have rougher edges there. And the readers are AI vision models, not doctors.</p>
    <div class="plate">
      <div class="figs strip">
        {taken}
      </div>
    </div>
    <h3>What made the difference</h3>
    <ul class="plain">
      <li>My fine threads lay 22 to 30 µm apart, closer than the simulated camera can separate. Its sharpening turned them into an even comb. Now they lie about 34 to 42 µm apart.</li>
      <li>The tissue between the threads now has more camera grain than the dark centre, as in real pictures.</li>
      <li>A whole thread keeps one width, so it can be followed from vessel to vessel.</li>
    </ul>
    <h3>What comes next</h3>
    <ul class="plain">
      <li>The deep layer gets its own numbers under the same camera. That search is running.</li>
      <li>Then everything goes into the package, with tests. The package you can use today still draws the second stage.</li>
    </ul>
    <p class="note">Real eye 1: Sacconi et al. 2020, Scientific Reports, <a href="https://doi.org/10.1038/s41598-019-57034-1">doi:10.1038/s41598-019-57034-1</a>. Real eye 2: Singer, Ashimatey et al. 2020, PLOS ONE, <a href="https://doi.org/10.1371/journal.pone.0233871">doi:10.1371/journal.pone.0233871</a>. Both CC BY 4.0, cut out and resized. The readers also had published pictures in Terheyden et al. 2020 (<a href="https://doi.org/10.1371/journal.pone.0230260">doi:10.1371/journal.pone.0230260</a>) and Zheng et al. 2026 (<a href="https://doi.org/10.1167/iovs.67.10.16">doi:10.1167/iovs.67.10.16</a>). My settings were chosen against numbers taken from these same four pictures, so this shows likeness to them, not to every scan.</p>
  </section>

  <details class="archive" id="archive-two"><summary>24 Dec, 13:54 UTC: two of six readers took one of my pictures for a real eye<span>And threads that broke into dashes.</span></summary>

  '''
i = t.index('id="h-now"'); s = t.rfind("<section", 0, i); e = t.index("</section>", i) + 10
old = t[s:e].replace('id="h-now"', 'id="h-two"').replace('aria-labelledby="h-now"', 'aria-labelledby="h-two"')
t = t[:s] + new + old + "\n\n  </details>\n" + t[e:]
a = '<div class="updated">Updated 24 Dec 2026, 13:5'; assert t.count(a) == 1, t[t.index('<div class="updated">'):][:200]
j = t.index(a); k = t.index("</div>", j) + 6; was = t[j:k]; stamp = was[len('<div class="updated">Updated 24 Dec 2026, '):][:5]
now = f'<div class="updated">Updated 24 Dec 2026, {T} UTC · <a href="#h-now">as much like tiny trees as real eyes</a>: six new readers mark my new pictures 4.9 of 7 and real ones 5.0.</div>'
t = t.replace(was, now)
h = '<details class="earlier"><summary>Earlier updates (101), newest first</summary>\n'; assert t.count(h) == 1
t = t.replace(h, h.replace("(101)", "(102)") + "    " + was.replace(f"Updated 24 Dec 2026, {stamp} UTC ·", f"Earlier, 24 Dec, {stamp} UTC:").replace("#h-now", "#h-two") + "\n")
open(P + "/index.html", "w").write(t)
print(len(t), t.count('id="h-now"'), t.count('id="h-two"'), stamp)
