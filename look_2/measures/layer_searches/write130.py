import sys
P, T = sys.argv[1], sys.argv[2]
t = open(P + "/index.html").read()
def fig(name, alt, title, text=""):
    return f'<figure><img src="img/v130_deep_{name}.png" alt="{alt}" width="300" height="300" loading="lazy"><figcaption><b>{title}</b>{text}</figcaption></figure>\n        '
rows = ""
rows += fig("real_1", "Published deep picture of a healthy eye: a dark middle of about 1.2 mm across, star-like groups of fine vessels round it", "Real eye 1", "Published picture (credit below).")
rows += fig("before_104", "Simulated deep picture before the change: the dark middle is far too wide", "Mine before", "The dark middle is too wide.")
rows += fig("after_104", "The same simulated eye with the change: a dark middle as wide as in the real pictures", "Mine now", "The same eye.")
rows += fig("real_2", "Published deep picture of a second healthy eye", "Real eye 2", "The letter is from the article.")
rows += fig("before_119", "A second simulated eye before the change", "Mine before")
rows += fig("after_119", "The second simulated eye with the change", "Mine now", "The same eye.")
exports = fig("after_104_export", "First simulated eye straight from the simulated camera", "Mine now, straight from the camera") + fig("after_119_export", "Second simulated eye straight from the simulated camera", "Mine now, straight from the camera")
def bar(label, v, kind, n): return f'<div class="bar {kind}" style="--v:{v}"><span class="fill" style="width:{100 * v / 10:.0f}%"></span></div><span class="val">{v:.1f} {label}</span>'
new = f'''<section aria-labelledby="h-now">
    <h2 id="h-now">24 Dec: the deep layer now looks like a deep layer</h2>
    <p>The last updates showed the upper layer of capillaries. The device also gives a second picture, of the layer below. Tonight I compared that one with real pictures, now that the new vessels are in.</p>
    <div class="plate">
      <h3>The deep layer, 3 mm across</h3>
      <div class="figs" style="grid-template-columns:repeat(3,minmax(0,1fr))">
        {rows}
      </div>
    </div>
    <p>My dark middle was too wide: 0.78&nbsp;mm in radius, against 0.49 to 0.60&nbsp;mm in five published eyes. My deep picture began about 16&nbsp;micrometres too far down, below the capillaries nearest to the middle. Moved up, it gives 0.58&nbsp;mm (middle value of twenty simulated eyes). How bright it is and how much vessel it shows, ring by ring, now also agree with the published pictures.</p>
    <p>I also made the noise in the dark middle weaker. The real middle is still a little blacker.</p>
    <div class="plate">
      <div class="figs">
        {exports}
      </div>
    </div>
    <p class="note">The six pictures above are softened the way a printed figure is, because the real ones come from articles. No blind reader has seen deep pictures yet. Why the maker’s own rule for this layer lies too deep in my eyes is not known.</p>
    <h3>Where the larger vessels come from</h3>
    <p>Blind readers said that my larger vessels come in “like spokes from all sides”. Counted, they are right: real vessels come mostly from above and below.</p>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>Larger vessels that cross the edge of the 3 mm picture</b><br>Mean count for one picture</figcaption>
      <svg viewBox="0 0 640 178" role="img" aria-label="Real scans: 8.8 above and below, 5.4 left and right. Mine: 7.5 above and below, 8.0 left and right.">
        <text class="label" x="0" y="20">Real scans (5)</text>
        <text x="0" y="46">above and below</text><rect x="150" y="33" width="{8.8 * 42:.0f}" height="18" rx="2" fill="var(--ink)"/><text class="label" x="{150 + 8.8 * 42 + 8:.0f}" y="47">8.8</text>
        <text x="0" y="70">left and right</text><rect x="150" y="57" width="{5.4 * 42:.0f}" height="18" rx="2" fill="var(--ink)"/><text class="label" x="{150 + 5.4 * 42 + 8:.0f}" y="71">5.4</text>
        <text class="label" x="0" y="112">Mine (six eyes, 33 variants)</text>
        <text x="0" y="138">above and below</text><rect x="150" y="125" width="{7.5 * 42:.0f}" height="18" rx="2" fill="var(--accent)"/><text class="label" x="{150 + 7.5 * 42 + 8:.0f}" y="139">7.5</text>
        <text x="0" y="162">left and right</text><rect x="150" y="149" width="{8.0 * 42:.0f}" height="18" rx="2" fill="var(--accent)"/><text class="label" x="{150 + 8.0 * 42 + 8:.0f}" y="163">8.0</text>
      </svg>
    </figure>
    <p>Fifteen photographs of real eyes with hand-drawn vessels say the same. A small rule that turns the vessels towards the vertical near the centre is now part of tonight’s search.</p>
    <h3>What comes next</h3>
    <ul class="plain">
      <li>The search over 43 numbers ends in the night. It sets the vessels, the ring round the dark centre and the camera together.</li>
      <li>The two repairs from the last update are nearly built into the package.</li>
      <li>Then new pictures of the upper layer, and blind readers for both layers.</li>
    </ul>
    <p class="note">Real eye 1: Sacconi et al. 2020, Scientific Reports, <a href="https://doi.org/10.1038/s41598-019-57034-1">doi:10.1038/s41598-019-57034-1</a>. Real eye 2: Singer, Ashimatey et al. 2020, PLOS ONE, <a href="https://doi.org/10.1371/journal.pone.0233871">doi:10.1371/journal.pone.0233871</a>. Both CC BY 4.0, cut out and made smaller. The numbers are measured on these and on published pictures in Terheyden et al. 2020 (<a href="https://doi.org/10.1371/journal.pone.0230260">doi:10.1371/journal.pone.0230260</a>), Kawai et al. 2021 (<a href="https://doi.org/10.1167/tvst.10.13.16">doi:10.1167/tvst.10.13.16</a>) and Zheng et al. 2026 (<a href="https://doi.org/10.1167/iovs.67.10.16">doi:10.1167/iovs.67.10.16</a>). The photographs with hand-drawn vessels are the HRF set (Budai et al. 2013).</p>
  </section>

  <details class="archive" id="archive-package"><summary>The night of 23 Dec: the package draws the new pictures by itself<span>Eight of forty eyes that I did not tune on, and two faults that fresh readers found, before and after the repair.</span></summary>

  '''
i = t.index('id="h-now"'); s = t.rfind("<section", 0, i); e = t.index("</section>", i) + 10
old = t[s:e].replace('id="h-now"', 'id="h-package"').replace('aria-labelledby="h-now"', 'aria-labelledby="h-package"')
t = t[:s] + new + old + "\n\n  </details>\n" + t[e:]
a = '<div class="updated">Updated 23 Dec 2026, 23:36 UTC'; assert t.count(a) == 1
j = t.index(a); k = t.index("</div>", j) + 6; was = t[j:k]
now = f'<div class="updated">Updated 24 Dec 2026, {T} UTC · <a href="#h-now">the deep layer</a> before and after, beside real ones, and where the larger vessels come from.</div>'
t = t.replace(was, now)
h = '<details class="earlier"><summary>Earlier updates (97), newest first</summary>\n'; assert t.count(h) == 1
t = t.replace(h, h.replace("(97)", "(98)") + "    " + was.replace("Updated 23 Dec 2026, 23:36 UTC (one first look of mine corrected) ·", "Earlier, 23 Dec, 23:36 UTC (one first look of mine corrected):").replace("#h-now", "#h-package") + "\n")
open(P + "/index.html", "w").write(t)
print(len(t), t.count('id="h-now"'), t.count('id="h-package"'))
