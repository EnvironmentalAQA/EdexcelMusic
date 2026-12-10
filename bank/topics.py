"""Pearson Edexcel A level Music (9MU0) topic tree, from the specification (Issue 4, set works revised for exams from 2021).

Components:
  9MU0/01 Performing (non-exam assessment, 60 marks, 30%): a recital of at least 8 minutes, solo and/or ensemble, recorded in the year of
          certification.
  9MU0/02 Composing (non-exam assessment, 60 marks, 30%): two compositions of at least 6 minutes in total - one free or to a brief set by
          Pearson (40 marks) and one technique exercise to a brief (20 marks; Bach chorale, two-part counterpoint, arrangement or remix).
  9MU0/03 Appraising (written examination, 100 marks, 2 hours 10 minutes, 40%):
          Section A (50 marks): three listening questions on set works with a skeleton score (about 42 marks) and one melodic or rhythmic
          dictation (8 marks).
          Section B (50 marks): Question 5, an essay (20 marks) comparing an unfamiliar piece with a set work or wider listening; Question 6,
          one essay (30 marks) from four, each on a set work.
Areas of study, each with two set works since December 2020 (the six removed works became wider listening).
`kw` (regex, weight) pairs sort the real Pearson questions into topics.
"""

SECTIONS = [
    {"n": 1, "name": "Vocal Music", "short": "Vocal", "papers": (3,), "letter": "V", "group": "Areas of study"},
    {"n": 2, "name": "Instrumental Music", "short": "Instrumental", "papers": (3,), "letter": "I", "group": "Areas of study"},
    {"n": 3, "name": "Music for Film", "short": "Film", "papers": (3,), "letter": "F", "group": "Areas of study"},
    {"n": 4, "name": "Popular Music and Jazz", "short": "Popular", "papers": (3,), "letter": "P", "group": "Areas of study"},
    {"n": 5, "name": "Fusions", "short": "Fusions", "papers": (3,), "letter": "U", "group": "Areas of study"},
    {"n": 6, "name": "New Directions", "short": "New Directions", "papers": (3,), "letter": "N", "group": "Areas of study"},
    {"n": 7, "name": "Appraising skills", "short": "Skills", "papers": (3,), "letter": "S", "group": "Skills"},
    {"n": 8, "name": "Performing and composing (coursework)", "short": "Coursework", "papers": (1, 2), "letter": "C", "group": "Coursework"},
]
MODULES = SECTIONS
OPTIONS = {}
OPTION_NAME = {}
OPTION_GROUP = {}
HEADING = {}

PAPERS = {
    1: {"code": "9MU0/01", "name": "Component 1", "long": "Performing", "marks": 60, "time": "recital of at least 8 minutes", "minutes": 0,
        "sections": (8,), "layout": "Non-exam assessment: a public performance of at least 8 minutes, solo and/or in an ensemble, recorded between 1 March "
                                    "and 15 May of the exam year; marked by Pearson."},
    2: {"code": "9MU0/02", "name": "Component 2", "long": "Composing", "marks": 60, "time": "at least 6 minutes of music in total", "minutes": 0,
        "sections": (8,), "layout": "Non-exam assessment: a composition (free or to a Pearson brief, 40 marks, at least 4 minutes) and a technique "
                                    "exercise to a brief (20 marks, at least 1 minute), with written commentaries; marked by Pearson."},
    3: {"code": "9MU0/03", "name": "Component 3", "long": "Appraising", "marks": 100, "time": "2 hours 10 minutes", "minutes": 130,
        "sections": (1, 2, 3, 4, 5, 6, 7), "layout": "Section A (50 marks): three listening questions on set works using a skeleton score, and a melodic "
                                                   "dictation (8 marks). Section B (50 marks): Question 5 – an essay on an unfamiliar piece (20 marks); "
                                                   "Question 6 – one essay on a set work from a choice of four (30 marks)."},
}
for _p in PAPERS.values():
    _p["modules"] = _p["sections"]
REQUIRED_PRACTICALS = []

# (slug, area n, composer, work, movements studied, year, recording search, score link)
_YT = "https://www.youtube.com/results?search_query="
SETWORKS = [
    ("bach-ein-feste-burg", 1, "J. S. Bach", "Cantata, Ein feste Burg, BWV 80", "Movements 1, 2 and 8", "1723–1735 (Leipzig)",
     _YT + "Bach+Ein+feste+Burg+BWV+80", "https://imslp.org/wiki/Ein_feste_Burg_ist_unser_Gott,_BWV_80_(Bach,_Johann_Sebastian)"),
    ("vaughan-williams", 1, "Ralph Vaughan Williams", "On Wenlock Edge", "Nos. 1, 3 and 5 (On Wenlock Edge; Is my team ploughing?; Bredon Hill)", "1909",
     _YT + "Vaughan+Williams+On+Wenlock+Edge", "https://imslp.org/wiki/On_Wenlock_Edge_(Vaughan_Williams,_Ralph)"),
    ("wieck-schumann", 2, "Clara Wieck-Schumann", "Piano Trio in G minor, Op. 17", "Movement 1", "1846",
     _YT + "Clara+Schumann+Piano+Trio+G+minor+Op+17", "https://imslp.org/wiki/Piano_Trio,_Op.17_(Schumann,_Clara)"),
    ("berlioz", 2, "Hector Berlioz", "Symphonie fantastique", "Movement 1 (Rêveries – Passions)", "1830",
     _YT + "Berlioz+Symphonie+fantastique+Reveries+Passions", "https://imslp.org/wiki/Symphonie_fantastique,_H.48_(Berlioz,_Hector)"),
    ("elfman", 3, "Danny Elfman", "Batman Returns", "Main theme (Birth of a Penguin Part II); Birth of a Penguin Part I; Rise and Fall from Grace; Batman vs the Circus",
     "1992", _YT + "Danny+Elfman+Batman+Returns+Birth+of+a+Penguin", ""),
    ("herrmann", 3, "Bernard Herrmann", "Psycho", "Prelude; The City; Marion; The Murder (shower scene); The Toys; The Cellar; Discovery; Finale", "1960",
     _YT + "Bernard+Herrmann+Psycho+suite", ""),
    ("kate-bush", 4, "Kate Bush", "Hounds of Love", "Cloudbusting; And Dream of Sheep; Under Ice", "1985",
     _YT + "Kate+Bush+Hounds+of+Love+Cloudbusting", ""),
    ("beatles", 4, "The Beatles", "Revolver", "Eleanor Rigby; Here, There and Everywhere; I Want to Tell You; Tomorrow Never Knows", "1966",
     _YT + "Beatles+Revolver+Eleanor+Rigby", ""),
    ("debussy", 5, "Claude Debussy", "Estampes", "Nos. 1 and 2 (Pagodes; La soirée dans Grenade)", "1903",
     _YT + "Debussy+Estampes+Pagodes+Soiree+dans+Grenade", "https://imslp.org/wiki/Estampes_(Debussy,_Claude)"),
    ("shankar", 5, "Anoushka Shankar", "Breathing Under Water", "Burn; Breathing Under Water; Easy", "2007",
     _YT + "Anoushka+Shankar+Breathing+Under+Water+Burn", ""),
    ("saariaho", 6, "Kaija Saariaho", "Petals for Violoncello and Live Electronics", "the whole piece", "1988",
     _YT + "Saariaho+Petals+cello+electronics", ""),
    ("stravinsky", 6, "Igor Stravinsky", "The Rite of Spring", "Introduction; The Augurs of Spring; Ritual of Abduction", "1913",
     _YT + "Stravinsky+Rite+of+Spring+Introduction+Augurs+of+Spring", "https://imslp.org/wiki/The_Rite_of_Spring_(Stravinsky,_Igor)"),
]
SW = {s[0]: s for s in SETWORKS}
WORK_TITLE = {s: f"{c}, {w}" for s, _a, c, w, *_ in SETWORKS}
WORKS = [s[0] for s in SETWORKS]
# words that identify each set work in Pearson's stems
WORK_KW = {
    "bach-ein-feste-burg": r"\bbach\b|ein feste burg|bwv ?80",
    "vaughan-williams": r"vaughan williams|wenlock|team ploughing|bredon",
    "wieck-schumann": r"wieck|clara schumann|piano trio",
    "berlioz": r"berlioz|symphonie fantastique",
    "elfman": r"elfman|batman",
    "herrmann": r"herrmann|psycho",
    "kate-bush": r"kate bush|hounds of love|cloudbusting|dream of sheep|under ice",
    "beatles": r"beatles|revolver|eleanor rigby|here,? there and everywhere|i want to tell you|tomorrow never knows",
    "debussy": r"debussy|estampes|pagodes|grenade",
    "shankar": r"shankar|breathing under water",
    "saariaho": r"saariaho|petals",
    "stravinsky": r"stravinsky|rite of spring|augurs",
}
# the works removed in 2020, now wider listening, and other pieces Pearson has used in Section A
WIDER_KW = {
    1: r"mozart|zauberfl|magic flute|purcell|schubert|lieder|song cycle",
    2: r"vivaldi|concerto|l.estro armonico|haydn|beethoven|brahms|mendelssohn",
    3: r"portman|the duchess|john williams|hans zimmer|film score",
    4: r"courtney pine|back in the day|jazz|miles davis|charlie parker",
    5: r"afro celt|familia|release|lagan|caribbean|fusion",
    6: r"\bcage\b|prepared piano|three dances|minimalis|reich|glass|serial",
}

_T = []
for n, sec in enumerate(SECTIONS[:6], 1):
    works = [s for s in SETWORKS if s[1] == n]
    for i, (slug, _a, comp, work, mvts, year, _y, _s) in enumerate(works, 1):
        _T.append((f"{sec['letter']}.{i}", slug, f"{comp}: {work}", n,
                   f"{comp}, <i>{work}</i> ({year}) – {mvts}. Context, the musical elements (sonority, texture, tonality, harmony, melody, "
                   f"rhythm and metre, structure, tempo and dynamics), and links to wider listening.",
                   [(WORK_KW[slug], 20)]))
    _T.append((f"{sec['letter']}.3", {1: "vocal-wider", 2: "instrumental-wider", 3: "film-wider", 4: "popular-wider", 5: "fusions-wider",
                                      6: "new-directions-wider"}[n],
               f"{sec['name']}: wider listening", n,
               f"Wider listening for {sec['name']}: pieces that relate to the two set works (including the set works removed in 2020), used in "
               f"Section A listening questions and as comparisons in the Question 5 and Question 6 essays.",
               [(WIDER_KW[n], 8)]))
_T += [
    ("S.1", "elements", "Aural analysis and the musical elements", 7,
     "The vocabulary Pearson expects for Section A: intervals, chords and inversions, cadences, keys and modulation, non-harmonic notes, textures, "
     "devices (sequence, pedal, ostinato, imitation, canon), instruments and techniques, metre and rhythm, structure.",
     [(r"\binterval|cadence|chord|texture|\bkey\b", 2)]),
    ("S.2", "dictation", "Melodic and rhythmic dictation", 7,
     "Question 4: completing a melody (pitch and rhythm) on a skeleton score, or correcting errors in a printed melody, from a recording "
     "played several times (8 marks).",
     [(r"complete the melody|complete the rhythm|dictation|errors", 20)]),
    ("S.3", "comparison", "Question 5: the unfamiliar piece essay", 7,
     "Question 5 (20 marks): an essay on an unfamiliar piece played in the exam, comparing it with a set work or wider listening and placing it in "
     "context – AO3 (knowledge and analysis) and AO4 (evaluation, justified judgement).",
     [(r"unfamiliar|track 5|listen to track 6", 8)]),
    ("C.1", "performing", "Component 1: Performing", 8,
     "The recital: at least 8 minutes, solo and/or ensemble, any instrument or voice (including production via technology); marked for technical "
     "control, expressive control and accuracy, against the difficulty of the pieces (standard = grade 7).",
     [(r"perform|recital", 5)]),
    ("C.2", "composing", "Component 2: Free composition and composition to a brief", 8,
     "The main composition (40 marks, at least 4 minutes): free or to one of Pearson's briefs linked to the areas of study; marked for developing "
     "ideas, structure, and the use of the elements, with a commentary.",
     [(r"compos", 5)]),
    ("C.3", "technique", "Component 2: Compositional technique", 8,
     "The technique exercise (20 marks, at least 1 minute): Bach chorale harmonisation, two-part counterpoint (16th century), arrangement, or remix, "
     "worked under supervised conditions to Pearson's brief.",
     [(r"chorale harmon|counterpoint|arrangement|remix", 5)]),
]

TOPICS = []
for i, (code, slug, name, sec, summary, kw) in enumerate(_T):
    s = next(x for x in SECTIONS if x["n"] == sec)
    TOPICS.append({"code": code, "slug": slug, "name": name, "module": sec, "section": s["name"], "summary": summary, "kw": kw, "papers": s["papers"],
                   "order": i, "option": None, "group": s["group"], "rps": []})
BY_SLUG = {t["slug"]: t for t in TOPICS}
assert len(BY_SLUG) == len(TOPICS)
