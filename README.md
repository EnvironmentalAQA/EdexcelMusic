# Pearson Edexcel A-level Music (9MU0) revision site

Built the same way as the other Stanley Studying Section sites: everything in `site/` is generated — never edit it by hand.
The focus is Component 3, Appraising (the written exam); Components 1 (Performing) and 2 (Composing) get guidance pages.

## Rebuild

```
python tools/fetch_edexcel.py                # Paper 3 papers, mark schemes, examiners' reports (June 2018 – June 2025, Oct 2020, Nov 2021, AS 2017-19), resource booklet
python tools/past.py --crops --pdfdata     # split every paper into questions; crops + print data (always pass both flags)
python build.py                            # whole site (add --no-pdf for a fast HTML-only build)
python tools/context.py                   # after build.py: re-cut the questions in data/context.json so each shows its own scenario / insert page
```

Preview: the `edxmus-site` launch configuration (port 8819).

## What is where

- `bank/topics.py` – 24 topics: the six areas of study (two set works each + wider listening), skills (elements, dictation,
  Question 5 comparison) and coursework guidance (performing, composing, exam technique). `SETWORKS` holds each work's
  movements, a recording search link and its IMSLP score link where the score is public domain.
- `bank/helpers.py` – `L()` Section A listening questions, `E20()` Question 5 essays, `E30()` Question 6 essays (Pearson's
  level grids + AO3/AO4 content), `DICT()` dictation with an automatic 8-point mark scheme.
- `bank/q_vocal.py`, `q_instrumental.py`, `q_film.py`, `q_popular.py`, `q_fusions_new.py` – seven listening questions and
  three essays per set work; `bank/q_skills.py` – dictations and Question 5 essays on unfamiliar music.
- `bank/notes_music.py` – notes, vocabulary and quick checks for every topic.
- `gen/figures.py` – the `S` staff-notation figure (dictation skeleton scores and their answers).
- `gen/mocks.py` – Paper 3 = three listening questions from three areas (exactly 42) + dictation (8) + Question 5 (20)
  + a Question 6 with four essay options from the other areas (30).

Recordings and scores are not copied: questions link a recording search and IMSLP (or the Pearson Anthology). The
dictation's Play button synthesises the melody in the browser. Real Pearson papers, mark schemes and reports are
© Pearson and linked for private revision; everything else is original.

## Old-specification papers

None are used. The legacy Edexcel GCE Music units 6MU03 and 6MU06 survive only as mark schemes and examiners' reports,
and their questions need the old exam CD or set works from the old anthology (see `bank/legacy_spec.py`).

## A* deep dives

`deep/*.py` holds the A* deep dives: step-by-step breakdowns, SVG diagrams, step-through animations, full-marks model answers
and self-tests (the block types are listed at the top of `tools/deepdive.py`; `deep/_svg.py` has the drawing helpers).
`python tools/deepdive.py` injects them into the built notes and topic pages and adds `site/deep.css` and `site/deep.js`;
`build.py` runs it at the end, and running it again replaces what it added.
