import sys
P, T = sys.argv[1], sys.argv[2]
t = open(P + "/index.html").read()


def fig(name, alt, title, text=""):
    return f'<figure><img src="img/{name}.png" alt="{alt}" width="300" height="300" loading="lazy" style="image-rendering:auto"><figcaption><b>{title}</b>{text}</figcaption></figure>\n        '


real, before, now = (4.42, 4.17, 3.97, 3.78, 3.58, 3.29, 2.54), (3.72, 3.74, 3.78, 3.79, 3.83, 3.82, 3.84), (4.26, 4.09, 3.90, 3.80, 3.56, 3.35, 2.89)
x = lambda i: 60 + 72 * i
y = lambda v: 214 - (v - 2.0) * 72
lines = "".join(f'<line x1="60" x2="492" y1="{y(v):.0f}" y2="{y(v):.0f}" stroke="var(--rule, var(--muted))" stroke-opacity="0.35"/><text x="48" y="{y(v) + 4:.0f}" text-anchor="end">{v}</text>' for v in (2, 3, 4))
for v, ink, dash in ((before, "var(--muted)", ' stroke-dasharray="5 4"'), (now, "var(--accent)", ""), (real, "var(--ink)", "")):
    lines += f'<polyline fill="none" stroke="{ink}" stroke-width="2.5"{dash} points="' + " ".join(f"{x(i)},{y(q):.0f}" for i, q in enumerate(v)) + '"/>' + "".join(f'<circle cx="{x(i)}" cy="{y(q):.0f}" r="3.5" fill="{ink}"/>' for i, q in enumerate(v))
for name, at in (("Mine before", y(before[-1])), ("Mine now", y(now[-1]) - 2), ("Real eyes", y(real[-1]) + 4)):
    lines += f'<text class="label" x="506" y="{at + 4:.0f}">{name}</text>'
lines += '<text x="60" y="238">dark above</text><text x="492" y="238" text-anchor="end">bright vessel above</text>'


def bars(data, wide, top, form):
    out = ""
    for i, (name, v, fill) in enumerate(data):
        h = 8 + 32 * i
        out += f'<text x="0" y="{h + 15}">{name}</text><rect x="210" y="{h}" width="{v / top * wide:.0f}" height="20" rx="2" fill="{fill}"/><text class="label" x="{217 + v / top * wide:.0f}" y="{h + 15}">{form.format(v)}</text>'
    return out


called = bars((("My pictures", 29 / 36 * 100, "var(--accent)"), ("Published real ones", 6 / 24 * 100, "var(--ink)")), 380, 100.0, "{:.0f}%")
deep = fig("v136_deep_before", "Deep layer of a simulated eye before the change: vessels equally bright everywhere", "Mine before", "Equally bright everywhere.") + fig("v136_deep_now", "The same deep layer with the new rule: vessels are dimmer in places", "Mine now", "The same eye.")
deep += fig("v136_deep_real_1", "Published picture of the deep layer of a healthy eye", "Real eye 1", "Published picture (credit below).") + fig("v136_deep_real_2", "Published picture of the deep layer of a second healthy eye; the letter E is from the article", "Real eye 2", "The letter is from the article.")
upper = fig("v136_upper_137", "Upper layer of a simulated eye that no reader had seen before", "Simulated", "All four readers who had this one called it real.") + fig("v136_upper_133", "Upper layer of a second simulated eye that no reader had seen before", "Simulated", "All four readers who had this one called it real.")
upper += fig("v136_upper_137_export", "The first of these simulated eyes straight from the simulated camera", "The first, straight from the camera", "All other simulated pictures here are softened the way a printed figure is.") + fig("v136_deep_now_export", "The deep layer above straight from the simulated camera", "The deep layer above, straight from the camera")
new = f'''<section aria-labelledby="h-now">
    <h2 id="h-now">24 Dec: real vessels cast a shadow on the layer below</h2>
    <p>Today I found out what my deep layer was missing. In real scans, deep vessels are dimmer wherever a bright vessel runs in the upper layer above them. In three of four published pairs of pictures the brightest deep vessels lose about 40% there. In the fourth pair the effect is weaker. My simulated camera had no such shadow. Now it has.</p>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>How bright the brightest deep vessels are, by what lies above them</b><br>Times the mean of the deep picture. Real: mean of three published pairs. Mine: means of nine eyes each</figcaption>
      <svg viewBox="0 0 660 246" role="img" aria-label="Real eyes fall from 4.4 under dark places to 2.5 under bright vessels. Mine before stayed at 3.7 to 3.8. Mine now fall from 4.3 to 2.9.">
        {lines}
      </svg>
    </figure>
    <div class="plate">
      <h3>The deep layer, 3 mm across: one simulated eye before and now, and two real ones</h3>
      <div class="figs strip">
        {deep}
      </div>
    </div>
    <p>It is not enough yet. Six new readers still picked out my deep pictures in 59 of 60 cases. They say that my deep vessels break into short pieces, that the net stops too sharply at the dark centre, and that nothing is ever hazy.</p>
    <h3>The upper layer holds up on nine eyes that nobody had seen</h3>
    <p>I repeated the test for the upper layer with nine fresh eyes and six new readers. Only 13 of their 60 answers were right.</p>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>How often a picture was called real</b><br>36 looks at my pictures, 24 looks at four published pictures</figcaption>
      <svg viewBox="0 0 660 72" role="img" aria-label="My pictures 81 percent, published real ones 25 percent.">
        {called}
      </svg>
    </figure>
    <div class="plate">
      <div class="figs strip">
        {upper}
      </div>
    </div>
    <h3>What comes next</h3>
    <ul class="plain">
      <li>Longer, unbroken vessels in the deep layer. My deep threads lie too close together for the camera, the same fault that the upper layer had.</li>
      <li>The rules for the new vessels are in the package since 18:17 UTC. Their final numbers follow once a review of the code is worked in.</li>
    </ul>
    <p class="note">Real eye 1: Sacconi et al. 2020, Scientific Reports, <a href="https://doi.org/10.1038/s41598-019-57034-1">doi:10.1038/s41598-019-57034-1</a>. Real eye 2: Singer, Ashimatey et al. 2020, PLOS ONE, <a href="https://doi.org/10.1371/journal.pone.0233871">doi:10.1371/journal.pone.0233871</a>. Both CC BY 4.0, cut out and resized. The third pair of the chart is in Terheyden et al. 2020 (<a href="https://doi.org/10.1371/journal.pone.0230260">doi:10.1371/journal.pone.0230260</a>), the fourth in Zheng et al. 2026 (<a href="https://doi.org/10.1167/iovs.67.10.16">doi:10.1167/iovs.67.10.16</a>). My settings were chosen against numbers taken from these same pictures, so this shows likeness to them, not to every scan. The readers are AI vision models, not doctors.</p>
  </section>

  <details class="archive" id="archive-real-trees"><summary>24 Dec, 16:46 UTC: as much like tiny trees as real eyes<span>Six readers mark my pictures 4.9 of 7 and real ones 5.0.</span></summary>

  '''
i = t.index('id="h-now"'); s = t.rfind("<section", 0, i); e = t.index("</section>", i) + 10
old = t[s:e].replace('id="h-now"', 'id="h-real-trees"').replace('aria-labelledby="h-now"', 'aria-labelledby="h-real-trees"')
t = t[:s] + new + old + "\n\n  </details>\n" + t[e:]
a = '<div class="updated">Updated 24 Dec 2026, '; assert t.count(a) == 1, t[t.index('<div class="updated">'):][:200]
j = t.index(a); k = t.index("</div>", j) + 6; was = t[j:k]; stamp = was[len(a):][:5]
now_ = f'<div class="updated">Updated 24 Dec 2026, {T} UTC · <a href="#h-now">real vessels cast a shadow on the layer below</a>, and the upper layer holds up on nine new eyes.</div>'
t = t.replace(was, now_)
h = '<details class="earlier"><summary>Earlier updates (102), newest first</summary>\n'; assert t.count(h) == 1
t = t.replace(h, h.replace("(102)", "(103)") + "    " + was.replace(f"Updated 24 Dec 2026, {stamp} UTC ·", f"Earlier, 24 Dec, {stamp} UTC:").replace("#h-now", "#h-real-trees") + "\n")
open(P + "/index.html", "w").write(t)
print(len(t), t.count('id="h-now"'), t.count('id="h-real-trees"'), stamp)
