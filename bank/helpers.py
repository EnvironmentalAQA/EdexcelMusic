"""Shared builders for the 9MU0 Appraising bank.

L()      a Section A listening question on a set work (13-15 marks), parts as (text, marks, [marking points], d)
E30()    a Question 6 essay on a set work (30 marks, levels + AO3/AO4 content)
E20()    a Question 5 essay on an unfamiliar piece (20 marks), with a link to a recording
DICT()   a Question 4 melodic dictation (8 marks): the skeleton score, the Play button and a note-by-note mark scheme
The levels paraphrase Pearson's five-level grid (AO3 contextual and analytical knowledge, AO4 appraising and judgement)."""
from gen.model import Q, P, S
from gen.figures import bars_of, beats
from bank.topics import BY_SLUG

_LV30 = [
    "Level 5 (25–30): Sophisticated links between the music and its historical, social and cultural context; a critical, evaluative argument with "
    "sustained, precise musical examples and excellent vocabulary; relevant works used to justify the most important points.",
    "Level 4 (19–24): Detailed links to context; a controlled argument with fluently embedded examples and competent vocabulary; relevant works "
    "justify points.",
    "Level 3 (13–18): Relevant links to context; a clear response with relevant examples and satisfactory vocabulary; other works illustrate basic points.",
    "Level 2 (7–12): General links to context; general points identifying some elements, with general explanation of effects; vocabulary with errors; "
    "attempts to refer to other works.",
    "Level 1 (1–6): Limited awareness of context; little reference to the music; basic vocabulary with errors; little attempt to link to other works.",
    "Note: 0 marks – no rewardable material. AO3 10 marks and AO4 20 marks are assessed together: the greater emphasis is on evaluation and judgement.",
]
_LV20 = [
    "Level 5 (17–20): Sophisticated links to context; a critical, evaluative argument with sustained, precise musical examples from the unfamiliar piece; "
    "excellent vocabulary; relevant works used to justify the most important points.",
    "Level 4 (13–16): Detailed links to context; a controlled argument with fluently embedded examples; competent vocabulary; relevant works justify points.",
    "Level 3 (9–12): Relevant links to context; a clear response with relevant examples; satisfactory vocabulary; other works illustrate basic points.",
    "Level 2 (5–8): General links to context; general points on some elements; vocabulary with errors; attempts to refer to other works.",
    "Level 1 (1–4): Limited awareness of context; little reference to the music; basic vocabulary; little attempt to link to other works.",
    "Note: 0 marks – no rewardable material. AO3 and AO4 are assessed together.",
]
_YT = "https://www.youtube.com/results?search_query="


def L(id, topic, intro, *parts, also=()):
    return Q(id, topic, [P(t, m, list(ms), d=d) for t, m, ms, d in parts], intro=intro, kind="listen", also=list(also))


def E30(id, topic, title, ao3, ao4, d=4, also=()):
    text = (f"{title} Relate your discussion to other relevant works. These may include set works, wider listening or other music.")
    return Q(id, topic, [P(text, 30, _LV30 + [f"AO3: {x}" for x in ao3] + [f"AO4: {x}" for x in ao4], d=d, lines=26)], kind="essay", title="Essay",
             also=list(also))


def E20(id, area, piece, search, title, ao3, ao4, d=4):
    intro = (f'Listen to <b>{piece}</b> (<a href="{_YT}{search}" target="_blank">find a recording</a>). '
             "You have not studied this piece: treat it as the unfamiliar piece of Question 5.")
    text = f"{title} Relate your answer to other relevant works – set works, wider listening or other music."
    return Q(id, "comparison", [P(text, 20, _LV20 + [f"AO3: {x}" for x in ao3] + [f"AO4: {x}" for x in ao4], d=d, lines=22)], intro=intro,
             kind="comparison", title="Unfamiliar piece", also=[area])


_NAME = {"w": "semibreve", "h": "minim", "q": "crotchet", "e": "quaver", "s": "semiquaver"}
_FLAT_ORDER, _SHARP_ORDER = "BEADGCF", "FCGDAEB"


def _spell(tok, key, bar_acc):
    _k, idx, acc, d, dots = tok
    letter = "CDEFGAB"[idx % 7]
    octave = idx // 7
    if acc:
        bar_acc[(letter, octave)] = acc
    acc = bar_acc.get((letter, octave), "") or ("#" if key > 0 and letter in _SHARP_ORDER[:key] else "b" if key < 0 and letter in _FLAT_ORDER[:-key] else "")
    acc = {"#": "♯", "b": "♭", "n": ""}.get(acc, "")
    dur = ("dotted " if dots else "") + _NAME[d]
    return f"{letter}{acc}{octave} {dur}"


def DICT(id, notes, blank, key=0, time="4/4", tempo=80, d=3, clef="treble", what=""):
    """notes: the whole melody; blank: the bars the candidate completes (one mark per note in them, 8 notes in all)."""
    pts = []
    num, den = (int(x) for x in time.split("/"))
    for bno, bar in enumerate(bars_of(notes), 1):
        if bno not in blank:
            continue
        pos, acc = 0.0, {}
        for tok in bar:
            beat = 1 + pos / (4 / den) if den == 4 else 1 + pos / 0.5
            if tok[0] == "note":
                pts.append(f"Bar {bno}, {'beat' if den == 4 else 'quaver'} {beat:g}: {_spell(tok, key, acc)}")
            pos += beats(tok)
    assert len(pts) == 8, (id, len(pts))
    fig = S(notes, time=time, key=key, clef=clef, blank=list(blank), tempo=tempo)
    rng = f"bars {blank[0]} to {blank[-1]}" if len(blank) > 1 else f"bar {blank[0]}"
    text = (f"Complete the melody in {rng}{what}. You will hear the whole melody five times, with a pause after each playing. "
            "Write the pitches and rhythms on the stave.")
    ms = pts + ["Note: one mark for each note with the correct pitch and rhythm. Where a note has only the pitch or only the rhythm correct, "
                "count it as half a mark and round down the total.",
                "Accept enharmonic equivalents only where the key makes them unambiguous; notes may be beamed or flagged."]
    return Q(id, "dictation", [P(text, 8, ms, d=d, lines=0)], figs=[fig], kind="dictation", audio=notes, title="Dictation")
