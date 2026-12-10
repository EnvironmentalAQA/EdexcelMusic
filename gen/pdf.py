"""Exam-style PDFs (reportlab) laid out like a Pearson Edexcel A level Music paper: cover page, boxed question
numbers "0 1 . 1", "[2 marks]" at the right, ruled answer lines, "Answer = ..." lines for
calculations, Section B multiple-choice questions with answer circles, and mark schemes in
AQA's table (Question | Marking guidance | Mark | Comments)."""
import os, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image,
                                Flowable, KeepTogether, PageBreak, CondPageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

from . import markup, figures
from .model import T, C, P, Q, M

FONT_DIR = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("Arial", os.path.join(FONT_DIR, "arial.ttf")))
pdfmetrics.registerFont(TTFont("Arial-Bold", os.path.join(FONT_DIR, "arialbd.ttf")))
pdfmetrics.registerFont(TTFont("Arial-Italic", os.path.join(FONT_DIR, "ariali.ttf")))
pdfmetrics.registerFont(TTFont("Arial-BoldItalic", os.path.join(FONT_DIR, "arialbi.ttf")))
pdfmetrics.registerFont(TTFont("Sym", os.path.join(FONT_DIR, "seguisym.ttf")))
registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-BoldItalic")

PAGE_W, PAGE_H = A4
LM, RM, TM, BM = 1.5 * cm, 1.9 * cm, 1.8 * cm, 1.8 * cm
LAB_W = 2.3 * cm          # gutter for "0 1 . 1"
LINE_H = 0.85 * cm

ST = {
    "body": ParagraphStyle("body", fontName="Arial", fontSize=11, leading=15),
    "small": ParagraphStyle("small", fontName="Arial", fontSize=8.5, leading=11),
    "cap": ParagraphStyle("cap", fontName="Arial-Bold", fontSize=11, leading=14, alignment=TA_CENTER),
    "marks": ParagraphStyle("marks", fontName="Arial-Bold", fontSize=11, leading=14, alignment=TA_RIGHT),
    "cell": ParagraphStyle("cell", fontName="Arial", fontSize=10, leading=13),
    "cellb": ParagraphStyle("cellb", fontName="Arial-Bold", fontSize=10, leading=13),
    "msc": ParagraphStyle("msc", fontName="Arial", fontSize=9.5, leading=12.4),
    "msb": ParagraphStyle("msb", fontName="Arial-Bold", fontSize=9.5, leading=12.4),
    "h1": ParagraphStyle("h1", fontName="Arial-Bold", fontSize=24, leading=29),
    "h2": ParagraphStyle("h2", fontName="Arial-Bold", fontSize=14, leading=18),
    "center": ParagraphStyle("center", fontName="Arial-Bold", fontSize=11, leading=15, alignment=TA_CENTER),
    "passage": ParagraphStyle("passage", fontName="Arial", fontSize=11, leading=16),
}


def para(s, style="body"):
    return Paragraph(markup.pdf(s), ST[style] if isinstance(style, str) else style)


# ----------------------------------------------------------------------------- furniture
RECORD = None   # when a list, labels record their page position instead of drawing (print images for the paper builder)


def _record(flow, w, h, kind, part):
    x, y = flow.canv.absolutePosition(0, 0)
    RECORD.append((flow.canv.getPageNumber(), x, y, w, h, kind, part))


class Label(Flowable):
    """OCR question number in bold ('4') with the part letter ('(a)') beside it; parts after the first show only '(b)'."""
    def __init__(self, q, part=None):
        super().__init__()
        self.q, self.part = q, part

    def wrap(self, aw, ah):
        return LAB_W, 0.62 * cm

    def draw(self):
        c = self.canv
        show_q = self.part in (None, 1)
        if RECORD is not None:
            if show_q:
                _record(self, 0.55 * cm, 0.5 * cm, "ocr", None)
            return
        c.setFont("Arial-Bold", 11)
        if show_q:
            c.drawString(0, 0.15 * cm, str(self.q))
        if self.part is not None:
            c.drawString(0.6 * cm, 0.15 * cm, f"({chr(96 + self.part)})")


class Lines(Flowable):
    """Ruled answer lines."""
    def __init__(self, n):
        super().__init__()
        self.n = n

    def wrap(self, aw, ah):
        self.width = aw
        return aw, self.n * LINE_H

    def split(self, aw, ah):
        k = int(ah // LINE_H)
        if k <= 0 or k >= self.n:
            return []
        return [Lines(k), Lines(self.n - k)]

    def draw(self):
        c = self.canv
        c.setStrokeColor(colors.HexColor("#8a8a8a"))
        c.setLineWidth(0.5)
        for i in range(self.n):
            y = i * LINE_H + 0.1 * cm
            c.line(0, y, self.width, y)


class AnswerLine(Flowable):
    """'Answer = ______________ unit' at the right."""
    def __init__(self, unit=""):
        super().__init__()
        self.unit = markup.plain(unit or "")

    def wrap(self, aw, ah):
        self.width = aw
        return aw, 0.9 * cm

    def draw(self):
        c = self.canv
        c.setFont("Arial", 11)
        uw = pdfmetrics.stringWidth(self.unit, "Arial", 11) + 6 if self.unit else 0
        x1 = self.width - uw
        x0 = x1 - 5.2 * cm
        c.drawRightString(x0 - 4, 0.25 * cm, "Answer =")
        c.setStrokeColor(colors.HexColor("#444444"))
        c.setLineWidth(0.6)
        c.line(x0, 0.2 * cm, x1, 0.2 * cm)
        if self.unit:
            c.drawString(x1 + 4, 0.25 * cm, self.unit)


class Space(Flowable):
    def __init__(self, h):
        super().__init__()
        self.h = h

    def wrap(self, aw, ah):
        return aw, self.h

    def draw(self):
        pass


def hang(label_flow, body, width=LAB_W):
    t = Table([[label_flow, body]], colWidths=[width, None])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t


def marks_line(n):
    return para(f"({n})", "marks")


# ----------------------------------------------------------------------------- figures
FIG_NO = {"n": 0, "t": 0}


def table_flow(t: T, avail):
    data = [[para(h, "cellb") for h in t.header]] + [[para(c or "", "cell") if (c or not t.blank) else Spacer(1, 0.8 * cm) for c in r] for r in t.rows]
    ncol = len(t.header)
    widths = [w * cm for w in t.widths] if t.widths else [min(avail / ncol, 5.4 * cm)] * ncol
    tb = Table(data, colWidths=widths, hAlign="CENTER")
    tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.6, colors.black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    out = []
    if t.caption:
        out += [para(f"<b>{t.caption}</b>", "cap"), Spacer(1, 4)]
    return out + [tb]


def chart_flow(f: C, avail):
    r = figures.render(f)
    w = min(avail * 0.85, 14.5 * cm)
    h = w * r["h"] / r["w"]
    im = Image(r["png"], width=w, height=h)
    im.hAlign = "CENTER"
    out = []
    if f.caption:
        out += [para(f"<b>{f.caption}</b>", "cap"), Spacer(1, 4)]
    return out + [im]


def figs_flow(figs, avail):
    out = []
    for f in figs:
        out.append(Spacer(1, 6))
        out += table_flow(f, avail) if isinstance(f, T) else chart_flow(f, avail)
        out.append(Spacer(1, 8))
    return out


# ----------------------------------------------------------------------------- questions
def auto_lines(p: P):
    if p.lines is not None:
        return p.lines
    if p.ext:
        return min(26, 3 * p.marks + 2)
    return min(26, max(2, 3 * p.marks - (1 if p.marks >= 3 else 0)))   # 16-mark essays: one page of lines


def part_body(p: P, avail):
    out = [para(p.text)]
    out += figs_flow(p.figs, avail)
    if p.after:
        out += [Spacer(1, 3), para(p.after)]
    out += [Spacer(1, 2), marks_line(p.marks), Spacer(1, 4)]
    if p.draw:
        out.append(Space(p.draw * LINE_H))
    if p.unit is not None:
        work = p.lines if p.lines is not None else 3 + 2 * p.marks
        if work:
            out.append(Space(work * 0.5 * cm))
        out.append(AnswerLine(p.unit))
    elif not p.draw:
        out.append(Lines(auto_lines(p)))
    out.append(Spacer(1, 12))
    return out


def question_flow(n, q: Q, avail):
    body = avail - LAB_W
    story = [CondPageBreak(7 * cm)]
    head = []
    if q.kind == "comp":
        head.append(para("Read the following passage."))
        head.append(Spacer(1, 6))
        rows = [[para(f"<b>{i}</b>", "small"), para(t, "passage")] for i, t in enumerate(q.passage, 1)]
        pt = Table(rows, colWidths=[0.6 * cm, body - 0.6 * cm])
        pt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        head += [pt, Spacer(1, 4), para("Use information in the passage and your own knowledge to answer the following questions. "
                                        "The numbers in the margin are paragraph numbers.", "small"), Spacer(1, 6)]
    if q.audio:
        head.append(para("<i>Dictation – play the melody on this question's web page (Play the melody button), five times with short pauses, "
                         "or ask someone to play the complete melody printed in the mark scheme.</i>", "small"))
        head.append(Spacer(1, 4))
    if q.intro:
        head.append(para(q.intro))
    head += figs_flow(q.figs, body)
    if head:
        story.append(hang(Label(n), head))
        story.append(Spacer(1, 10))
    for j, p in enumerate(q.parts, 1):
        story.append(CondPageBreak(4 * cm))
        story.append(hang(Label(n, None if len(q.parts) == 1 else j), part_body(p, body)))
    return story


def essay_flow(n, pair, avail):
    body = avail - LAB_W
    story = [PageBreak(), hang(Label(n), [para("Write an essay on <b>one</b> of the topics below.")]), Spacer(1, 12)]
    for j, e in enumerate(pair, 1):
        story.append(hang(Label(n, j), [para("<b>Either</b>" if j == 1 else "<b>or</b>"), Spacer(1, 3), para(e.title), Spacer(1, 2), marks_line(25)]))
        story.append(Spacer(1, 12))
    story += [para("Shade the box to indicate which title you have answered.  ☐ 0{0} . 1   ☐ 0{0} . 2".format(n) if n < 10 else
                   "Indicate which title you have answered.", "small"), Spacer(1, 6), Lines(60)]
    return story


# ----------------------------------------------------------------------------- documents
class MsLabel(Flowable):
    """Mark-scheme question label ('01.3'), recordable like Label."""
    def __init__(self, text):
        super().__init__()
        self.text = text
        self.part = int(text.split(".")[1]) if "." in text else None

    def wrap(self, aw, ah):
        self.w = pdfmetrics.stringWidth(self.text, "Arial-Bold", 9.5)
        return self.w, 12

    def draw(self):
        if RECORD is not None:
            _record(self, self.w, 10, "txt", self.part)
            return
        self.canv.setFont("Arial-Bold", 9.5)
        self.canv.drawString(0, 2.5, self.text)


class Doc(BaseDocTemplate):
    def __init__(self, path, footer, deco=True, **kw):
        super().__init__(path, pagesize=A4, leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM, **kw)
        self.footer = footer
        self.deco = deco
        fr = Frame(LM, BM, PAGE_W - LM - RM, PAGE_H - TM - BM, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="p", frames=[fr], onPage=self._deco)])

    def _deco(self, c, doc):
        if not self.deco:
            return
        c.saveState()
        if doc.page > 1:
            c.setFont("Arial", 11)
            c.drawCentredString(PAGE_W / 2, PAGE_H - 1.0 * cm, str(doc.page))
            c.setFont("Arial-Italic", 7)
            c.drawRightString(PAGE_W - 0.5 * cm, PAGE_H - 1.0 * cm, "Do not write")
            c.drawRightString(PAGE_W - 0.5 * cm, PAGE_H - 1.3 * cm, "outside the box")
            c.setStrokeColor(colors.HexColor("#bbbbbb"))
            c.line(PAGE_W - RM + 0.35 * cm, BM, PAGE_W - RM + 0.35 * cm, PAGE_H - TM)
        c.setFont("Arial", 7.5)
        c.setFillColor(colors.HexColor("#555555"))
        c.drawString(LM, 0.9 * cm, self.footer)
        c.drawRightString(PAGE_W - RM, 0.9 * cm, "Practice material written to the Edexcel 9MU0 specification – not a Pearson paper")
        c.restoreState()


def cover(title, sub, minutes, total, paper=None):
    if not minutes:                                   # topic papers: suggest Pearson's rate (120 minutes for 84 marks)
        minutes = max(5, round(total * 120 / 84 / 5) * 5)
    h, mi = divmod(minutes, 60)
    hrs = " ".join(x for x in (f"{h} hour{'s' if h > 1 else ''}" if h else "", f"{mi} minutes" if mi else "") if x)
    out = [Spacer(1, 0.4 * cm), para("A level", "h2"), para("Music", "h1"), Spacer(1, 6), para(title, "h2"), Spacer(1, 4), para(sub),
           Spacer(1, 0.8 * cm)]
    boxes = Table([[para("<b>Materials</b><br/>For this paper you must have:<br/>• black ink or black ball-point pen<br/>"
                         "You may not use a calculator. Recordings: see each question."),
                    para(f"<b>Time allowed</b><br/>• {hrs}")]], colWidths=[10 * cm, 7 * cm])
    boxes.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, colors.black), ("INNERGRID", (0, 0), (-1, -1), 0.8, colors.black),
                               ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    out += [boxes, Spacer(1, 0.6 * cm)]
    extra = ""
    extra = ""
    instr = ("<b>Instructions</b><br/>• Use black ink or black ball-point pen.<br/>• Fill in the boxes at the top of this page.<br/>" +
             "• Answer <b>all</b> the questions.<br/>" + extra +
             "• You must answer the questions in the spaces provided. Do not write outside the box around each page or on blank pages.<br/>"
             "• Do all rough work in this book. Cross through any work you do not want to be marked.<br/>"
             "<br/><b>Information</b><br/>• The marks for questions are shown in brackets.<br/>"
             f"• The total mark for this paper is {total}.<br/>• The marks for each question are shown in brackets – use this as a guide as to how much "
             "time to spend on each question.<br/>• Answer the number of questions, or parts, each section asks for.")
    out += [para(instr), Spacer(1, 1.2 * cm),
            para("<font size=8 color='#555555'>Written for revision to the Pearson Edexcel A level Music (9MU0) specification. This is not a Pearson paper; "
                 "real past papers are available free from qualifications.pearson.com.</font>"), PageBreak()]
    return out


class Circle(Flowable):
    """AQA answer circle beside each option."""
    def wrap(self, aw, ah):
        return 0.7 * cm, 0.5 * cm

    def draw(self):
        self.canv.setLineWidth(0.8)
        self.canv.circle(0.25 * cm, 0.22 * cm, 0.19 * cm)


def mcq_flow(n, m: M, avail):
    body = avail - LAB_W
    inner = [para(m.stem)] + figs_flow(m.figs, body) + [Spacer(1, 2), marks_line(1), Spacer(1, 3)]
    rows = [[para(f"<b>{L}</b>"), para(o), Circle()] for L, o in zip("ABCD", m.options)]
    tb = Table(rows, colWidths=[0.7 * cm, body - 2.6 * cm, 1.2 * cm], hAlign="LEFT")
    tb.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    inner.append(tb)
    return [CondPageBreak(4.5 * cm), hang(Label(n), inner), Spacer(1, 12)]


def section_head(title, note=""):
    out = [CondPageBreak(8 * cm), para(f"<b>{title}</b>", "center"), Spacer(1, 4)]
    if note:
        out += [para(note, "small"), Spacer(1, 8)]
    return out


MCQ_NOTE = ("Each of Questions in this section is followed by four responses, A, B, C and D. For each question select the best response. "
            "Only <b>one</b> answer per question is allowed. For each answer completely fill in the circle alongside the appropriate answer.")


def build_paper(path, title, sub, minutes, total, questions, mcqs=None, footer="", paper=None, sections=None):
    """sections: [(heading, start_index)] headings printed before questions[start_index]."""
    doc = Doc(path, footer or title)
    avail = PAGE_W - LM - RM
    story = cover(title, sub, minutes, total, paper)
    story.append(para("Answer <b>all</b> questions in the spaces provided.", "center"))
    story.append(Spacer(1, 12))
    heads = dict((i, h) for h, i in (sections or []))
    n = 1
    for i, q in enumerate(questions):
        if i in heads:
            if i:
                story.append(PageBreak())
            story += section_head(heads[i])
        story += question_flow(n, q, avail)
        story.append(Spacer(1, 6))
        n += 1
    if mcqs:
        story += [PageBreak()] + section_head("Section B", MCQ_NOTE)
        for m in mcqs:
            story += mcq_flow(n, m, avail)
            n += 1
    story += [Spacer(1, 14), para("<b>END OF QUESTIONS</b>", "center")]
    doc.build(story)


# ----------------------------------------------------------------------------- mark schemes
GUIDE = re.compile(r"^(Accept|Reject|Ignore|Note|Allow|Do not accept|Credit|Neutral|Must|ECF|Correct answer|One mark)\b|^\d+ marks? for|\(1 mark( for [^)]*)?\)\s*$", re.I)


def split_ms(ms):
    pts, guide = [], []
    for s in ms:
        (guide if GUIDE.search(s) and not s.lower().startswith("correct answer") else pts).append(s)
    return pts, guide


def graded(p: P):
    """True when the comments say how partial credit works ('2 marks for all three; 1 mark for two')."""
    return any(re.search(r"marks? for (all|\d)", g, re.I) for g in split_ms(p.ms)[1])


def mark_label(p: P):
    if any(s.startswith("Level ") for s in p.ms):
        return str(p.marks)
    pts, _ = split_ms(p.ms)
    return f"{p.marks} max" if len(pts) > p.marks and not p.answer and not graded(p) else str(p.marks)


def part_ms_cells(label, p: P):
    from .model import split_levels
    levels, content, other = split_levels(p.ms)
    if levels:
        cell = [para("<b>Levels of response</b>", "msc")]
        for n, lo, hi, txt in levels:
            cell.append(para(f"<b>Level {n} ({lo}–{hi})</b> {txt}", "msc"))
        if content:
            cell.append(para("<b>Possible content</b>", "msc"))
            cell += [para(f"• <i>AO{ao}</i> {txt}", "msc") for ao, txt in content]
        return [MsLabel(label), cell, para(f"<b>{p.marks}</b>", "msb"), [para(x, "msc") for x in other] or [para("", "msc")]]
    pts, guide = split_ms(p.ms)
    ans = []
    if p.answer:
        ans.append(para(f"Correct answer {markup.pdf(p.answer)} = <b>{p.marks} mark{'s' if p.marks > 1 else ''}</b>" + (";;" if p.marks == 2 else ";"), "msc"))
        pts = pts[1:] if p.marks > 1 else []     # the first point restates the answer
        if pts:
            ans.append(para("Accept for <b>1 mark</b>:" if p.marks == 2 else "For partial credit:", "msc"))
    for i, s in enumerate(pts, 1):
        ans.append(para(f"{i}. {s}" if len(pts) > 1 else s, "msc"))
    g = [para(x, "msc") for x in guide] or [para("", "msc")]
    return [MsLabel(label), ans, para(f"<b>{mark_label(p)}</b>", "msb"), g]


def ms_table(rows):
    widths = [1.9 * cm, 9.0 * cm, 1.5 * cm, None]
    W = PAGE_W - LM - RM
    widths[3] = W - sum(w for w in widths[:3])
    head = [[para("<b>Question</b>", "msb"), para("<b>Marking guidance</b>", "msb"), para("<b>Mark</b>", "msb"), para("<b>Comments</b>", "msb")]]
    tb = Table(head + rows, colWidths=widths, repeatRows=1)
    tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6e6e6")),
                            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return tb


def build_ms(path, title, sub, questions, mcqs=None, footer="", sections=None):
    doc = Doc(path, footer or title)
    story = [para("MARK SCHEME", "h2"), para(title, "h1"), Spacer(1, 4), para(sub), Spacer(1, 10),
             para("Section A: one mark per marking point; accept equivalent musical terms. Dictation: the complete melody is printed before the "
                  "question's marks. Essays (Questions 5 and 6) are marked with the levels grids given, AO3 and AO4 together.", "small"), Spacer(1, 10)]
    heads = dict((i, h) for h, i in (sections or []))
    n = 1
    for i, q in enumerate(questions):
        if i in heads:
            story += [Spacer(1, 4), para(f"<b>{heads[i]}</b>", "h2"), Spacer(1, 6)]
        sf = next((f for f in q.figs if type(f).__name__ == "S"), None)
        if q.audio and sf:
            from dataclasses import replace as _rp
            story += [para(f"<b>Question {n} – the complete melody</b>", "small")] + figs_flow([_rp(sf, blank=[], caption="")], PAGE_W - LM - RM) + [Spacer(1, 4)]
        rows = [part_ms_cells(f"{n}" if len(q.parts) == 1 else f"{n} ({chr(96 + j)})", p) for j, p in enumerate(q.parts, 1)]
        rows.append([para("", "msc"), para("<b>Question total</b>", "msb"), para(f"<b>{q.marks}</b>", "msb"), para("", "msc")])
        story += [ms_table(rows), Spacer(1, 12)]
        n += 1
    if mcqs:
        story += [CondPageBreak(6 * cm), para("<b>Section B: multiple-choice key</b> (each correct answer is worth 1 mark)", "h2"), Spacer(1, 6)]
        cells = [[para(f"<b>{n + k:02d}</b>", "cellb"), para(m.answer, "cell")] for k, m in enumerate(mcqs)]
        per = 5
        grid = []
        for r in range(0, len(cells), per):
            row = []
            for c in cells[r:r + per]:
                row += c
            row += [para("")] * (2 * per - len(row))
            grid.append(row)
        tb = Table(grid, colWidths=[1.4 * cm, 1.4 * cm] * per)
        tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
        story.append(tb)
    doc.build(story)
