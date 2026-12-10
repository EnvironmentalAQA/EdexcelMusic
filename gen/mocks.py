"""Assemble mock papers to the 9MU0/03 (Appraising) structure, 100 marks, 2 hours 10 minutes:
  Section A (50): three listening questions on set works from three different areas of study, totalling exactly 42 marks, then one
          melodic dictation (8).
  Section B (50): Question 5, one essay on an unfamiliar piece (20); Question 6, four essay titles (a)-(d) on set works from four
          different areas of study, of which the candidate answers ONE (30).
Components 1 and 2 are coursework: no mocks.  Bank questions carry their kind: "listen", "dictation", "comparison", "essay".
Least-used first; reproducible."""
import random
from collections import Counter
from dataclasses import replace
from bank.topics import BY_SLUG, PAPERS, WORK_TITLE
from gen.model import Q

CODES = []


def sec(q):
    return BY_SLUG[q.topic]["module"]


PAPER_OF_KIND = {"listen": 3, "dictation": 3, "comparison": 3, "essay": 3}


def eligible(q, paper):
    return PAPER_OF_KIND.get(q.kind) == paper


def ranked(pool, rng, used):
    c = pool[:]
    rng.shuffle(c)
    c.sort(key=lambda q: used[q.id] + rng.random() * 0.6)
    return c


def exact3(pool, target, rng, used):
    """Three least-used listening questions from three different areas of study whose marks add up to `target`."""
    c = ranked(pool, rng, used)
    for i in range(len(c)):
        for j in range(i + 1, len(c)):
            if sec(c[j]) == sec(c[i]):
                continue
            for k in range(j + 1, len(c)):
                if sec(c[k]) in (sec(c[i]), sec(c[j])):
                    continue
                if c[i].marks + c[j].marks + c[k].marks == target:
                    return sorted([c[i], c[j], c[k]], key=lambda q: sec(q))
    return None


def renumber(q, qid):
    return replace(q, id=qid, parts=[replace(p) for p in q.parts])


def assemble(paper, n, questions, used, option=None, seed=0):
    rng = random.Random(1000 * paper + n + seed)
    pool = [q for q in questions if eligible(q, paper)]
    qs, sections, ok = [], [], True

    def add(q, k):
        used[q.id] += 1
        qs.append(renumber(q, f"P{paper}-{n:02d}-Q{k}"))

    if paper != 3:
        return {"id": f"P{paper}-{n:02d}", "paper": paper, "n": n, "questions": [], "mcqs": [], "essays": [], "marks": 0, "printed": 0,
                "sections": [], "option": None, "d": 3, "topics": [], "ok": False}
    pick = exact3([q for q in pool if q.kind == "listen"], 42, rng, used)
    dic = ranked([q for q in pool if q.kind == "dictation"], rng, used)
    if not pick or not dic:
        ok = False
    else:
        sections.append(("SECTION A · Answer ALL questions. Listen to each recording as often as you need.", 0))
        for q in pick:
            add(q, len(qs) + 1)
        add(dic[0], len(qs) + 1)
    comp = ranked([q for q in pool if q.kind == "comparison"], rng, used)
    if comp:
        sections.append(("SECTION B · Answer Question 5 and ONE part of Question 6.", len(qs)))
        add(comp[0], len(qs) + 1)
    else:
        ok = False
    # Question 6: four titles on set works from four different areas of study, none of them the works heard in Section A
    heard = {q.topic for q in pick or []}
    opts, areas = [], set()
    for q in ranked([q for q in pool if q.kind == "essay" and q.topic not in heard], rng, used):
        if sec(q) in areas:
            continue
        opts.append(q)
        areas.add(sec(q))
        if len(opts) == 4:
            break
    if len(opts) == 4:
        opts.sort(key=sec)
        for q in opts:
            used[q.id] += 1
        parts = [replace(q.parts[0], text=f"<b>{BY_SLUG[q.topic]['section'].upper()}</b><br>{q.parts[0].text}") for q in opts]
        qs.append(Q(f"P3-{n:02d}-Q{len(qs) + 1}", opts[0].topic, parts, also=[q.topic for q in opts[1:]],
                    intro="Answer ONE of the following: (a) OR (b) OR (c) OR (d).", kind="essay"))
    else:
        ok = False
    marks = 100 if ok else 0
    printed = sum(q.marks for q in qs)
    d = round(sum(q.d * q.marks for q in qs) / (printed or 1))
    topics = sorted({t for q in qs for t in [q.topic] + q.also}, key=lambda t: BY_SLUG[t]["order"])
    return {"id": f"P{paper}-{n:02d}", "paper": paper, "n": n, "questions": qs, "mcqs": [], "essays": [], "marks": marks, "printed": printed,
            "sections": sections, "option": None, "d": max(1, min(5, d)), "topics": topics, "ok": ok}
