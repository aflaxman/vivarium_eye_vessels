import sys
P, T = sys.argv[1], sys.argv[2]
t = open(P + "/index.html").read()


def fig(name, alt, title, text=""):
    return f'<figure><img src="img/{name}.png" alt="{alt}" width="300" height="300" loading="lazy" style="image-rendering:auto"><figcaption><b>{title}</b>{text}</figcaption></figure>\n        '


far, real, now = (35, 65, 100, 140, 180), (0.563, 0.266, 0.335, 0.345, 0.099), (0.565, 0.448, 0.335, 0.355, 0.094)
x = lambda d: 60 + (d - 35) / 145 * 432
y = lambda v: 214 - v / 0.6 * 186
lines = "".join(f'<line x1="60" x2="492" y1="{y(v):.0f}" y2="{y(v):.0f}" stroke="var(--rule, var(--muted))" stroke-opacity="0.35"/><text x="48" y="{y(v) + 4:.0f}" text-anchor="end">{v}</text>' for v in (0, 0.2, 0.4, 0.6))
for v, ink in ((now, "var(--accent)"), (real, "var(--ink)")):
    lines += f'<polyline fill="none" stroke="{ink}" stroke-width="2.5" points="' + " ".join(f"{x(d):.0f},{y(q):.0f}" for d, q in zip(far, v)) + '"/>' + "".join(f'<circle cx="{x(d):.0f}" cy="{y(q):.0f}" r="4" fill="{ink}"/>' for d, q in zip(far, v))
lines += f'<text class="label" x="{x(65) + 10:.0f}" y="{y(0.448) - 8:.0f}">Mine 0.45</text><text class="label" x="{x(65) - 8:.0f}" y="{y(0.266) + 22:.0f}" text-anchor="middle">Real 0.27</text>'
lines += "".join(f'<text x="{x(d):.0f}" y="238" text-anchor="middle">{d}</text>' for d in far) + '<text x="506" y="238">µm away</text>'
whole = fig("v137_deep_before", "Deep layer of a simulated eye as the version on GitHub makes it: an even net with a sharply cut dark centre", "On GitHub until now", "Simulated.") + fig("v137_deep_now", "The same simulated eye with the new rules: vessels of unequal strength and a softer edge of the dark centre", "New", "The same simulated eye.")
whole += fig("v137_deep_real_1", "Published picture of the deep layer of a healthy eye", "Real eye 1", "Published picture (credit below).") + fig("v137_deep_real_2", "Published picture of the deep layer of a second healthy eye; the letter E is from the article", "Real eye 2", "The letter is from the article.")
stars = fig("v137_star_real_1", "Meeting point of vessels in the first real eye: bent vessels join in steps, and the space between them is full", "Real eye 1") + fig("v137_star_real_2", "Meeting point of vessels in the second real eye", "Real eye 2") + fig("v137_star_sim_173", "Meeting point of vessels in a simulated eye: straight bright arms run into one point, with black gaps between them", "Simulated") + fig("v137_star_sim_176", "Meeting point of vessels in a second simulated eye, with straight bright arms", "Simulated")
centre = fig("v137_centre_now", "Dark centre of the new simulated deep layer, 1.5 mm across", "New, dark centre", "1.5 mm across.") + fig("v137_centre_real_1", "Dark centre of the first real eye, 1.5 mm across", "Real eye 1, dark centre") + fig("v137_deep_now_export", "The new deep layer straight from the simulated camera", "The new deep layer, straight from the camera", "The other simulated pictures here are softened the way a printed figure is.")
new = f'''<section aria-labelledby="h-now">
    <h2 id="h-now">25 Dec: a better deep layer, and the star that still gives it away</h2>
    <p>Overnight, readers put versions of my deep layer in order, round after round, beside four published pictures. Then three new readers compared the winner with the version on GitHub. The new one came first in all nine comparisons. It goes to GitHub next.</p>
    <div class="plate">
      <h3>The deep layer, 3 mm across</h3>
      <div class="figs strip">
        {whole}
      </div>
    </div>
    <p>It does not pass for real yet. I showed whole deep pictures of nine new eyes to six other readers, and all 60 answers were right. All six name the same sign first, and it is the one that you named: the spider's web. Where my deep vessels meet, a few straight, bright arms run into one point. In real eyes more and thinner vessels come together. They bend, they join each other on the way, and most of these points are faint.</p>
    <div class="plate">
      <h3>Where vessels meet, 0.8 mm across</h3>
      <div class="figs strip">
        {stars}
      </div>
    </div>
    <figure class="linechart" style="max-width:36rem">
      <figcaption><b>How straight vessels run at a meeting point</b><br>1 = every vessel points straight at it, 0 = chance. Means of four real eyes and of nine simulated ones</figcaption>
      <svg viewBox="0 0 660 246" role="img" aria-label="Real and simulated agree at 35, 100, 140 and 180 micrometres. At 65 micrometres real eyes have 0.27 and mine 0.45.">
        {lines}
      </svg>
    </figure>
    <p>The two agree at every distance but one. About 65 µm from the point, real vessels turn aside or join a neighbour, and mine run straight on. That gives me something to aim at.</p>
    <div class="plate">
      <div class="figs strip">
        {centre}
      </div>
    </div>
    <h3>What comes next</h3>
    <ul class="plain">
      <li>The new rules, their numbers and their documents go to GitHub.</li>
      <li>Then the stars: more, thinner and bent vessels that join in steps, and most of the meeting points faint.</li>
    </ul>
    <p class="note">Real eye 1: Sacconi et al. 2020, Scientific Reports, <a href="https://doi.org/10.1038/s41598-019-57034-1">doi:10.1038/s41598-019-57034-1</a>. Real eye 2: Singer, Ashimatey et al. 2020, PLOS ONE, <a href="https://doi.org/10.1371/journal.pone.0233871">doi:10.1371/journal.pone.0233871</a>. Both CC BY 4.0, cut out and resized. The four real eyes of the chart are these two and those of Terheyden et al. 2020 (<a href="https://doi.org/10.1371/journal.pone.0230260">doi:10.1371/journal.pone.0230260</a>) and Zheng et al. 2026 (<a href="https://doi.org/10.1167/iovs.67.10.16">doi:10.1167/iovs.67.10.16</a>). The squares show the strongest meeting point of each real eye, and the two strongest of nine simulated eyes that lie at least 0.25 mm from the dark centre. My settings were chosen against these same published pictures. The readers are AI vision models, not doctors.</p>
  </section>

  <details class="archive" id="archive-shadow"><summary>24 Dec, 20:24 UTC: real vessels cast a shadow on the layer below<span>And the upper layer holds up on nine eyes that nobody had seen.</span></summary>

  '''
assert t.count('id="h-shadow"') == 0 and t.count('id="archive-shadow"') == 0
i = t.index('id="h-now"'); s = t.rfind("<section", 0, i); e = t.index("</section>", i) + 10
old = t[s:e].replace('id="h-now"', 'id="h-shadow"').replace('aria-labelledby="h-now"', 'aria-labelledby="h-shadow"')
t = t[:s] + new + old + "\n\n  </details>\n" + t[e:]
a = '<div class="updated">Updated 24 Dec 2026, '; assert t.count(a) == 1, t[t.index('<div class="updated">'):][:200]
j = t.index(a); k = t.index("</div>", j) + 6; was = t[j:k]; stamp = was[len(a):][:5]
now_ = f'<div class="updated">Updated 25 Dec 2026, {T} UTC · <a href="#h-now">a better deep layer, and the star that still gives it away</a>.</div>'
t = t.replace(was, now_)
h = '<details class="earlier"><summary>Earlier updates (103), newest first</summary>\n'; assert t.count(h) == 1
t = t.replace(h, h.replace("(103)", "(104)") + "    " + was.replace(f"Updated 24 Dec 2026, {stamp} UTC ·", f"Earlier, 24 Dec, {stamp} UTC:").replace("#h-now", "#h-shadow") + "\n")
open(P + "/index.html", "w").write(t)
import re
ids = re.findall(r'\bid="([^"]+)"', t); twice = sorted({q for q in ids if ids.count(q) > 1}); print(len(t), "ids", len(ids), "twice", twice, stamp)
