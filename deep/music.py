"""A* deep dives for Edexcel A-level Music (9MU0): textures, chords on a keyboard, studio layers and essay technique."""
from _svg import *

# ---------- keyboard helper ----------
_WHITE = ["C", "D", "E", "F", "G", "A", "B"]
_BLACK = {0: "C#", 1: "D#", 3: "F#", 4: "G#", 5: "A#"}   # after white index
_FLAT = {"Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#", "Fb": "E", "Cb": "B"}


def keyboard(x0, y0, octaves, marks, kw=36, kh=150):
    """marks: list of (octave, note, colour, label, step-attrs dict)."""
    def norm(n):
        return _FLAT.get(n, n)
    out = []
    for o in range(octaves):
        for i, n in enumerate(_WHITE):
            x = x0 + (o * 7 + i) * kw
            out.append(f'<rect x="{x}" y="{y0}" width="{kw}" height="{kh}" fill="#fff" stroke="#555"/>')
    for o in range(octaves):
        for i, n in _BLACK.items():
            x = x0 + (o * 7 + i + 1) * kw - kw * 0.3
            out.append(f'<rect x="{x}" y="{y0}" width="{kw * 0.6}" height="{kh * 0.62}" fill="#222"/>')
    for o, n, col, lab, attrs in marks:
        nn = norm(n)
        if nn in _WHITE:
            cx = x0 + (o * 7 + _WHITE.index(nn)) * kw + kw / 2
            cy = y0 + kh - 22
        else:
            i = [k for k, v in _BLACK.items() if v == nn][0]
            cx = x0 + (o * 7 + i + 1) * kw
            cy = y0 + kh * 0.62 - 18
        out.append(g(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{C[col]}"/>',
                     text(cx, cy, lab, 10, weight="700", fill="#fff"), **attrs))
    return "".join(out)


# ---------- Rite of Spring: the Augurs chord ----------
AUGURS = svg(840, 300,
    text(420, 28, "The ‘Augurs’ chord: two chords at once (bitonality)", 15, weight="700"),
    keyboard(168, 50, 2, [
        (0, "Fb", "blue", "F♭", {"s": 1}), (0, "Ab", "blue", "A♭", {"s": 1}), (0, "Cb", "blue", "C♭", {"s": 1}),
        (1, "Eb", "red", "E♭", {"s": 2}), (1, "G", "red", "G", {"s": 2}), (1, "Bb", "red", "B♭", {"s": 2}), (1, "Db", "red", "D♭", {"s": 2}),
    ]),
    g(text(290, 225, "F♭ major triad, sounds as E major (lower strings)", 13, weight="700", fill=C["blue"]), s=1),
    g(text(600, 225, "E♭7 (upper strings)", 13, weight="700", fill=C["red"]), s=2),
    g(box(420, 268, 300, 34, "semitone clashes: F♭/E♭, A♭/G, C♭/B♭", "purple", 12), s=3),
)
AUGURS_CAPS = [
    "The lower strings play an <b>F♭ major</b> triad (sounding as E major).",
    "Above it the upper strings play <b>E♭ dominant 7th</b>. Each chord is conventional on its own; Stravinsky superimposes them.",
    "Together they produce semitone clashes, a harsh <b>polychord</b>. Hammered in repeated quavers with <b>irregular accents</b> reinforced by eight horns, it becomes rhythmic noise: harmony used as percussion, the defining sound of the Augurs.",
]


# ---------- Psycho: the minor-major 7th ----------
HITCH = svg(840, 260,
    text(420, 28, "The minor-major 7th (‘Hitchcock chord’), shown on C", 15, weight="700"),
    keyboard(294, 50, 1, [
        (0, "C", "blue", "C", {"s": 1}), (0, "Eb", "blue", "E♭", {"s": 1}), (0, "G", "blue", "G", {"s": 1}),
        (0, "B", "red", "B", {"s": 2}),
    ]),
    g(text(420, 235, "major 7th above the root, a semitone below the octave: unresolved tension", 12, weight="700", fill=C["red"]), s=3),
)
HITCH_CAPS = [
    "Start with a <b>minor triad</b> (C, E♭, G): dark but stable.",
    "Add a <b>major 7th</b> (B). The chord is neither minor nor major in character: it sounds unstable and uneasy.",
    "Herrmann uses it without resolution, in the Prelude and elsewhere, so tension never relaxes. Link to the film: Marion's anxiety and the audience's dread. A strong Q6 comparison: Herrmann's string-only sonority vs Elfman's full orchestra and choir in <i>Batman Returns</i>.",
]


# ---------- Textures ----------
def _wave(x0, y0, amp, n, w=360, phase=0):
    import math
    pts = [(x0 + i * w / 40, y0 + amp * math.sin(i / 40 * n * math.pi * 2 + phase)) for i in range(41)]
    return smooth(pts)


TEXT = svg(840, 300,
    g(path(_wave(240, 150, 30, 2), "blue", 4), text(420, 270, "MONOPHONY: one unaccompanied line", 13, weight="700", fill=C["blue"]), only="1"),
    g(*[path(_wave(240, 80 + k * 45, 18, 2), ["blue", "green", "orange", "purple"][k], 4) for k in range(4)],
      text(420, 270, "HOMOPHONY: parts move together in the same rhythm (chordal)", 13, weight="700", fill=C["green"]), only="2"),
    g(path(_wave(240, 90, 30, 2.5), "blue", 4),
      *[path(f"M{240 + i * 30},210 l10,-30 l10,30", "orange", 3) for i in range(12)],
      text(420, 270, "MELODY + ACCOMPANIMENT: tune over a pattern (e.g. broken chords)", 13, weight="700", fill=C["orange"]), only="3"),
    g(path(_wave(240, 80, 20, 2), "blue", 4), path(_wave(330, 145, 20, 2, 270, 1), "green", 4), path(_wave(420, 210, 20, 1.5, 180, 2), "purple", 4),
      text(420, 270, "POLYPHONY: independent lines, often entering in imitation", 13, weight="700", fill=C["purple"]), only="4"),
    g(path(_wave(240, 130, 30, 2), "blue", 4), path(_wave(240, 160, 34, 6), "red", 2),
      text(420, 270, "HETEROPHONY: one melody in simple and decorated forms at once", 13, weight="700", fill=C["red"]), only="5"),
)
TEXT_CAPS = [
    "<b>Monophony</b>: a single line, e.g. the high bassoon solo opening the Rite of Spring before other parts enter.",
    "<b>Homophony</b>: chordal, all parts in rhythm together, e.g. Bach's harmonised chorale in Cantata 80.",
    "<b>Melody and accompaniment</b>, e.g. the staccato string chords under the vocal in ‘Eleanor Rigby’.",
    "<b>Polyphony</b> (contrapuntal): independent lines, often with imitation, e.g. the fugal writing in Herrmann's ‘The Cellar’ or Bach's chorus.",
    "<b>Heterophony</b>: simultaneous variations of one tune, common in Indian and folk traditions (Anoushka Shankar). Name the texture, give a bar number or timing, and say what changes.",
]


# ---------- Tomorrow Never Knows: studio layers ----------
_LAYERS = [
    ("Drone (C), tambura", 0, 100, "grey"),
    ("Drums: compressed, repeated pattern", 4, 100, "blue"),
    ("Tape loops (seagull-like sounds)", 10, 100, "orange"),
    ("Vocal: ADT, then Leslie speaker", 8, 100, "purple"),
    ("Reversed guitar solo", 40, 60, "red"),
    ("Piano / chaos ending", 88, 100, "green"),
]


def _lay(i, lab, a, b, col):
    y = 60 + i * 38
    x0, x1 = 300 + a * 5, 300 + b * 5
    return g(text(285, y, lab, 12, "end", weight="700", fill=C[col]),
             f'<rect x="{x0}" y="{y - 11}" width="{x1 - x0}" height="22" rx="5" fill="{C[col]}" fill-opacity=".35" stroke="{C[col]}"/>', s=min(i + 1, 5))


TNK = svg(840, 310,
    text(550, 30, "Layers through the song (schematic, not to exact timing)", 12, cls="mu"),
    *[_lay(i, *l) for i, l in enumerate(_LAYERS)],
    line(300, 290, 810, 290, "ink", 1.5), text(555, 304, "time →", 11, cls="mu"),
)
TNK_CAPS = [
    "A <b>drone on C</b> underpins the whole song; the harmony barely moves (C with B♭: Mixolydian, with brief shifts).",
    "Ringo's drum pattern is heavily <b>compressed</b> and repeated, giving a hypnotic, machine-like groove.",
    "<b>Tape loops</b> made by the band are faded in and out live at the mixing desk, so the mix itself becomes a performance.",
    "Lennon's voice is treated with <b>ADT</b> (artificial double tracking) and later fed through a <b>Leslie speaker</b> to sound distant, like ‘monks chanting’.",
    "A <b>reversed guitar solo</b> and the chaotic ending complete a track built in the studio, not playable live in 1966. Compare with the Fairlight sampling in Kate Bush's <i>Hounds of Love</i> (1985).",
]


DEEP = [
    dict(topic="elements", title="Textures and cadences, made visual",
         intro="Section A marks are won by <b>precise, single-feature points</b>. Learn to picture each texture and cadence so you can name it instantly.",
         blocks=[
             ("anim", "Five textures", TEXT, TEXT_CAPS),
             ("table", ["Cadence", "Chords", "Sound", "Tip"], [
                 ["Perfect", "V–I", "Final, complete", "Often with a V7; the bass falls a 5th or rises a 4th"],
                 ["Plagal", "IV–I", "Soft, ‘Amen’", "Often after a perfect cadence at the very end"],
                 ["Imperfect", "any chord (often I, II or IV)–V", "Unfinished, a question", "Phrygian cadence (IVb–V in minor) is a special type"],
                 ["Interrupted", "V–VI", "Surprise, delays the ending", "Listen for the bass rising a step to the submediant"],
             ]),
             ("tip", "‘Describe’ = say what you hear. ‘Explain’ = also say why or what effect. One mark per accurate point, so write <b>separate</b> points, not one long sentence."),
         ]),
    dict(topic="stravinsky", title="Inside the Augurs chord",
         intro="See exactly how Stravinsky's famous chord is built, then how it is used rhythmically.",
         blocks=[
             ("anim", "Building the polychord", AUGURS, AUGURS_CAPS),
             ("table", ["Element", "Feature in the set extract", "Comparison for Q6"], [
                 ["Rhythm and metre", "Irregular accents in a steady 2/4 (Augurs); constant metre changes (Ritual of Abduction)", "Compare: Bartók's additive rhythms; Steve Reich's phasing (contrast: regular)"],
                 ["Harmony", "Polychords, ostinatos, static harmony", "Compare: Debussy's planing and whole-tone harmony (Estampes)"],
                 ["Sonority", "Bassoon in an extreme high register; huge orchestra; percussion-led tutti", "Compare: Berlioz's expanded orchestra in Symphonie fantastique"],
                 ["Structure", "Block construction: sections juxtaposed, not developed", "Contrast with sonata-form development in Berlioz"],
             ]),
         ]),
    dict(topic="herrmann", title="Herrmann's harmony and string sound",
         intro="The Psycho score uses a small set of devices with great consistency. Know them well enough to spot them in an unfamiliar film cue.",
         blocks=[
             ("anim", "Building the minor-major 7th", HITCH, HITCH_CAPS),
             ("table", ["Device", "Where", "Dramatic effect"], [
                 ["Strings only, ‘black and white’ sonority", "Whole score", "Cold, monochrome tension to match the film"],
                 ["Driving ostinatos, accents, Allegro molto agitato", "Prelude", "Panic, flight; matches Saul Bass's title graphics"],
                 ["Screeching high violin dissonances, repeated", "The Murder", "Imitates stabbing and screams; no melody, pure shock"],
                 ["Con sordini, tremolo, sul ponticello", "Quieter cues", "Eerie, unstable timbre"],
                 ["Fugal entries", "The Cellar", "Rising tension as discoveries unfold"],
             ]),
         ]),
    dict(topic="beatles", title="Tomorrow Never Knows: a song built in the studio",
         intro="For popular music essays, explain how <b>technology</b> shapes the sound, with precise studio terms.",
         blocks=[
             ("anim", "The layers of Tomorrow Never Knows", TNK, TNK_CAPS),
             ("table", ["Song", "Sonority / technology", "Harmony / tonality", "Structure"], [
                 ["Eleanor Rigby", "Double string quartet; no Beatle plays an instrument", "Dorian / Aeolian modal melody", "Intro, verses (two 5-bar phrases), refrains"],
                 ["Here, There and Everywhere", "Close ‘ooh’ backing vocals", "G major, chromatic chords", "Free-tempo intro, AABA"],
                 ["I Want to Tell You", "Fade-in; piano dissonance", "A major; F natural over E7 (minor 9th)", "Verse–bridge, fade-out"],
                 ["Tomorrow Never Knows", "Tape loops, ADT, Leslie speaker", "C drone with B♭ (Mixolydian)", "Strophic over a static drone"],
             ]),
         ]),
    dict(topic="comparison", title="Planning the Question 5 essay",
         intro="Q5 compares an unfamiliar piece with music you know. The top level depends on <b>comparison and judgement</b>, not description alone.",
         blocks=[
             ("flow", ["Listen 1: genre, period, likely composer (with reasons)", "Choose 3–4 elements named in the question", "For each: unfamiliar piece (bar numbers) ⇄ named set work (exact location)", "Similarities and differences, explained in context", "Judgement: how typical is the piece of its style?"]),
             ("essay", "Model paragraph on harmony (unfamiliar piece: a 1950s film cue for strings)", [
                 ("The harmony in the unfamiliar piece is largely non-functional: bars 1–8 repeat a dissonant chord over a tonic pedal without resolving.", "AO3: precise feature with bar numbers."),
                 ("This is very similar to Herrmann's Prelude to <i>Psycho</i>, where the minor-major 7th chord is repeated without resolution to sustain anxiety, although the unfamiliar piece is slower, so the effect is brooding rather than frantic.", "AO4: a named set work, an exact feature and a difference in effect."),
                 ("Both reflect mid-20th-century film scoring, where harmony serves mood rather than tonal argument, suggesting the piece is a thriller or suspense cue.", "Contextual judgement drawn from the comparison."),
             ], "Each paragraph: unfamiliar piece → comparison → effect → context. End with an overall judgement."),
         ]),
]
