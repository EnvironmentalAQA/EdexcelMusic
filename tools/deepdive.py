"""A* deep dives: step-by-step breakdowns, SVG diagrams and step-through animations.

Content lives in deep/*.py. Each file defines DEEP, a list of dicts:

    dict(topic="<topic slug>", title="...", intro="<html>", blocks=[block, ...])

A block is a tuple whose first item names its kind (all text is HTML):

    ("h", "Sub-heading")
    ("p", "Paragraph")
    ("steps", [("Step title", "explanation"), ...])          numbered breakdown
    ("fig", "<svg ...>", "caption")                            static diagram
    ("anim", "Title", "<svg ...>", ["caption 1", ...])          step-through animation:
         inside the SVG, data-s="3" shows an element from step 3 on, data-only="2 3" only at
         steps 2 and 3, data-hl="4" highlights it at step 4. SMIL <animate>/<animateMotion>
         may be used for looping motion.
    ("model", "Question", marks, ["point", ...], "examiner comment")   one bullet per mark
    ("essay", "Question", [("paragraph html", "annotation"), ...], "verdict")   annotated model essay
    ("table", ["head", ...], [["cell", ...], ...])
    ("flow", ["box", ...])                                      arrow chain
    ("timeline", [("date", "event"), ...])
    ("tip", "A* insight")
    ("pitfalls", ["mistake", ...])
    ("check", [("question", "answer"), ...])                    reveal-the-answer self test

`python tools/deepdive.py` (also run at the end of build.py) writes site/deep.css and site/deep.js and injects the deep
dives into site/notes/<slug>.html, site/topic/<slug>.html and site/notes.html. Running it again replaces what it added.
"""
import glob
import html as H
import importlib.util
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
DEEP_DIR = os.path.join(ROOT, "deep")
MARK = re.compile(r"<!--dk-->.*?<!--/dk-->", re.S)


def load():
    out = {}
    import sys
    if DEEP_DIR not in sys.path:
        sys.path.insert(0, DEEP_DIR)                   # content files may `from _svg import *`
    for f in sorted(glob.glob(os.path.join(DEEP_DIR, "[!_]*.py"))):
        spec = importlib.util.spec_from_file_location("deep_" + os.path.basename(f)[:-3], f)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for d in getattr(mod, "DEEP", []):
            if d["topic"] in out:                       # a second file adds blocks to the same topic
                out[d["topic"]]["blocks"] += d["blocks"]
            else:
                out[d["topic"]] = dict(d, blocks=list(d["blocks"]))
    return out


# ----------------------------------------------------------------------------- rendering
def _svg(svg, label):
    svg = svg.strip()
    if 'role="img"' not in svg:
        svg = svg.replace("<svg", f'<svg role="img" aria-label="{H.escape(label, True)}"', 1)
    if "xmlns" not in svg:
        svg = svg.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    return svg


def block(b, n):
    k = b[0]
    if k == "h":
        return f"<h4>{b[1]}</h4>"
    if k == "p":
        return f"<p>{b[1]}</p>"
    if k == "steps":
        return '<ol class="dk-steps">' + "".join(f"<li><b>{t}</b><div>{x}</div></li>" for t, x in b[1]) + "</ol>"
    if k == "fig":
        return f'<figure class="dk-fig">{_svg(b[1], re.sub("<[^>]+>", "", b[2]))}<figcaption>{b[2]}</figcaption></figure>'
    if k == "anim":
        title, svg, caps = b[1], b[2], b[3]
        lis = "".join(f"<li>{c}</li>" for c in caps)
        return (f'<figure class="dk-anim" data-steps="{len(caps)}"><figcaption class="dk-at"><b>Animation:</b> {title}</figcaption>'
                f'<div class="dk-stage">{_svg(svg, re.sub("<[^>]+>", "", title))}</div>'
                f'<ol class="dk-caps" aria-live="polite">{lis}</ol>'
                '<div class="dk-ctl"><button type="button" data-a="first" aria-label="Back to the start">&#8676;</button>'
                '<button type="button" data-a="prev" aria-label="Previous step">&#8592; Back</button>'
                '<button type="button" data-a="play" class="dk-play">&#9654; Play</button>'
                '<button type="button" data-a="next" aria-label="Next step">Next &#8594;</button>'
                '<span class="dk-n"></span></div></figure>')
    if k == "model":
        q, marks, pts, ex = b[1], b[2], b[3], (b[4] if len(b) > 4 else "")
        out = (f'<div class="dk-model"><div class="dk-q"><span class="dk-tag">Full-marks answer</span> {q} '
               f'<span class="dk-marks">[{marks} mark{"s" if marks != 1 else ""}]</span></div><ol>')
        out += "".join(f'<li>{p}<span class="dk-tick" aria-hidden="true">&#10003;</span></li>' for p in pts) + "</ol>"
        if ex:
            out += f'<p class="dk-ex"><b>Why this gets full marks:</b> {ex}</p>'
        return out + "</div>"
    if k == "essay":
        q, paras, verdict = b[1], b[2], (b[3] if len(b) > 3 else "")
        out = f'<div class="dk-essay"><div class="dk-q"><span class="dk-tag">Annotated top-band answer</span> {q}</div>'
        for p, note in paras:
            out += f'<div class="dk-para"><div class="dk-txt">{p}</div><aside class="dk-note">{note}</aside></div>'
        if verdict:
            out += f'<p class="dk-ex"><b>Examiner verdict:</b> {verdict}</p>'
        return out + "</div>"
    if k == "table":
        head, rows = b[1], b[2]
        return ('<div class="dk-tw"><table class="dk-table"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
                + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")
    if k == "flow":
        return '<div class="dk-flow">' + '<span class="dk-arr" aria-hidden="true">&#8594;</span>'.join(f'<div class="dk-box">{x}</div>' for x in b[1]) + "</div>"
    if k == "timeline":
        return '<ol class="dk-tl">' + "".join(f'<li><span class="dk-d">{d}</span><div>{x}</div></li>' for d, x in b[1]) + "</ol>"
    if k == "tip":
        return f'<div class="dk-tip"><b>A* insight</b> {b[1]}</div>'
    if k == "pitfalls":
        return '<div class="dk-pit"><b>Traps that cost top candidates marks</b><ul>' + "".join(f"<li>{x}</li>" for x in b[1]) + "</ul></div>"
    if k == "check":
        return ('<div class="dk-check"><b>Test yourself</b>' + "".join(
            f'<details><summary>{q}</summary><div>{a}</div></details>' for q, a in b[1]) + "</div>")
    raise ValueError(f"unknown deep-dive block {k!r}")


def render(d):
    body = "".join(block(b, i) for i, b in enumerate(d["blocks"]))
    intro = f'<p class="dk-intro">{d["intro"]}</p>' if d.get("intro") else ""
    return (f'<!--dk--><section class="deep" id="deep"><div class="dk-head"><span class="dk-badge">A* deep dive</span>'
            f'<h2>{d["title"]}</h2></div>{intro}{body}</section><!--/dk-->')


# ----------------------------------------------------------------------------- injection
def _head(page, rel):
    page = MARK.sub("", page)
    page = page.replace("</head>", f'<!--dk--><link rel="stylesheet" href="{rel}deep.css"><!--/dk--></head>', 1)
    return page.replace("</body>", f'<!--dk--><script src="{rel}deep.js" defer></script><!--/dk--></body>', 1)


def _rw(path, fn):
    if not os.path.exists(path):
        return False
    s = open(path, encoding="utf-8").read()
    t = fn(s)
    if t != s:
        open(path, "w", encoding="utf-8", newline="").write(t)
    return True


def inject(site=SITE):
    deep = load()
    open(os.path.join(site, "deep.css"), "w", encoding="utf-8").write(CSS)
    open(os.path.join(site, "deep.js"), "w", encoding="utf-8").write(JS)
    done = []
    for slug, d in deep.items():
        sec = render(d)

        def notes(s, sec=sec):
            s = _head(s, "../")
            s, n = re.subn(r'(<div class="ntoc">.*?)(</div>)',
                           lambda m: m.group(1) + '<!--dk--> <a href="#deep" class="dk-toc">A* deep dive</a><!--/dk-->' + m.group(2) + sec, s, count=1, flags=re.S)
            if not n:
                s = s.replace('<div class="notes">', sec + '<div class="notes">', 1)
            return s

        def topic(s, sec=sec):
            s = _head(s, "../")
            return re.sub(r'(<div class="panel on" id="tn">)', lambda m: m.group(1) + sec.replace('id="deep"', 'id="deep-t"'), s, count=1)

        ok = _rw(os.path.join(site, "notes", slug + ".html"), notes)
        _rw(os.path.join(site, "topic", slug + ".html"), topic)
        if ok:
            done.append((slug, d["title"]))

    def index(s):
        s = _head(s, "")
        for slug, _ in done:
            s = s.replace(f'href="notes/{slug}.html">', f'href="notes/{slug}.html"><!--dk--><span class="dk-badge sm">A*</span><!--/dk-->', 1)
        links = " ".join(f'<a href="notes/{sl}.html#deep">{t}</a>' for sl, t in done)
        banner = (f'<!--dk--><div class="dk-banner"><b><span class="dk-badge">A* deep dives</span> {len(done)} topics broken down step by step for full marks</b>'
                  f'<p>Diagrams, step-through animations, full-marks model answers and the traps that cost top candidates marks. '
                  f'Topics marked <span class="dk-badge sm">A*</span> below have one.</p><div class="dk-links">{links}</div></div><!--/dk-->')
        m = re.search(r'<h2 class="nsec"|<div class="notes-grid"', s)
        return s[:m.start()] + banner + s[m.start():] if m else s

    if done:
        _rw(os.path.join(site, "notes.html"), index)
    print(f"Deep dives: {len(done)} topics injected" + (f" (no notes page for: {', '.join(sorted(set(deep) - {d for d, _ in done}))})" if len(done) < len(deep) else ""))
    return done


CSS = r"""
.deep{margin:18px 0 26px;padding:20px 22px;border:2px solid var(--accent,#2f6fdf);border-radius:14px;background:var(--card,#fff);box-shadow:var(--shadow,none)}
.deep h2{margin:0;font-size:1.35em}.deep h4{margin:22px 0 6px;font-size:1.08em;color:var(--accent-2,var(--accent,#2f6fdf))}
.dk-head{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:6px}
.dk-badge{display:inline-block;background:linear-gradient(135deg,#d4a017,#b8860b);color:#fff;font-weight:700;font-size:.78em;padding:3px 9px;border-radius:999px;letter-spacing:.03em;vertical-align:middle}
.dk-badge.sm{font-size:.68em;padding:1px 7px;margin-left:6px}
.dk-intro{font-size:1.04em;color:var(--muted,#555)}
.dk-steps{counter-reset:dk;list-style:none;padding:0;margin:10px 0}
.dk-steps>li{counter-increment:dk;position:relative;padding:8px 12px 8px 46px;margin:8px 0;border-left:3px solid var(--accent-soft,#dde7fb);background:var(--soft,#f3f3f3);border-radius:8px}
.dk-steps>li:before{content:counter(dk);position:absolute;left:10px;top:8px;width:26px;height:26px;border-radius:50%;background:var(--accent,#2f6fdf);color:#fff;font-weight:700;text-align:center;line-height:26px;font-size:.85em}
.dk-steps>li>div{margin-top:2px}
.dk-fig,.dk-anim{margin:16px 0;padding:12px;border:1px solid var(--line,#ddd);border-radius:12px;background:var(--paper,#fafafa)}
.dk-fig svg,.dk-anim svg{width:100%;height:auto;max-height:520px;display:block;margin:0 auto}
.deep svg text{fill:var(--ink,#222);font-family:Inter,Segoe UI,Arial,sans-serif}
.deep svg .lt{fill:#fff}.deep svg .mu{fill:var(--muted,#666)}
.deep svg .ln{stroke:var(--ink,#222);fill:none}.deep svg .bx{fill:var(--card,#fff);stroke:var(--line,#bbb)}
.dk-fig figcaption{font-size:.9em;color:var(--muted,#666);margin-top:8px;text-align:center}
.dk-at{font-size:.95em;margin-bottom:8px}
.dk-caps{margin:10px 0 0;padding-left:22px;min-height:3.2em}
.dk-anim.js .dk-caps{list-style:none;padding:10px 12px;background:var(--card,#fff);border-radius:8px;border:1px solid var(--line,#ddd)}
.dk-anim.js .dk-caps li{display:none}.dk-anim.js .dk-caps li.on{display:block;animation:dkf .35s}
.dk-ctl{display:none;gap:8px;align-items:center;flex-wrap:wrap;margin-top:10px}.dk-anim.js .dk-ctl{display:flex}
.dk-ctl button{font:inherit;font-size:.9em;padding:6px 12px;border-radius:8px;border:1px solid var(--line,#ccc);background:var(--card,#fff);color:var(--ink,#222);cursor:pointer}
.dk-ctl button:hover{border-color:var(--accent,#2f6fdf)}.dk-ctl .dk-play{background:var(--accent,#2f6fdf);color:#fff;border-color:transparent}
.dk-n{font-size:.85em;color:var(--muted,#666);margin-left:auto}
.dk-anim.js [data-s],.dk-anim.js [data-only]{transition:opacity .45s}
.dk-anim.js .dk-hide{opacity:0;pointer-events:none}
.dk-anim.js .dk-on{filter:drop-shadow(0 0 5px #f5b301) drop-shadow(0 0 2px #f5b301)}
@keyframes dkf{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
.dk-model,.dk-essay{margin:16px 0;border:1px solid var(--ms-line,#cfe5e1);background:var(--ms,#f1f7f6);border-radius:12px;padding:12px 16px}
.dk-q{font-weight:600}.dk-tag{display:inline-block;font-size:.72em;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:#fff;background:var(--good,#2f8f4e);padding:2px 8px;border-radius:6px;margin-right:6px;vertical-align:2px}
.dk-marks{color:var(--muted,#666);font-weight:500}
.dk-model ol{margin:8px 0;padding-left:24px}.dk-model li{margin:4px 0}.dk-tick{color:var(--good,#2f8f4e);font-weight:700;margin-left:6px}
.dk-ex{font-size:.93em;margin:8px 0 0;padding-top:8px;border-top:1px dashed var(--ms-line,#cfe5e1)}
.dk-para{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:14px;margin:12px 0}
.dk-txt{background:var(--card,#fff);padding:10px 12px;border-radius:8px;border:1px solid var(--line,#ddd)}
.dk-note{font-size:.88em;background:#fff6d6;color:#4a3b00;border-left:4px solid #d4a017;padding:8px 10px;border-radius:6px}
[data-theme=dark] .dk-note{background:#3a3214;color:#f3e3a6}
@media(max-width:760px){.dk-para{grid-template-columns:1fr}}
.dk-tw{overflow-x:auto;margin:12px 0}.dk-table{border-collapse:collapse;width:100%;font-size:.93em}
.dk-table th,.dk-table td{border:1px solid var(--line,#ddd);padding:7px 9px;text-align:left;vertical-align:top}.dk-table th{background:var(--soft,#f2f2f2)}
.dk-flow{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:12px 0}
.dk-box{background:var(--accent-soft,#e8effc);border:1px solid var(--accent,#2f6fdf);border-radius:10px;padding:8px 11px;font-size:.92em;max-width:260px}
.dk-arr{color:var(--accent,#2f6fdf);font-weight:700;font-size:1.2em}
.dk-tl{list-style:none;padding:0 0 0 18px;margin:12px 0;border-left:3px solid var(--accent,#2f6fdf)}
.dk-tl li{position:relative;margin:0 0 12px 0;padding-left:12px}.dk-tl li:before{content:"";position:absolute;left:-27px;top:6px;width:13px;height:13px;border-radius:50%;background:var(--accent,#2f6fdf);border:3px solid var(--card,#fff)}
.dk-d{display:inline-block;font-weight:700;color:var(--accent-2,var(--accent,#2f6fdf));min-width:90px}
.dk-tip{margin:14px 0;padding:10px 14px;border-radius:10px;background:#fff6d6;color:#4a3b00;border:1px solid #e8cf73}
.dk-tip b:first-child{color:#8a6100;margin-right:4px}[data-theme=dark] .dk-tip{background:#3a3214;color:#f3e3a6;border-color:#6b5a1d}[data-theme=dark] .dk-tip b:first-child{color:#ffd76a}
.dk-pit{margin:14px 0;padding:10px 14px;border-radius:10px;border:1px solid var(--bad,#c2413b);background:rgba(194,65,59,.06)}.dk-pit b{color:var(--bad,#c2413b)}.dk-pit ul{margin:6px 0 0}
.dk-check{margin:16px 0}.dk-check details{border:1px solid var(--line,#ddd);border-radius:8px;padding:8px 12px;margin:6px 0;background:var(--card,#fff)}
.dk-check summary{cursor:pointer;font-weight:600}.dk-check details>div{margin-top:6px;color:var(--ink,#222)}
.dk-banner{margin:10px 0 22px;padding:16px 18px;border:2px solid #d4a017;border-radius:14px;background:var(--card,#fff)}
.dk-banner p{margin:6px 0 10px;color:var(--muted,#666)}.dk-links{display:flex;flex-wrap:wrap;gap:6px}
.dk-links a{font-size:.88em;padding:4px 10px;border-radius:999px;border:1px solid var(--line,#ddd);text-decoration:none;background:var(--soft,#f3f3f3)}
.dk-toc{font-weight:700;color:#b8860b!important}
@media print{.deep{border:1px solid #999;box-shadow:none}.dk-ctl{display:none!important}.dk-anim.js .dk-caps li{display:list-item}.dk-anim.js .dk-hide{opacity:1}}
"""

JS = r"""(function(){
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
function has(attr,n){return attr&&(' '+attr+' ').indexOf(' '+n+' ')>=0}
function setup(fig){
  var n=+fig.getAttribute('data-steps')||1,i=1,timer=null,svg=fig.querySelector('svg');
  var caps=fig.querySelectorAll('.dk-caps li'),cnt=fig.querySelector('.dk-n'),play=fig.querySelector('.dk-play');
  fig.classList.add('js');
  if(reduce&&svg&&svg.pauseAnimations){try{svg.pauseAnimations()}catch(e){}}
  function show(k){
    i=Math.max(1,Math.min(n,k));
    fig.querySelectorAll('[data-s]').forEach(function(el){
      var s=el.getAttribute('data-s');var lo=+s.split('-')[0],hi=s.indexOf('-')>0?+s.split('-')[1]:1e9;
      el.classList.toggle('dk-hide',i<lo||i>hi)});
    fig.querySelectorAll('[data-only]').forEach(function(el){el.classList.toggle('dk-hide',!has(el.getAttribute('data-only'),i))});
    fig.querySelectorAll('[data-hl]').forEach(function(el){el.classList.toggle('dk-on',has(el.getAttribute('data-hl'),i))});
    caps.forEach(function(c,j){c.classList.toggle('on',j==i-1)});
    if(cnt)cnt.textContent='Step '+i+' of '+n;
  }
  function stop(){if(timer){clearInterval(timer);timer=null}play.innerHTML='&#9654; Play'}
  function go(){if(timer){stop();return}if(i>=n)show(1);play.innerHTML='&#10074;&#10074; Pause';
    timer=setInterval(function(){if(i>=n){stop();return}show(i+1)},3200)}
  fig.querySelector('.dk-ctl').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var a=b.getAttribute('data-a');
    if(a=='play')return go();stop();if(a=='next')show(i+1);else if(a=='prev')show(i-1);else if(a=='first')show(1)});
  fig.setAttribute('tabindex','0');
  fig.addEventListener('keydown',function(e){if(e.key=='ArrowRight'){stop();show(i+1)}else if(e.key=='ArrowLeft'){stop();show(i-1)}});
  show(1);
}
function init(){document.querySelectorAll('.dk-anim').forEach(setup)}
if(document.readyState=='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
"""

if __name__ == "__main__":
    inject()
