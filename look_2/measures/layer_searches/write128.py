import json, sys
import numpy as np
P,T=sys.argv[1],sys.argv[2]
t=open(P+"/index.html").read()
d=json.load(open("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p/page128.json"))
at=np.array(d["at"],float); R=np.array(d["real"]); B=np.array(d["before"]); A=np.array(d["after"]); keep=(at>=10)&(at<=50)
X=lambda v: 60+(v-10)*12.0
Y=lambda v: 215-(v-0.4)*290
def line(v,c,dash=""): return f'<polyline points="{" ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in zip(at[keep],v[keep]))}" fill="none" stroke="{c}" stroke-width="2"{dash}/>'
band=" ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in zip(at[keep],R.max(0)[keep]))+" "+" ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in list(zip(at[keep],R.min(0)[keep]))[::-1])
grid="".join(f'<line x1="60" x2="540" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--line)" stroke-width="1"/><text x="52" y="{Y(v)+4:.1f}" text-anchor="end">{int(round(100*v))}%</text>' for v in (0.4,0.6,0.8,1.0))
ticks="".join(f'<text x="{X(v):.1f}" y="237" text-anchor="middle">{v}</text>' for v in (10,20,30,40,50))
end=lambda v,s,dy: f'<text class="label" x="{X(20)+8:.1f}" y="{Y(v[3])+dy:.1f}">{s}</text>'
svg=f'''<figure class="linechart">
      <figcaption><b>How bright it is beside a larger vessel</b><br>Against the mean brightness of the fine net, by the distance from the wall of the vessel</figcaption>
      <svg viewBox="0 0 700 262" role="img" aria-label="At 20 micrometres from the wall real scans have {R.mean(0)[3]*100:.0f} percent of the brightness of the net, the package today {B.mean(0)[3]*100:.0f}, with the repairs {A.mean(0)[3]*100:.0f}.">
        <g>{grid}{ticks}<text x="300" y="258" text-anchor="middle">micrometres from the wall</text></g>
        <polygon points="{band}" fill="var(--band)"/>
        {line(R.mean(0),"var(--ink)")}
        {line(B.mean(0),"var(--muted)",' stroke-dasharray="4 4"')}
        {line(A.mean(0),"var(--accent)")}
        <text class="label" x="552" y="{Y(1.02)-14:.1f}">real scans</text>
        <text class="label" x="552" y="{Y(1.02)+4:.1f}">and mine meet here</text>
      </svg>
      <div class="legend"><span><i style="width:1.4rem;height:0;border-top:2px solid var(--ink)"></i>five real scans (band: from lowest to highest)</span><span><i style="width:1.4rem;height:0;border-top:2px dashed var(--muted)"></i>the package today</span><span><i style="width:1.4rem;height:0;border-top:2px solid var(--accent)"></i>with the repairs</span></div>
    </figure>'''
eyes="".join(f'<figure><img src="img/v128_eye_{k}.png" alt="Simulated eye {k}, as the simulated camera exports it" width="300" height="300" loading="lazy"><figcaption><b>Eye {k}</b></figcaption></figure>\n        ' for k in range(101,109))
new=f'''<section aria-labelledby="h-now">
    <h2 id="h-now">Night of 23 Dec: the package draws the new pictures by itself</h2>
    <p>The new vessels and the new camera are in the package, on your development branch since 22:04 UTC. One command (<code>octa_dataset OUT --eyes 0-9</code>) now writes such pictures with their labels and the truth in depth.</p>
    <div class="plate">
      <h3>Eyes that I did not tune on: the first eight of forty</h3>
      <div class="figs strip">
        {eyes}
      </div>
    </div>
    <p>All forty came out of the command without a crash. By my measures they lie almost as near to the real scans as the nine eyes that I tuned on. These are straight from the simulated camera, 3&nbsp;mm across.</p>
    <h3>What fresh eyes found in the new code</h3>
    <p>Two readers who had not seen the code went over it. Both found real faults. The two that you can see in a picture:</p>
    <ul class="plain">
      <li><b>Arteries had lost their free band.</b> In a real eye no capillaries lie right beside an artery. The older vessels kept that band; the new ones did not. That is why my larger vessels had rough walls.</li>
      <li><b>A quarter of the larger vessels was cut back by mistake.</b> A rule meant for vessels that turn round also took ordinary branches. What was left thinned too soon.</li>
    </ul>
    <div class="plate">
      <h3>The same 0.8 mm before and after the repairs, and a real scan</h3>
      <div class="figs">
        <figure><img src="img/v128_sq_before.png" alt="Square of a simulated eye as the package draws it today: the lower vessel thins out" width="300" height="300" loading="lazy"><figcaption><b>The package today</b>The lower vessel frays out to the left.</figcaption></figure>
        <figure><img src="img/v128_sq_after.png" alt="The same square with the repairs: the lower vessel keeps its width and forks" width="300" height="300" loading="lazy"><figcaption><b>With the repairs</b>It keeps its width and forks.</figcaption></figure>
        <figure><img src="img/v128_sq_real.png" alt="Square of the same size from a published real scan" width="300" height="300" loading="lazy"><figcaption><b>Real scan 1</b>Another eye, for the look of it (credit below).</figcaption></figure>
        <figure><img src="img/v128_sq_before_export.png" alt="The first square straight from the simulated camera" width="300" height="300" loading="lazy"><figcaption><b>Today, straight from the camera</b></figcaption></figure>
        <figure><img src="img/v128_sq_after_export.png" alt="The second square straight from the simulated camera" width="300" height="300" loading="lazy"><figcaption><b>Repaired, straight from the camera</b></figcaption></figure>
      </div>
    </div>
    <p class="note">The first two squares are softened the way a printed figure is, because the real one comes from an article.</p>
    {svg}
    <p>The repairs bring the band most of the way to the real scans. They are a trial on three eyes so far and are being built into the package now.</p>
    <h3>What still sets mine apart</h3>
    <p>Look at the real square: its fine vessels run into the larger one at a slant, all along it, like the barbs of a feather. Mine meet it more squarely and break up into short strokes. That is my own first look, not a reader’s. It is the nearest thing to what you described, and I take it up next.</p>
    <h3>What comes next</h3>
    <ul class="plain">
      <li>Tonight: the repairs go into the package, and a search over 38 numbers sets the new rules and the camera together.</li>
      <li>Then: another blind test with new readers, and the fine vessels that run into larger ones.</li>
      <li>After that: the deeper layers. Nobody has compared them with real scans yet, and in the one I looked at the dark centre is too wide.</li>
    </ul>
    <p class="note">Real scan 1 is a published picture of a control eye: Sacconi et al. 2020, Scientific Reports, <a href="https://doi.org/10.1038/s41598-019-57034-1">doi:10.1038/s41598-019-57034-1</a>, CC BY 4.0, cut out and enlarged. The curve of the real scans was measured on it and on published pictures in Singer et al. 2020 (<a href="https://doi.org/10.1371/journal.pone.0233871">doi:10.1371/journal.pone.0233871</a>), Terheyden et al. 2020 (<a href="https://doi.org/10.1371/journal.pone.0230260">doi:10.1371/journal.pone.0230260</a>), Kawai et al. 2021 (<a href="https://doi.org/10.1167/tvst.10.13.16">doi:10.1167/tvst.10.13.16</a>) and Zheng et al. 2026 (<a href="https://doi.org/10.1167/iovs.67.10.16">doi:10.1167/iovs.67.10.16</a>).</p>
  </section>

  <details class="archive" id="archive-evening"><summary>The evening of 23 Dec: near enough to pass alone, not yet side by side<span>Six whole pictures beside two real scans, what blind readers made of them, and the drift of the eye.</span></summary>

  '''
i=t.index('id="h-now"'); s=t.rfind('<section',0,i); e=t.index('</section>',i)+10
old=t[s:e].replace('id="h-now"','id="h-evening"').replace('aria-labelledby="h-now"','aria-labelledby="h-evening"')
t=t[:s]+new+old+"\n\n  </details>\n"+t[e:]
a='<div class="updated">Updated 23 Dec 2026, 17:32 UTC · <a href="#h-now">'
assert t.count(a)==1
j=t.index(a); k=t.index('</div>',j)+6; was=t[j:k]
now=f'<div class="updated">Updated 23 Dec 2026, {T} UTC · <a href="#h-now">the package draws the new pictures by itself</a>: eight of forty eyes that I did not tune on, and two faults that fresh readers found, before and after the repair.</div>'
t=t.replace(was,now)
h='<details class="earlier"><summary>Earlier updates (96), newest first</summary>\n'
assert t.count(h)==1
t=t.replace(h,h.replace("(96)","(97)")+"    "+was.replace("Updated 23 Dec 2026, 17:32 UTC ·","Earlier, 23 Dec, 17:32 UTC:").replace('#h-now','#h-evening')+"\n")
open(P+"/index.html","w").write(t)
print(len(t), t.count('id="h-now"'), t.count('id="h-evening"'))
