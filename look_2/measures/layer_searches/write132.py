import sys
P, T = sys.argv[1], sys.argv[2]
t = open(P + "/index.html").read()


def fig(name, alt, title, text=""):
    return f'<figure><img src="img/v132_{name}.png" alt="{alt}" width="300" height="300" loading="lazy" style="image-rendering:auto"><figcaption><b>{title}</b>{text}</figcaption></figure>\n        '


rows = ""
rows += fig("real_1", "Published picture of a healthy eye, 3 mm across: larger vessels sweep past a dark centre and fine ones branch off them", "Real eye 1", "Published picture (credit below).")
rows += fig("before_2002", "Simulated eye as it was on 21 Dec: an even net of closed meshes between the larger vessels", "Mine on 21 Dec", "The spiderweb.")
rows += fig("pushed_2002", "The same simulated eye with the package as it is now: fine vessels branch off the larger ones, and the larger ones point at the dark centre", "The package now", "The same eye.")
rows += fig("newest_2002", "The same simulated eye in the newest trial: fewer and more winding larger vessels that pass the dark centre", "Newest trial", "The same eye.")
rows += fig("real_2", "Published picture of a second healthy eye", "Real eye 2")
rows += fig("before_2007", "A second simulated eye as it was on 21 Dec", "Mine on 21 Dec")
rows += fig("pushed_2007", "The second simulated eye with the package as it is now", "The package now")
rows += fig("newest_2007", "The second simulated eye in the newest trial", "Newest trial")
exports = fig("export_2002", "The first simulated eye of the newest trial straight from the simulated camera", "Newest trial, straight from the camera", "First eye. All simulated pictures above are softened the way a printed figure is.") + fig("export_2007", "The second simulated eye of the newest trial straight from the simulated camera", "Newest trial, straight from the camera", "Second eye.")


def bars(data, wide, top, form):
    out = ""
    for i, (name, v, fill) in enumerate(data):
        y = 8 + 32 * i
        out += f'<text x="0" y="{y + 15}">{name}</text><rect x="210" y="{y}" width="{v / top * wide:.0f}" height="20" rx="2" fill="{fill}"/><text class="label" x="{217 + v / top * wide:.0f}" y="{y + 15}">{form.format(v)}</text>'
    return out


marks = bars((("Mine on 21 Dec", 1.17, "var(--muted)"), ("The package now", 4.67, "var(--accent)"), ("An earlier trial today", 4.22, "var(--accent)"), ("Real eyes", 5.56, "var(--ink)")), 380, 7.0, "{:.1f}")
shares = bars((("Mine on 21 Dec", 52, "var(--muted)"), ("The package now", 50, "var(--accent)"), ("Newest trial", 39, "var(--accent)"), ("Real eyes", 30, "var(--ink)")), 380, 70.0, "{:.0f}%")
new = f'''<section aria-labelledby="h-now">
    <h2 id="h-now">24 Dec: spiderweb or tiny trees? Six new readers answered your question</h2>
    <p>On 21 Dec you wrote that my capillaries looked like spiderwebs, and real ones like tiny veins and arteries. This morning I put that question to six new readers. Each marked twelve pictures from 1 (a web) to 7 (tiny trees), without being told where a picture came from.</p>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>From web (1) to tiny trees (7)</b><br>Mean of 18 marks for each kind of picture</figcaption>
      <svg viewBox="0 0 660 136" role="img" aria-label="Mine on 21 Dec 1.2, the package now 4.7, an earlier trial today 4.2, real eyes 5.6.">
        {marks}
      </svg>
    </figure>
    <p>So the web is gone, but the real pictures still look more like trees than mine. The readers are AI vision models, not doctors.</p>
    <div class="plate">
      <h3>The upper layer, 3 mm across</h3>
      <div class="figs strip">
        {rows}
      </div>
    </div>
    <h3>The next fault: my larger vessels pointed at the centre</h3>
    <p>In my pictures the larger vessels ran straight at the dark centre, like spokes. Real ones sweep past it. The newest trial bends them, thins them out, and calms the fine lines along the edge of the dark centre. No reader has seen it yet.</p>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>Larger vessels that point at the centre, within 30 degrees</b><br>Share of their length between 0.4 and 1.5 mm from the centre; by chance it would be 33%</figcaption>
      <svg viewBox="0 0 660 136" role="img" aria-label="Mine on 21 Dec 52 percent, the package now 50 percent, newest trial 39 percent, real eyes 30 percent.">
        {shares}
      </svg>
    </figure>
    <div class="plate">
      <div class="figs">
        {exports}
      </div>
    </div>
    <h3>What comes next</h3>
    <ul class="plain">
      <li>A search over 65 settings of the vessels and the camera is running on this trial, until about 13:00 UTC.</li>
      <li>Then new blind readers get its pictures. In every blind test so far they still saw two kinds of picture, and that is what has to change.</li>
      <li>Then the deep layer is tuned to the new vessels, and everything goes into the package.</li>
    </ul>
    <p class="note">Real eye 1: Sacconi et al. 2020, Scientific Reports, <a href="https://doi.org/10.1038/s41598-019-57034-1">doi:10.1038/s41598-019-57034-1</a>. Real eye 2: Singer, Ashimatey et al. 2020, PLOS ONE, <a href="https://doi.org/10.1371/journal.pone.0233871">doi:10.1371/journal.pone.0233871</a>. Both CC BY 4.0, cut out and resized. The marks and the shares are of these two and of published pictures in Terheyden et al. 2020 (<a href="https://doi.org/10.1371/journal.pone.0230260">doi:10.1371/journal.pone.0230260</a>) and Zheng et al. 2026 (<a href="https://doi.org/10.1167/iovs.67.10.16">doi:10.1167/iovs.67.10.16</a>); of mine, seven to nine eyes of each kind.</p>
  </section>

  <details class="archive" id="archive-felt"><summary>24 Dec, 04:00 UTC: the deeper layers were showing through<span>Why my net looked like felt, and what six fresh readers said.</span></summary>

  '''
i = t.index('id="h-now"'); s = t.rfind("<section", 0, i); e = t.index("</section>", i) + 10
old = t[s:e].replace('id="h-now"', 'id="h-felt"').replace('aria-labelledby="h-now"', 'aria-labelledby="h-felt"')
t = t[:s] + new + old + "\n\n  </details>\n" + t[e:]
a = '<div class="updated">Updated 24 Dec 2026, 04:00 UTC'; assert t.count(a) == 1
j = t.index(a); k = t.index("</div>", j) + 6; was = t[j:k]
now = f'<div class="updated">Updated 24 Dec 2026, {T} UTC · <a href="#h-now">spiderweb or tiny trees</a>: six new readers answered your question, and the next fault is found.</div>'
t = t.replace(was, now)
h = '<details class="earlier"><summary>Earlier updates (99), newest first</summary>\n'; assert t.count(h) == 1
t = t.replace(h, h.replace("(99)", "(100)") + "    " + was.replace("Updated 24 Dec 2026, 04:00 UTC ·", "Earlier, 24 Dec, 04:00 UTC:").replace("#h-now", "#h-felt") + "\n")
open(P + "/index.html", "w").write(t)
print(len(t), t.count('id="h-now"'), t.count('id="h-felt"'), t.count('id="h-deep"'))
