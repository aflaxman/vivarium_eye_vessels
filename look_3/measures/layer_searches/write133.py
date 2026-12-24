import sys
P, T = sys.argv[1], sys.argv[2]
t = open(P + "/index.html").read()


def fig(name, alt, title, text=""):
    return f'<figure><img src="img/v133_{name}.png" alt="{alt}" width="300" height="300" loading="lazy" style="image-rendering:auto"><figcaption><b>{title}</b>{text}</figcaption></figure>\n        '


rows = fig("real_1", "Published picture of a healthy eye, 3 mm across: larger vessels sweep past a dark centre and fine ones branch off them", "Real eye 1", "Published picture (credit below).")
rows += fig("sim_114", "Simulated eye: branching larger vessels, a dark centre a little above the middle and a fine net between them", "Simulated eye 1", "Two of the six readers took this one for real.")
rows += fig("real_2", "Published picture of a second healthy eye", "Real eye 2")
rows += fig("sim_122", "A second simulated eye with a round dark centre and several larger vessels that come from above", "Simulated eye 2")
exports = fig("export_114", "The first simulated eye straight from the simulated camera", "Simulated eye 1, straight from the camera", "The pictures above are softened the way a printed figure is.") + fig("export_122", "The second simulated eye straight from the simulated camera", "Simulated eye 2, straight from the camera")
parts = fig("part_real", "A part of the first real eye, 1.3 mm across, enlarged", "Real eye 1, enlarged", "1.3 mm across.")
parts += fig("part_was", "The same size of part of a simulated eye as the readers saw it: many short pieces of thread", "Simulated, as the readers saw it")
parts += fig("part_now", "The same part of the same simulated eye with the new rule: threads can be followed farther", "Simulated, with the new rule", "The same eye and place.")


def bars(data, wide, top, form):
    out = ""
    for i, (name, v, fill) in enumerate(data):
        y = 8 + 32 * i
        out += f'<text x="0" y="{y + 15}">{name}</text><rect x="210" y="{y}" width="{v / top * wide:.0f}" height="20" rx="2" fill="{fill}"/><text class="label" x="{217 + v / top * wide:.0f}" y="{y + 15}">{form.format(v)}</text>'
    return out


marks = bars((("Mine on 21 Dec", 1.22, "var(--muted)"), ("The package now", 4.22, "var(--accent)"), ("Today's trial", 4.67, "var(--accent)"), ("Real eyes", 5.61, "var(--ink)")), 380, 7.0, "{:.1f}")
runs = bars((("As the readers saw it", 433, "var(--muted)"), ("With the new rule", 512, "var(--accent)"), ("Real eyes", 511, "var(--ink)")), 380, 640.0, "{:.0f} µm")
new = f'''<section aria-labelledby="h-now">
    <h2 id="h-now">24 Dec: two of six readers took one of my pictures for a real eye</h2>
    <p>Six new readers each sorted ten pictures into real and simulated. Until today nearly every reader split the two kinds without a mistake. This time two of the six put one of mine with the real ones, and one wrote that none of the ten was an obvious fake. Most still see two kinds, so this is a first step. The readers are AI vision models, not doctors.</p>
    <div class="plate">
      <h3>The upper layer, 3 mm across</h3>
      <div class="figs strip">
        {rows}
      </div>
    </div>
    <h3>Spiderweb or tiny trees, asked again</h3>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>From web (1) to tiny trees (7)</b><br>Mean of 18 marks for each kind of picture, by six other readers</figcaption>
      <svg viewBox="0 0 660 136" role="img" aria-label="Mine on 21 Dec 1.2, the package now 4.2, today's trial 4.7, real eyes 5.6.">
        {marks}
      </svg>
    </figure>
    <h3>What gives my pictures away: broken threads</h3>
    <p>Nearly every reader named it first. In real eyes a fine thread can be followed for a long way. In mine it broke into short dashes, because each short piece of a thread had its own brightness. With a new rule a whole thread keeps one brightness.</p>
    <div class="plate">
      <div class="figs strip">
        {parts}
      </div>
    </div>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>How far a fine thread can be followed</b><br>Median, three simulated eyes and four published pictures</figcaption>
      <svg viewBox="0 0 660 104" role="img" aria-label="As the readers saw it 433 micrometres, with the new rule 512, real eyes 511.">
        {runs}
      </svg>
    </figure>
    <div class="plate">
      <div class="figs">
        {exports}
      </div>
    </div>
    <h3>What comes next</h3>
    <ul class="plain">
      <li>A search over 40 settings of the net and the camera is running with the new rule, until about 14:30 UTC.</li>
      <li>New blind readers then get its pictures.</li>
      <li>Then the deep layer is tuned to the new vessels, and everything goes into the package.</li>
    </ul>
    <p class="note">Real eye 1: Sacconi et al. 2020, Scientific Reports, <a href="https://doi.org/10.1038/s41598-019-57034-1">doi:10.1038/s41598-019-57034-1</a>. Real eye 2: Singer, Ashimatey et al. 2020, PLOS ONE, <a href="https://doi.org/10.1371/journal.pone.0233871">doi:10.1371/journal.pone.0233871</a>. Both CC BY 4.0, cut out, enlarged and resized. The readers and the counts also had published pictures in Terheyden et al. 2020 (<a href="https://doi.org/10.1371/journal.pone.0230260">doi:10.1371/journal.pone.0230260</a>) and Zheng et al. 2026 (<a href="https://doi.org/10.1167/iovs.67.10.16">doi:10.1167/iovs.67.10.16</a>).</p>
  </section>

  <details class="archive" id="archive-web"><summary>24 Dec, 10:22 UTC: spiderweb or tiny trees?<span>Six readers answered your question, and larger vessels that pointed at the centre.</span></summary>

  '''
i = t.index('id="h-now"'); s = t.rfind("<section", 0, i); e = t.index("</section>", i) + 10
old = t[s:e].replace('id="h-now"', 'id="h-web"').replace('aria-labelledby="h-now"', 'aria-labelledby="h-web"')
t = t[:s] + new + old + "\n\n  </details>\n" + t[e:]
a = '<div class="updated">Updated 24 Dec 2026, 10:22 UTC'; assert t.count(a) == 1, t[t.index('<div class="updated">'):][:200]
j = t.index(a); k = t.index("</div>", j) + 6; was = t[j:k]
now = f'<div class="updated">Updated 24 Dec 2026, {T} UTC · <a href="#h-now">two of six readers took one of my pictures for a real eye</a>, and threads that broke are mended.</div>'
t = t.replace(was, now)
h = '<details class="earlier"><summary>Earlier updates (100), newest first</summary>\n'; assert t.count(h) == 1
t = t.replace(h, h.replace("(100)", "(101)") + "    " + was.replace("Updated 24 Dec 2026, 10:22 UTC ·", "Earlier, 24 Dec, 10:22 UTC:").replace("#h-now", "#h-web") + "\n")
open(P + "/index.html", "w").write(t)
print(len(t), t.count('id="h-now"'), t.count('id="h-web"'), t.count('id="h-felt"'))
