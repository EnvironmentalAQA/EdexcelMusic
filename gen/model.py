"""Data model for the Pearson Edexcel A level Music (9MU0) question bank.

Text markup (gen/markup.py): <b>, <i>, <br>; maths (research methods) in $...$ (LaTeX that both KaTeX and
matplotlib mathtext accept).

Extended answers (6 marks or more, and every 'Discuss' / 'Outline and evaluate' question) are marked by levels, as
AQA does: give the level descriptors with `lv(marks, kind)` (or write "Level n (a–b): ..." lines yourself), then the
indicative content as lines starting "AO1:", "AO2:" or "AO3:".  Short answers use one marking point per mark.

Difficulty d: 1 Foundation (E-D) · 2 Core (C) · 3 Standard (B) · 4 Hard (A) · 5 Stretch (A*).

Mark schemes (P.ms) follow AQA's layout: one marking point per mark (✓); more points than marks means "max n".
Lines beginning "Accept", "Reject", "Ignore", "Note", "Allow", "Condone", "Do not accept" or "ECF" go in the
Comments column and earn nothing themselves.  For a calculation give `answer` (the final value with unit);
the first marking point then restates it.
"""
from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Union
import re

LEVEL = re.compile(r"^Level\s+(\d)\s*\((\d+)\s*[–-]\s*(\d+)\)\s*:\s*")
CONTENT = re.compile(r"^AO([1234])\s*:\s*")

_LV_TEXT = {
    "discuss": [
        "Knowledge is accurate and generally well detailed. Discussion is thorough, apparent and effective. The answer is clear, coherent and "
        "focused; specialist terminology is used effectively. Minor detail or expansion of argument is sometimes lacking.",
        "Knowledge is evident with occasional inaccuracies. Discussion is mostly effective. The answer is mostly clear and organised; specialist "
        "terminology is mostly used appropriately.",
        "Some knowledge is present but limited. Discussion is of limited effectiveness. The answer lacks clarity, accuracy and organisation in places; "
        "terminology is sometimes used inappropriately.",
        "Knowledge is very limited. Discussion is limited, poorly focused or absent. The answer as a whole lacks clarity and has many inaccuracies; "
        "terminology is either absent or inappropriately used."],
    "apply": [
        "Application is clear and effective, with clear links to the scenario throughout. The answer is accurate and well detailed, and specialist "
        "terminology is used effectively.",
        "Application is evident but lacks some effectiveness or detail. Links to the scenario are mostly clear; terminology is mostly appropriate.",
        "Application is limited, with few clear links to the scenario. The answer lacks clarity and has inaccuracies; terminology is used "
        "inappropriately on occasions.",
        "Application is very limited or absent; little or no reference to the scenario."],
    "describe": [
        "The description is accurate, clear, coherent and well detailed, with effective use of specialist terminology.",
        "The description is mostly accurate and clear but lacks some detail; terminology is mostly appropriate.",
        "The description is limited, lacks clarity and has inaccuracies.",
        "The description is very limited or largely inaccurate."],
}


def lv(marks, kind="discuss"):
    """Level descriptors for an extended answer: 4 levels when the marks divide by 4 (8, 12, 16, 20), otherwise 3 (6, 10), 2 for 4.  Returns
    "Level n (a–b): ..." lines, highest first, ending with the 0-mark line."""
    n = 4 if marks >= 8 and marks % 4 == 0 else 3 if marks >= 6 else 2
    size = marks // n
    out = []
    for i in range(n):
        lo, hi = marks - size * (i + 1) + 1, marks - size * i
        if i == n - 1:
            lo = 1
        txt = _LV_TEXT[kind][{4: [0, 1, 2, 3], 3: [0, 2, 3], 2: [0, 3]}[n][i]]
        out.append(f"Level {n - i} ({max(1, lo)}–{hi}): {txt}")
    out.append("Note: 0 marks – no relevant content.")
    return out


def split_levels(ms):
    """(levels [(n, lo, hi, text)], content [(ao, text)], other lines)"""
    levels, content, other = [], [], []
    for s in ms:
        m = LEVEL.match(s)
        c = CONTENT.match(s)
        if m:
            levels.append((int(m.group(1)), int(m.group(2)), int(m.group(3)), s[m.end():]))
        elif c:
            content.append((int(c.group(1)), s[c.end():]))
        else:
            other.append(s)
    return levels, content, other


@dataclass
class T:
    """Table.  blank=True: a table the candidate completes ('' cells are left blank)."""
    header: List[str]
    rows: List[List[str]]
    caption: str = ""
    blank: bool = False
    widths: Optional[List[float]] = None


@dataclass
class C:
    """Graph on graph paper.  series: {label: [(x, y) or (x, y, error), ...]}.
    style 'line' joins points, 'curve' a smooth curve, 'points' crosses only, 'bars' a bar chart, 'blank' empty axes."""
    x_label: str
    y_label: str
    series: dict
    style: str = "line"
    caption: str = ""
    xlim: Optional[Tuple[float, float]] = None
    ylim: Optional[Tuple[float, float]] = None
    size: Tuple[float, float] = (6.0, 3.8)
    logy: bool = False


@dataclass
class S:
    """A line of staff notation (gen/figures.staff).  notes: tokens "C5/q", "F#4/e.", "r/h" (rest), "|" a barline; durations w h q e s,
    "." dots.  key: sharps (+) or flats (-).  blank: bar numbers (1-based) printed empty for the candidate to complete; bar1: the number
    of the first bar shown.  tempo: crotchet beats a minute for the site's Play button."""
    notes: str
    time: str = "4/4"
    key: int = 0
    clef: str = "treble"
    blank: List[int] = field(default_factory=list)
    caption: str = ""
    bar1: int = 1
    tempo: int = 80


Figure = Union[T, C, S]


@dataclass
class P:
    """One numbered part, printed "0 3 . 2".
    ms      marking points (one mark each); extra points = "max n"
    answer  the correct answer for a calculation ("Correct answer = 2 marks")
    unit    answer line: None = ordinary answer lines; "" = "........"; "m s$^{-1}$" = "...... m s⁻¹"
    ext     extended response (a 6-mark quality-of-written-communication question)
    """
    text: str
    marks: int
    ms: List[str] = field(default_factory=list)
    d: int = 3
    answer: str = ""
    unit: Optional[str] = None
    lines: Optional[int] = None
    figs: List[Figure] = field(default_factory=list)
    after: str = ""
    ext: bool = False
    draw: int = 0


@dataclass
class Q:
    id: str
    topic: str                    # main topic slug (bank/topics.py)
    parts: List[P]
    intro: str = ""
    figs: List[Figure] = field(default_factory=list)
    also: List[str] = field(default_factory=list)
    title: str = ""
    kind: str = "listen"          # "listen" (Section A set-work question) · "dictation" · "comparison" (Q5) · "essay" (Q6) (gen/mocks.py)
    audio: str = ""               # dictation: the melody as S-notation tokens, played by the site's Play button

    @property
    def marks(self):
        return sum(p.marks for p in self.parts)

    @property
    def ext_marks(self):
        return sum(p.marks for p in self.parts if p.ext)

    @property
    def passage(self):
        return []

    @property
    def d(self):
        tot = self.marks or 1
        return max(1, min(5, round(sum(p.d * p.marks for p in self.parts) / tot + 0.01)))

    def leaves(self):
        return self.parts


@dataclass
class M:
    """A one-mark multiple-choice question (quick checks, quick-fire and Section B of the mock papers)."""
    id: str
    topic: str
    stem: str
    options: List[str]
    answer: str = "A"
    d: int = 2
    why: str = ""
    figs: List[Figure] = field(default_factory=list)
    marks = 1


@dataclass
class Note:
    """Revision notes for one topic: sections of (heading, [bullet, ...]); keys = key equations/terms;
    mistakes = where marks are lost; examples = worked examples (question, [steps])."""
    topic: str
    sections: List[Tuple[str, List[str]]]
    keys: List[Tuple[str, str]] = field(default_factory=list)
    mistakes: List[str] = field(default_factory=list)
    examples: List[Tuple[str, List[str]]] = field(default_factory=list)
