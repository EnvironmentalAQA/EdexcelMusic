"""Index the real AQA questions (data/past.json from tools/past.py):

* topic(s) for every question, scored part by part with the keyword rules in bank/topics.py, only among the topics
  of the section it is printed in (its "Section B Memory" heading, or its "Topic: Gender" heading on Paper 3), with
  hand overrides in bank/past_overrides.py;
* a 1-5 difficulty rating from what the examiners' report says about the question (AQA reports
  quote the share of students who scored, e.g. "over 80% of students obtained at least one mark")
  combined with the demand of the question itself.
"""
import json, os, re
from bank.topics import TOPICS, BY_SLUG, PAPERS, HEADING


def secs_of(it, paper):
    """The section(s) a question can test, from the section letter it is printed under (A/B/C)."""
    letter = (it.get("section") or " ")[0]
    if paper == "01":
        return (5,) if letter == "C" else (1, 2, 3, 4)
    if paper == "02":
        return {"A": (5,), "B": (6,), "C": (7,)}.get(letter, (5, 6, 7))
    h = (it.get("option") or it.get("section") or "").lower()
    for k, v in sorted(HEADING.items(), key=lambda kv: -len(kv[0])):
        if k.lower() in h:
            return v if isinstance(v, tuple) else (v,)
    return {"01": (1, 2, 3, 4, 5), "02": (5, 6, 7)}[paper]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = os.path.join(ROOT, "text")

try:
    from bank.past_overrides import OVERRIDES
except ImportError:
    OVERRIDES = {}


def norm(s):
    s = s.lower().replace("–", "-").replace("−", "-").replace("’", "'")
    return re.sub(r"\s+", " ", s)


def score_text(secs, text):
    t = norm(text)
    out = {}
    for tp in TOPICS:
        if tp["module"] not in secs:
            continue
        sc = 0.0
        for pat, w in tp["kw"]:
            n = len(re.findall(pat, t, re.I))
            sc += w * min(n, 3)
        if sc:
            out[tp["slug"]] = sc
    return out


def classify(paper, stem, subs):
    """Each part gets its own best topic (the stem adds a little context); the question is listed under
    every topic that at least 2 of its marks (or its single best part) test, biggest share first, at most 4."""
    st = score_text(paper, stem)
    marks, part_topics = {}, []
    for s in subs:
        sc = score_text(paper, s["text"])
        tot = {sl: v + 0.3 * st.get(sl, 0) for sl, v in sc.items()}
        for sl, v in st.items():
            tot.setdefault(sl, 0.3 * v)
        best = max(tot.items(), key=lambda kv: kv[1]) if tot else None
        if best and best[1] >= 2.5:
            part_topics.append(best[0])
            marks[best[0]] = marks.get(best[0], 0) + max(1, s["marks"])
        else:
            part_topics.append(None)
    if not marks:
        if st:
            top = max(st.items(), key=lambda kv: kv[1])[0]
            return [top], [top] * len(subs)
        allsc = score_text(paper, stem + " " + " ".join(s["text"] for s in subs))
        if allsc:                      # weak evidence still beats leaving the question without a topic
            top = max(allsc.items(), key=lambda kv: kv[1])[0]
            return [top], [top] * len(subs)
        if len(paper) == 1:            # one section: its first topic is the best home we have
            top = next(t["slug"] for t in TOPICS if t["module"] == paper[0])
            return [top], [top] * len(subs)
        return [], part_topics
    ranked = sorted(marks.items(), key=lambda kv: -kv[1])
    picks = [ranked[0][0]] + [sl for sl, m in ranked[1:4] if m >= 2]
    return picks, part_topics


# ----------------------------------------------------------------------------- examiners' reports
WORDS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven"]


def er_sections(er_name):
    """{(q, None): text} from an AQA Psychology report.  Reports refer to questions by section letter and question
    number ("question B6", "D15", "Question 03"); every paragraph is credited to the questions it names."""
    if not er_name:
        return {}
    os.makedirs(TEXT, exist_ok=True)
    path = os.path.join(TEXT, er_name[:-4] + ".txt")
    if not os.path.exists(path):
        src = os.path.join(ROOT, "official-papers", er_name)
        if not os.path.exists(src):
            return {}
        import pymupdf
        doc = pymupdf.open(src)
        open(path, "w", encoding="utf-8").write("\n".join(pg.get_text() for pg in doc))
        doc.close()
    raw = open(path, encoding="utf-8").read()
    raw = re.sub(r"© ?\d{4} AQA.*?\n|\d+ of \d+\n", "\n", raw)
    paras = re.split(r"\n\s*\n(?:\s*\n)*", raw)
    out = {}
    for para in paras:
        t = re.sub(r"\s+", " ", para).strip()
        if len(t) < 40 or t.startswith("Student "):
            continue
        qs = {int(m) for m in re.findall(r"\b(?:questions?\s+)?[A-D] ?(\d{1,2})\b(?![\d.%])", t) if 0 < int(m) < 60}
        qs |= {int(m) for m in re.findall(r"\bQuestions?\s+0?(\d{1,2})\b", t, re.I) if 0 < int(m) < 60}
        for q in qs:
            out[(q, None)] = out.get((q, None), "") + " " + t
    return out


EASY = [(r"almost all|nearly all|vast majority", 1.4), (r"most students (were able|answered|gained|scored|correctly|identified|knew|recalled|could|obtained)", 1.0),
        (r"well answered|answered well|well done|handled well|done well|high[- ]scoring|well[- ]known|pleasing|confident", 0.9),
        (r"majority of students (were able|answered|gained|scored|correctly|identified|knew|recalled|could|obtained)", 0.9),
        (r"accessible|straightforward|familiar", 0.8), (r"many students (were able|scored|gained|correctly|answered|obtained)", 0.6)]
HARD = [(r"very few|only a few|only a small number|small minority|rarely|seldom", 1.4), (r"challenging|demanding|difficult|struggled|tricky", 1.1),
        (r"few students", 0.8), (r"minority of students", 0.9), (r"discriminat|differentiat", 0.7), (r"poorly answered|not well answered|less well|disappointing", 1.1),
        (r"unable to|not able to|failed to|did not (gain|score|realise|recognise|appreciate)", 0.5), (r"common (error|misconception|mistake)", 0.35),
        (r"less than half|under half|fewer than half", 0.9), (r"many students (did not|were unable|failed|lost|confused)", 0.8),
        (r"no response|left blank|did not attempt", 0.6)]


def pct_signal(t):
    """'over 80% of students obtained ...' -> share that scored (or scored full marks).  Returns -3..3 (hard positive)."""
    vals = []
    for m in re.finditer(r"(over|more than|almost|nearly|around|approximately|about|less than|fewer than|under|only|just)?\s*(\d{1,3})\s*%\s*(of\s+)?(the\s+)?(students|candidates)?[^.]{0,60}", t):
        v = int(m.group(2))
        if v > 100:
            continue
        ctx = m.group(0)
        neg = re.search(r"did not|failed|no marks|zero|scored no|unable|gained no|were not", ctx)
        full = re.search(r"(full|both|all \w+|maximum) marks|all three|all four", ctx)
        share = 100 - v if neg else v
        # full-mark shares are naturally lower; shift them up so they compare with "at least one mark"
        if full and not neg:
            share = min(100, share + 20)
        vals.append(share)
    if not vals:
        return None
    s = sum(vals) / len(vals)
    return max(-3.0, min(3.0, (55 - s) / 12))


def er_score(text):
    t = norm(text)
    if not t.strip():
        return None
    e = sum(w * len(re.findall(p, t)) for p, w in EASY)
    h = sum(w * len(re.findall(p, t)) for p, w in HARD)
    words = max(-3.0, min(3.0, h - e))
    p = pct_signal(t)
    return words if p is None else 0.4 * words + 0.6 * p * 1.2


def demand(item, qpos):
    txt = norm(" ".join(s["text"] for s in item["subs"]))
    per = item["marks"] / max(1, len(item["subs"]))
    d = {1: -0.5, 2: -0.1, 3: 0.25}.get(round(per), 0.5 if per < 5 else 0.9)
    for pat, w in ((r"\bexplain\b", 0.25), (r"\bsuggest\b", 0.3), (r"\bevaluate\b", 0.4), (r"\bcalculate\b", 0.15), (r"\b(state|name|give|identify)\b", -0.2),
                   (r"\bdescribe\b", 0.0), (r"\bdesign|\bplan\b|\bdevise", 0.35), (r"\buse (all|the) information|\bcomment\b", 0.2)):
        if re.search(pat, txt):
            d += w
    d += 0.5 * qpos
    return d


LABELS = {1: "Foundation", 2: "Core", 3: "Standard", 4: "Hard", 5: "Stretch"}
GRADES = {1: "E-D", 2: "C", 3: "B", 4: "A", 5: "A*"}


JUNK = re.compile(r"\[Extra space\]|Turn over for the next question|Question \d+ continues on the next page|Do not write outside the box|"
                  r"\bAnswer\s*=|\bbox\b(?= )|This source has been removed due to third-party copyright restrictions\.?|Space for diagram:?|There are no questions printed on this page|DO NOT WRITE ON THIS PAGE|ANSWER IN THE SPACES PROVIDED|"
                  r"^(\s*\d)+|END OF SECTION A|Section B\s+Each of Questions .*?(appropriate answer|alongside the appropriate answer)\.?|"
                  r"If you wish to change your answer.*?(circle|answer)\.?|If you wish to return to an answer.*?(circle|answer)\.?|"
                  r"CORRECT METHOD|WRONG METHODS|Only one answer per question is allowed\.?", re.I)


def tidy(t):
    t = JUNK.sub(" ", t or "")
    t = re.sub(r"^(\s*\d\s+)+(?=[A-Z])", "", t.strip())
    return re.sub(r"\s+", " ", t).strip()


def build():
    data = json.load(open(os.path.join(ROOT, "data", "past.json"), encoding="utf-8"))
    for rec in data:
        for it in rec["items"]:
            it["stem"] = tidy(it["stem"])
            for sb in it["subs"]:
                sb["text"] = tidy(sb["text"])
    items = []
    for rec in data:
        paper = rec["paper"]
        er = er_sections(rec.get("er"))
        qnums = sorted({it["q"] for it in rec["items"]})
        for it in rec["items"]:
            text = (it["stem"] + " " + " ".join(s["text"] for s in it["subs"])).strip()
            areas = (1, 2, 3, 4, 5, 6)
            if it["q"] == 4 or re.search(r"complete the (melody|rhythm)|errors", text, re.I):
                picks, ptop = ["dictation"], ["dictation"] * len(it["subs"])
            elif it["q"] == 5:
                head = norm(text[:80])
                wid = [t["slug"] for t in TOPICS if t["module"] in areas and t["slug"].endswith("-wider")
                       and BY_SLUG[t["slug"]]["section"].lower() in head]
                picks = ["comparison"] + wid[:1]
                ptop = ["comparison"] * len(it["subs"])
            elif it["q"] == 6:
                ptop = []
                for sub in it["subs"]:
                    sc = score_text(areas, sub["text"])
                    ptop.append(max(sc.items(), key=lambda kv: kv[1])[0] if sc else None)
                picks = list(dict.fromkeys(t for t in ptop if t))
                it["marks"] = max(sb["marks"] for sb in it["subs"])     # the candidate answers one option
            else:
                sc = score_text(areas, it["stem"]) or score_text(areas, text)
                top = max(sc.items(), key=lambda kv: kv[1])[0] if sc else "elements"
                picks, ptop = [top], [top] * len(it["subs"])
            for sub, t in zip(it["subs"], ptop):
                sub["topic"] = t
            if it["id"] in OVERRIDES:
                picks = OVERRIDES[it["id"]]
            qpos = qnums.index(it["q"]) / max(1, len(qnums) - 1)
            er_txt = " ".join(v for (q, p), v in er.items() if q == it["q"])
            es = er_score(er_txt)
            raw = demand(it, qpos) + (0.55 * es if es is not None else 0)
            items.append({**it, "paper": paper, "series": rec["series"], "label": rec["label"], "qp": rec["qp"], "ms": rec["ms"],
                          "er": rec.get("er"), "topics": picks, "raw": raw, "er_text": er_txt.strip()[:1500], "er_used": es is not None,
                          "text": re.sub(r"\s+", " ", text).strip()[:900], "mcq": bool(re.search(r"Shade one box|Tick one box|Which one of the following", text))})
    order = sorted((i for i in range(len(items)) if not items[i]["essay"]), key=lambda i: items[i]["raw"])
    cuts = [0.12, 0.35, 0.65, 0.88]
    for r, i in enumerate(order):
        f = r / max(1, len(order) - 1)
        items[i]["diff"] = 1 + sum(f > c for c in cuts)
    for it in items:
        if it["essay"]:
            it["diff"] = 5
    return items


if __name__ == "__main__":
    import sys
    from collections import Counter
    sys.stdout.reconfigure(encoding="utf-8")
    its = build()
    c = Counter(t for it in its for t in it["topics"][:1])
    c2 = Counter(t for it in its for t in it["topics"])
    print(len(its), "items;", sum(1 for it in its if not it["topics"] and not it["essay"]), "unclassified;", sum(it["er_used"] for it in its), "with ER comments")
    for tp in TOPICS:
        print(f"  {tp['code']:8s} {tp['slug']:24s} primary {c[tp['slug']]:3d}  any {c2[tp['slug']]:3d}")
    if "-v" in sys.argv:
        for it in its:
            print(it["id"], it["topics"], "|", it["text"][:150])
