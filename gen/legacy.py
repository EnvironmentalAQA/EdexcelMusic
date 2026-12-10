"""Old-specification questions that still fit the current specification.

data/legacy_raw.json (tools/legacy.py) holds every question of every old paper.  Each part is scored against the
current topics with the same keyword rules (bank/topics.py) used for the real current papers; a question is kept when
at least KEEP_SHARE of its marks are in parts that match a current topic strongly and nothing in it is on the
OFFSPEC list (bank/legacy_spec.py).  Kept questions join the topic pages, search and the paper builder, labelled as
old-specification, and every old paper gets its own page listing what was kept.
"""
import html, json, math, os, re
from collections import Counter, defaultdict
import numpy as np
from bank.topics import TOPICS, BY_SLUG, PAPERS
from bank import legacy_spec as LS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "legacy_raw.json")
MANIFEST = os.path.join(ROOT, "official-papers", "legacy", "manifest.json")
PART_MIN = getattr(LS, "PART_MIN", 2.0)
KEEP_SHARE = getattr(LS, "KEEP_SHARE", 0.5)
SIM_MIN = getattr(LS, "SIM_MIN", 0.12)
SIM_WHOLE = getattr(LS, "SIM_WHOLE", 0.07)      # whole question close enough to a current topic (when nothing is off-spec)
ESSAY = re.compile(getattr(LS, "ESSAY", r"\bwrite an essay\b|\bessay on\b"), re.I)
STEM_W = 0.6
OFF = [re.compile(p, re.I) for p in getattr(LS, "OFFSPEC", [])]
MONTH = {"JAN": "January", "FEB": "February", "MAR": "March", "MAY": "May", "JUN": "June", "OCT": "October", "NOV": "November"}
esc = html.escape


def series_name(s):
    return f"{MONTH.get(s[:3], s[:3])} 20{s[3:]}"


def series_key(s):
    mon = {"JAN": 1, "FEB": 2, "MAR": 3, "MAY": 5, "JUN": 6, "OCT": 10, "NOV": 11}
    return (int(s[3:]), mon.get(s[:3], 6))


def norm(s):
    s = s.lower().replace("–", "-").replace("−", "-").replace("’", "'")
    return re.sub(r"\s+", " ", s)


_KW = None


def score(text):
    global _KW
    if _KW is None:
        extra = getattr(LS, "EXTRA_KW", {})       # {slug or slug prefix: [(regex, weight)]} - wording the old papers use
        repl = getattr(LS, "REPLACE_KW", {})     # {slug: [(regex, weight)]} - a topic's own keywords do not suit the old papers
        _KW = [(tp["slug"], [(re.compile(pat, re.I), w) for pat, w in list(repl.get(tp["slug"], tp["kw"])) + [kw for k, v in extra.items() if tp["slug"].startswith(k) for kw in v]])
               for tp in TOPICS]
    t = norm(text)
    out = {}
    for slug, kws in _KW:
        sc = 0.0
        for rx, w in kws:
            n = len(rx.findall(t))
            if n:
                sc += w * min(n, 3)
        if sc:
            out[slug] = sc
    return out


STOP = set("""the and for with that this which from are was were have has had been being their they them these those there then than into onto
when what where while will would should could can may might must also such each other some more most many much only very not but use used using
your you its his her she him who whom whose why how all any both few own same too just over under about above below between during before after
again further once here per out off one two three four five six seven eight nine ten give state name describe explain suggest calculate figure
table graph shows show shown data information answer marks mark question questions part parts following below above space extra student students
scientists scientist investigated investigation results result value values""".split())


def tokens(text):
    w = [x for x in re.findall(r"[a-z][a-z\-]{2,}", norm(text)) if x not in STOP]
    return w + [a + " " + b for a, b in zip(w, w[1:])]


class Sim:
    """TF-IDF over what the site holds for each current topic (notes, practice questions, real current questions)."""
    def __init__(self, corpus):
        self.slugs = [t for t in corpus if corpus[t].strip()]
        docs = [Counter(tokens(corpus[t])) for t in self.slugs]
        df = Counter(w for d in docs for w in d)
        n = len(docs)
        self.idf = {w: math.log((n + 1) / (c + 1)) + 1 for w, c in df.items() if c < n}
        self.vocab = {w: i for i, w in enumerate(self.idf)}
        M = np.zeros((n, len(self.vocab)), dtype=np.float32)
        for i, d in enumerate(docs):
            for w, c in d.items():
                j = self.vocab.get(w)
                if j is not None:
                    M[i, j] = (1 + math.log(c)) * self.idf[w]
        M /= np.linalg.norm(M, axis=1, keepdims=True) + 1e-9
        self.M = M

    def __call__(self, text, extra=""):
        v = np.zeros(len(self.vocab), dtype=np.float32)
        for src, wt in ((text, 1.0), (extra, STEM_W)):
            for w, c in Counter(tokens(src)).items():
                j = self.vocab.get(w)
                if j is not None:
                    v[j] += wt * (1 + math.log(c)) * self.idf[w]
        nv = np.linalg.norm(v)
        if nv == 0:
            return {}
        sims = self.M @ (v / nv)
        return {self.slugs[i]: float(sims[i]) for i in np.argsort(-sims)[:3]}


def site_corpus():
    """Topic -> text, from the site's bank (notes, questions, MCQs), topic summaries and the classified current past papers."""
    import importlib
    out = defaultdict(str)
    for t in TOPICS:
        out[t["slug"]] += " " + t.get("name", "") + " " + str(t.get("summary", "")) + " " + str(t.get("spec", ""))
    try:
        build = importlib.import_module("build")
        res = build.load_bank()
        qs, ms, notes = res[0], res[1], res[2]
        for q in qs:
            out[q.topic] += " " + build.q_text(q)
        for m in ms:
            out[m.topic] += " " + m.stem + " " + " ".join(m.options)
        nl = list(notes.values()) if isinstance(notes, dict) else list(notes or [])
        for n in nl:
            if not (hasattr(n, "topic") and hasattr(n, "sections")):
                continue
            out[n.topic] += " " + " ".join(h + " " + " ".join(b) for h, b in n.sections) + " " + " ".join(k + " " + v for k, v in n.keys)
    except Exception as e:
        print("  legacy: bank not used for similarity:", e)
    try:
        from gen import pastidx
        for it in pastidx.build():
            if it.get("topics"):
                out[it["topics"][0]] += " " + it.get("text", "")
    except Exception as e:
        print("  legacy: current past papers not used for similarity:", e)
    return out


_SIM = None


def sim():
    global _SIM
    if _SIM is None:
        _SIM = Sim(site_corpus())
    return _SIM


def papers_of(slug):
    t = BY_SLUG[slug]
    if t.get("papers"):
        return [int(p) for p in t["papers"]]
    return [p for p, info in PAPERS.items() if t["module"] in info.get("modules", info.get("sections", ()))] or [min(PAPERS)]


def judge(it):
    """(topics, part_topics, share, offspec_hit).  A part counts as on the specification when its keywords (plus the
    stem's) score PART_MIN for a current topic, or its wording is close (SIM_MIN) to what the site holds for a topic."""
    S0 = sim()
    pre = getattr(LS, "SHARED_TOPICS", None) if it.get("shared") else None   # e.g. "rm-": research questions on a shared scenario
    if not pre and getattr(LS, "UNIT_TOPICS", {}).get(it.get("unit")):         # an old unit maps onto known topic families
        pre = tuple(LS.UNIT_TOPICS[it["unit"]])
    only = (lambda d: {k: v for k, v in d.items() if k.startswith(pre)}) if pre else (lambda d: d)
    score_ = lambda t: only(score(t))
    if it.get("unit") in getattr(LS, "KW_ONLY", ()):     # units whose wording resembles current questions on other content
        S = lambda *a: {}
    else:
        S = lambda *a: only(S0(*a))
    st = score_(it["stem"])
    marks, pts, strong = {}, [], 0
    total = sum(max(0, s["marks"]) for s in it["subs"]) or 1
    for s in it["subs"]:
        sc = score_(s["text"])
        tot = {k: v + STEM_W * st.get(k, 0) for k, v in sc.items()}
        for k, v in st.items():
            tot.setdefault(k, STEM_W * v)
        best = max(tot.items(), key=lambda kv: kv[1]) if tot else None
        pick = best[0] if best and best[1] >= PART_MIN else None
        if pick is None:
            sm = S(s["text"], it["stem"])
            if sm:
                top = max(sm.items(), key=lambda kv: kv[1])
                if top[1] >= SIM_MIN:
                    pick = top[0]
        if pick:
            pts.append(pick)
            marks[pick] = marks.get(pick, 0) + max(1, s["marks"])
            strong += max(0, s["marks"])
        else:
            pts.append(None)
    whole = it["stem"] + " " + " ".join(s["text"] for s in it["subs"])
    hit = next((p.pattern for p in OFF if p.search(whole)), None)
    share = strong / total
    if not hit and share < KEEP_SHARE:
        sm = S(whole)
        if sm:
            top = sorted(sm.items(), key=lambda kv: -kv[1])
            if top[0][1] >= SIM_WHOLE or ESSAY.search(whole):
                pts = [pt or top[0][0] for pt in pts]
                marks = {}
                for sb, pt in zip(it["subs"], pts):
                    marks[pt] = marks.get(pt, 0) + max(1, sb["marks"])
                if ESSAY.search(whole):
                    marks = {t: 2 for t, v in top[:2]}
                share = 1.0
    if not marks and pre and it.get("shared") and not hit:       # a question on the shared scenario: its best topic within the prefix
        sm = S(whole)
        slug = max(sm, key=sm.get) if sm else next(t["slug"] for t in TOPICS if t["slug"].startswith(pre))
        marks, pts, share = {slug: max(1, it["marks"])}, [slug] * len(pts), 1.0
    if not marks:
        return [], pts, 0.0, hit
    ranked = sorted(marks.items(), key=lambda kv: -kv[1])
    picks = [ranked[0][0]] + [k for k, m in ranked[1:4] if m >= 2]
    return picks, pts, share, hit


def demand(it):
    t = norm(it["stem"] + " " + " ".join(s["text"] for s in it["subs"]))
    m = it["marks"]
    d = min(m, 25) / 6.0
    for pat, w in ((r"\bexplain\b", 0.3), (r"\bsuggest\b", 0.35), (r"\bevaluate\b", 0.5), (r"\bdiscuss\b", 0.4), (r"\bcalculate\b", 0.2),
                   (r"\b(state|name|give)\b", -0.25), (r"\bdescribe\b", 0.05), (r"\bdeduce\b|\bjustify\b", 0.4), (r"\bessay\b", 1.0)):
        if re.search(pat, t):
            d += w
    return d


_cache = None


def build():
    """(kept_items, papers) - papers: [{unit, series, qp, ms, ins, items(all, each with keep/why)}]"""
    global _cache
    if _cache is not None:
        return _cache
    if not os.path.exists(RAW):
        _cache = ([], [])
        return _cache
    raw = json.load(open(RAW, encoding="utf-8"))
    man = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {}
    kept, papers = [], []
    expect = getattr(LS, "EXPECT_TOTAL", None)     # int or {unit: int}: papers that do not add up were split badly
    for rec in raw:
        unit, s = rec["unit"], rec["series"]
        want = expect.get(unit) if isinstance(expect, dict) else expect
        if want and sum(i["marks"] for i in rec["items"]) != want:
            continue
        if rec["items"] and sum(1 for i in rec["items"] if i.get("ms_page") is not None) < 0.5 * len(rec["items"]):
            continue                                 # mark scheme could not be matched
        label = f"{series_name(s)} · {rec['unit']} (old spec)"
        qp_url = man.get(rec["qp"], rec["qp"])
        ms_url = man.get(rec["ms"], rec["ms"]) if rec.get("ms") else None
        ins_url = man.get(rec["ins"], rec["ins"]) if rec.get("ins") else None
        allq = []
        for it in rec["items"]:
            picks, pts, share, hit = judge({**it, "unit": unit})
            text = re.sub(r"\s+", " ", (it["stem"] + " " + " ".join(sb["text"] for sb in it["subs"]))).strip()
            keep = bool(picks) and share >= KEEP_SHARE and not hit and it["marks"] > 0 and len(text) > 30
            dropq = it["q"] in getattr(LS, "DROP_Q", {}).get(unit, ())     # e.g. a question on a pre-released issue booklet
            keep = keep and not dropq
            why = ("needs material that is not in the paper (a pre-released issue)" if dropq else "no longer on the specification" if hit else "does not match current topics closely enough" if not keep else "")
            subs = [dict(sb, topic=pt) for sb, pt in zip(it["subs"], pts)]
            x = {**it, "subs": subs, "topics": picks, "legacy": f"{label} · Question {it['q']}", "unit": unit, "series": s,
                 "old_series": s, "label": label, "qp": qp_url, "ms": ms_url, "ins": ins_url, "er": None, "text": text[:700],
                 "keep": keep, "why": why, "share": round(share, 2), "raw": demand(it), "paper": str(papers_of(picks[0])[0]) if picks else "1",
                 "papers": sorted({p for t in picks for p in papers_of(t)}) if picks else [], "option": None}
            if not x.get("ms_img"):
                x.pop("ms_img", None)
            allq.append(x)
            if keep:
                kept.append(x)
        papers.append({"unit": unit, "series": s, "qp": qp_url, "ms": ms_url, "ins": ins_url, "items": allq})
    order = sorted(range(len(kept)), key=lambda i: kept[i]["raw"])
    cuts = [0.12, 0.35, 0.65, 0.88]
    for r, i in enumerate(order):
        f = r / max(1, len(order) - 1)
        kept[i]["diff"] = 1 + sum(f > c for c in cuts)
    for p in papers:
        for x in p["items"]:
            x.setdefault("diff", 3)
    papers.sort(key=lambda p: (p["unit"], series_key(p["series"])))
    _cache = (kept, papers)
    return _cache


def page_name(p):
    return f"old/{p['unit']}-{p['series']}.html"


def paper_page(site, p):
    r = "../"
    title = f"{series_name(p['series'])} · {p['unit']} (old specification)"
    keep = [x for x in p["items"] if x["keep"]]
    drop = [x for x in p["items"] if not x["keep"]]
    docs = " · ".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in (("Question paper", p["qp"]), ("Insert", p.get("ins")), ("Mark scheme", p.get("ms"))) if u)
    hero_ = site.hero(title, f"{esc(LS.UNITS.get(p['unit'], p['unit']))} – from the {esc(LS.OLD_SPEC)}. Only the questions that still fit the current "
                      f"{LS.SPEC} specification are shown.", [(r + "past.html", "Past papers")])
    body = (f'<p class="muted">{len(keep)} of {len(p["items"])} questions kept · {sum(x["marks"] for x in keep)} marks · {docs}</p>'
            + site.filters("pp", True) + '<div id="pp">' + "".join(site.past_html(x, r) for x in keep) + "</div>")
    if drop:
        body += ('<details class="card" style="margin-top:18px"><summary><b>Left out</b> – ' + str(len(drop)) + " questions</summary><ul>"
                 + "".join(f"<li>Question {x['q']} ({x['marks']} marks): {esc(x['why'])}</li>" for x in drop) + "</ul></details>")
    return site.page(title, body, 1, "past", hero_)


def past_section(papers):
    if not papers:
        return ""
    by_unit = defaultdict(list)
    for p in papers:
        by_unit[p["unit"]].append(p)
    out = (f'<h2 class="sec" id="old">Older specification papers</h2><p class="muted">Questions from the {esc(LS.OLD_SPEC)} that still test '
           f'what the current {LS.SPEC} specification requires. Each question was checked against the current topics; questions on content that has '
           'left the specification, or that do not match it closely, are left out. They appear on the topic pages and in the paper builder too, '
           'marked "old spec".</p>')
    for unit in sorted(by_unit):
        rows = []
        for p in sorted(by_unit[unit], key=lambda p: series_key(p["series"]), reverse=True):
            k = sum(1 for x in p["items"] if x["keep"])
            docs = " · ".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in (("Question paper", p["qp"]), ("Insert", p.get("ins")), ("Mark scheme", p.get("ms"))) if u)
            rows.append(f'<tr><td><b>{series_name(p["series"])}</b></td><td>{docs}</td><td><a href="{page_name(p)}">{k} of {len(p["items"])} questions</a></td></tr>')
        out += (f'<h3 style="margin:14px 0 6px">{esc(LS.UNITS.get(unit, unit))}</h3>'
                f'<table class="list"><tr><th>Series</th><th>Documents (original source)</th><th>Still on the specification</th></tr>{"".join(rows)}</table>')
    return out


def inject(page_html, section):
    i = page_html.rfind("</div></main>")
    return page_html[:i] + section + page_html[i:] if i >= 0 and section else page_html


def topic_marks(it):
    out = {}
    main = it["topics"][0] if it["topics"] else None
    for sb in it["subs"]:
        t = sb.get("topic") or main
        if t:
            out[t] = out.get(t, 0) + sb["marks"]
    for t in it["topics"]:
        out.setdefault(t, 0)
    return out
