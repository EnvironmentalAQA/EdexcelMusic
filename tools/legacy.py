"""Split the old-specification papers in official-papers/legacy/ into questions.

    python tools/legacy.py [--crops] [--pdfdata] [UNIT-SERIES ...]

For every LEG-<UNIT>-QP-<SERIES>.pdf it finds each numbered question, its lettered parts, the marks on each
part, the text, and the page area it covers; and in the matching LEG-<UNIT>-MS-<SERIES>.pdf the rows for that
question.  Writes data/legacy_raw.json; --crops renders past/img/L-*.png (question and mark scheme, answer lines
squeezed out); --pdfdata writes past/pdfdata/L-*.json for the paper builder (question numbers blanked so the
builder can renumber them).  Which questions are kept is decided later, in gen/legacy.py.

Three layouts (LAYOUT in bank/legacy_spec.py):
  aqa      "1 (a)" labels in a left column, marks "[2 marks]" / "(2 marks)"
  ocr      bold question number, "(a)" / "(i)" labels, marks "[2]", "[Total: 12]"
  edexcel  bold question number, "(a)" labels, marks "(2)" at the right, "(Total 8 marks)"
"""
import io, json, os, re, sys
import numpy as np
import pymupdf
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from bank.legacy_spec import LAYOUT
from bank import legacy_spec as _LS
# optional: section / topic headings that close the question above them; the heading and any shared material
# after it (a scenario used by several questions) become the start of the next question
HEADINGS = re.compile(_LS.HEADINGS, re.I) if getattr(_LS, "HEADINGS", None) else None
SHARED = re.compile(_LS.SHARED, re.I) if getattr(_LS, "SHARED", None) else None   # headings whose scenario is shared
try:
    from gen import printimg
except Exception:
    printimg = None

SRC = os.path.join(ROOT, "official-papers", "legacy")
OUT = os.path.join(ROOT, "data", "legacy_raw.json")
IMG = os.path.join(ROOT, "past", "img")
PDFDATA = os.path.join(ROOT, "past", "pdfdata")

PLUS = re.compile(r"(\d{1,2})\s*(?:marks?)?\s*\+\s*(\d{1,2})\s*marks?", re.I)   # "[4 marks + 4 marks]"
MARK = {"aqa": re.compile(r"[\[(](\d{1,2})\s*marks?[\])]", re.I),
        "ocr": re.compile(r"\[(\d{1,2})\]"),
        "edexcel": re.compile(r"^\((\d{1,2})\)$")}[LAYOUT]
TOTAL = {"aqa": None,
         "ocr": re.compile(r"\[\s*Total\s*:?\s*(\d{1,3})\s*\]", re.I),
         "edexcel": re.compile(r"\(\s*Total\s*(?:for\s+question\s+\d+\s*(?:is|=)\s*)?(\d{1,3})\s*marks?\s*\)", re.I)}[LAYOUT]
LABEL = re.compile((r"^(?:Question\s+)?" if getattr(_LS, "QWORD", False) else r"^") + r"(\d{1,2})(\s*\.)?(?:\s*\(\s*([a-z])\s*\))?(?:\s*\(\s*([ivx]+)\s*\))?(?:\s+(.*))?$")
PART = re.compile(r"^\(\s*([a-z])\s*\)(?:\s*\(\s*([ivx]+)\s*\))?(?:\s+(.*))?$")
END = re.compile(r"END OF (THE )?(QUESTIONS|QUESTION PAPER|PAPER|EXAMINATION)|TOTAL FOR PAPER|^Acknowledgement|Copyright Acknowledgements|^ADDITIONAL (ANSWER |PAGE)", re.I)
NOISE = re.compile(r"physicsandmathstutor|^pmt$|Turn over|^©|Do not write|outside the|^box$|^the box will|^not be scanned|^for marking|^Areas outside|leave\s*blank|^\*|" + (r"^\(\d{1,2}\)$|" if LAYOUT != "edexcel" else "") + r"^WMP|^PMT|^Page \d|^\d{6,}|"
                   r"^Question\s*$|^number$|^Extra space|^\[Extra space\]|There are no questions printed|BLANK PAGE|DO NOT WRITE", re.I)
DOTS = re.compile(r"^[\s.…_·…]*$|^\d\s*[.…_]{6,}$|^[.…_]{8,}")


def lines_of(page):
    W, H = page.rect.width, page.rect.height
    rot = page.rotation_matrix if page.rotation else None
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if not sp:
                continue
            t = re.sub(r"\s+", " ", " ".join(s["text"] for s in sp)).strip()
            if rot is not None:
                bb = [pymupdf.Rect(s["bbox"]) * rot for s in sp]
                for s_, r_ in zip(sp, bb):
                    s_["bbox"] = (r_.x0, r_.y0, r_.x1, r_.y1)
            x0, y0 = sp[0]["bbox"][0], min(s["bbox"][1] for s in sp)
            x1, y1 = max(s["bbox"][2] for s in sp), max(s["bbox"][3] for s in sp)
            out.append({"t": t, "x": x0, "y": y0, "x1": x1, "y1": y1, "first": sp[0]["text"].strip(), "fx1": sp[0]["bbox"][2],
                        "bold": bool(sp[0]["flags"] & 16) or "Bold" in sp[0]["font"], "W": W, "H": H})
    out.sort(key=lambda l: (l["y"], l["x"]))
    rows, row = [], []
    for l in out:                         # same row = tops within 4pt (labels and text are often a fraction apart)
        if row and l["y"] - row[0]["y"] > 4:
            rows.append(row); row = []
        row.append(l)
    if row:
        rows.append(row)
    out = [l for r in rows for l in sorted(r, key=lambda l: l["x"])]
    # boxed two-digit question numbers ("0" "1" in separate boxes) -> one label line "01"
    i = 0
    while i < len(out) - 1:
        a, b = out[i], out[i + 1]
        if (re.fullmatch(r"\d", a["t"]) and re.fullmatch(r"\d", b["first"]) and a["x"] < W * 0.2 and abs(a["y"] - b["y"]) < 3
                and 0 <= b["x"] - a["x1"] < 25):
            a.update(t=a["t"] + b["t"], first=a["t"] + b["first"], x1=b["x1"], y1=max(a["y1"], b["y1"]), fx1=b["fx1"], merged=True)
            del out[i + 1]
            continue
        i += 1
    return out


def body(page, ls):
    H = page.rect.height
    W = page.rect.width
    return [l for l in ls if H * 0.058 < l["y"] < H * 0.945 and not NOISE.search(l["t"]) and
            not (re.fullmatch(r"\d{1,2}", l["t"]) and l["x"] > W * 0.15)]


def number_box(page, l, qn):
    """Bounding box of just the question-number digits at the start of a label line (for renumbering)."""
    if l.get("merged"):
        return (l["x"], l["y"], l["fx1"] - l["x"], l["y1"] - l["y"])
    if page.rotation:
        return (l["x"], l["y"], min(14.0, l["fx1"] - l["x"]), l["y1"] - l["y"])
    rd = page.get_text("rawdict", clip=pymupdf.Rect(l["x"] - 2, l["y"] - 2, l["fx1"] + 2, l["y1"] + 2))
    digs = []
    for b in rd["blocks"]:
        for ln in b.get("lines", []):
            for s in ln["spans"]:
                for c in s["chars"]:
                    if c["c"].isdigit() and not digs or (digs and c["c"].isdigit() and abs(c["bbox"][0] - digs[-1][2]) < 3):
                        digs.append(c["bbox"])
                    elif digs and not c["c"].isdigit():
                        break
                if digs:
                    break
            if digs:
                break
        if digs:
            break
    if not digs:
        return (l["x"], l["y"], min(14.0, l["fx1"] - l["x"]), l["y1"] - l["y"])
    x0 = min(d[0] for d in digs); x1 = max(d[2] for d in digs); y0 = min(d[1] for d in digs); y1 = max(d[3] for d in digs)
    return (x0, y0, x1 - x0, y1 - y0)


# ----------------------------------------------------------------------------- question papers
def is_letter(c, cur):
    """'(i)', '(v)', '(x)' are roman sub-parts unless the letters before them have been used."""
    if c not in "ivx":
        return True
    last = cur["parts"][-1]["part"] if cur and cur["parts"] else None
    return (c == "i" and last == "h") or (c == "v" and last == "u") or (c == "x" and last == "w")


def parse_qp(path):
    doc = pymupdf.open(path)
    qs, cur, part, qx = [], None, None, None
    ended = False
    pending, pre_text, pre_pages = None, "", {}
    ctx, ctx_src = None, None
    shared = False      # a long shared scenario after a heading: shown again with every later question until the next heading
    for pn in range(1, len(doc)):
        if ended:
            break
        page = doc[pn]
        ls = body(page, lines_of(page))
        if not ls:
            continue
        txt = " ".join(l["t"] for l in ls)
        if re.search(r"There are no questions printed on this page|BLANK PAGE|ADDITIONAL (ANSWER )?(SPACE|PAGE)", txt, re.I) and len(ls) < 8:
            continue
        for l in ls:
            if END.search(l["t"]):
                ended = True
                if cur:
                    cur["end"] = (pn, l["y"])
                break
            W = l["W"]
            m = LABEL.match(l["first"]) if l["x"] < W * 0.2 else None
            if HEADINGS and cur and not m and HEADINGS.search(l["t"]) and pending is None:
                pending = (pn, l["y"])
                cur["end"] = pending
                ctx = None
                shared = bool(SHARED and SHARED.search(l["t"]))
            if m:
                rest = (m.group(5) or "").strip()
                if l["first"] != l["t"]:
                    rest = (rest + " " + l["t"][len(l["first"]):]).strip()
                n = int(m.group(1))
                letter = m.group(3)
                pr = PART.match(rest) if not letter else None
                if pr and is_letter(pr.group(1), cur if cur and n == cur["q"] else None):
                    letter, rest = pr.group(1), (pr.group(3) or "").strip()
                ok = not DOTS.match(rest) or rest == ""
                if LAYOUT == "aqa" and rest and not letter:
                    ok = ok and len(rest) > 2 and rest[0].isupper() and l["x"] < W * 0.12
                if ok and qx is not None and abs(l["x"] - qx) > 9:
                    ok = False
                if ok and cur and n == cur["q"] and not letter and rest == "":
                    cur["labels"].append((pn, number_box(page, l, n)))
                    continue
                if ok and ((cur is None and n == 1) or (cur and n == cur["q"] + 1) or (cur and n == cur["q"] and letter)):
                    if qx is None:
                        qx = l["x"]
                    if cur is None or n != cur["q"]:
                        if pending:
                            ctx = ({"start": pending, "end": (pn, l["y"]), "pages": {k: list(v) for k, v in pre_pages.items()}, "text": pre_text}
                                   if shared and len(pre_text) > 250 else None)
                            ctx_src = n
                        cur = {"q": n, "start": pending or (pn, l["y"]), "label": (pn, number_box(page, l, n)), "parts": [], "stem": pre_text,
                               "marks_total": None, "pages": pre_pages, "labels": []}
                        qs.append(cur)
                        part = None
                        if ctx and (n == ctx_src or not pending):
                            cur["shared"] = True           # under a shared scenario: classified by its own wording
                            if n != ctx_src:
                                cur["ctx"] = ctx
                        pending, pre_text, pre_pages = None, "", {}
                    else:
                        cur["labels"].append((pn, number_box(page, l, n)))
                    if letter:
                        if not cur["parts"] or cur["parts"][-1]["part"] != letter:
                            cur["parts"].append({"part": letter, "marks": 0, "text": ""})
                        part = cur["parts"][-1]
                    l = dict(l, t=rest)
            if cur is None:
                continue
            if pending:
                pg = pre_pages.setdefault(pn, [l["y"], l["y1"]])
                pg[1] = max(pg[1], l["y1"])
                if not DOTS.match(l["t"]):
                    pre_text += " " + l["t"]
                continue
            pm = PART.match(l["t"]) if l["x"] < W * 0.3 else None
            if pm and is_letter(pm.group(1), cur):
                if not cur["parts"] or cur["parts"][-1]["part"] != pm.group(1):
                    cur["parts"].append({"part": pm.group(1), "marks": 0, "text": ""})
                part = cur["parts"][-1]
                l = dict(l, t=(pm.group(3) or ""))
            elif pm:
                l = dict(l, t=(pm.group(3) or ""))
            pg = cur["pages"].setdefault(pn, [l["y"], l["y1"]])
            pg[1] = max(pg[1], l["y1"])
            t = l["t"]
            if TOTAL:
                tm = TOTAL.search(t)
                if tm:
                    cur["marks_total"] = int(tm.group(1))
                    t = TOTAL.sub("", t)
            t = PLUS.sub(lambda m: f"{int(m.group(1)) + int(m.group(2))} marks", t)
            mk = [int(x) for x in MARK.findall(t)] if LAYOUT != "edexcel" else ([int(MARK.match(t).group(1))] if MARK.match(t) and l["x"] > W * 0.7 else [])
            if mk:
                (part if part else cur).setdefault("marks", 0)
                if part:
                    part["marks"] += sum(mk)
                else:
                    cur["stem_marks"] = cur.get("stem_marks", 0) + sum(mk)
                t = MARK.sub("", t) if LAYOUT != "edexcel" else ""
            if DOTS.match(t) or re.fullmatch(r"\(\s*[ivx]+\s*\)", t.strip()):
                continue
            if part:
                part["text"] += " " + t
            else:
                cur["stem"] += " " + t
    for i, q in enumerate(qs):
        if i + 1 < len(qs):
            q.setdefault("end", qs[i + 1]["start"])
        q["marks"] = q["marks_total"] or (sum(p["marks"] for p in q["parts"]) + q.get("stem_marks", 0))
        whole = q["stem"] + " " + " ".join(p["text"] for p in q["parts"])
        pm_ = [p["marks"] for p in q["parts"]]
        if len(pm_) >= 2 and len(set(pm_)) == 1 and re.search(r"\bone of the following\b|\beither\b|\bOR\b", whole):
            q["marks"] = pm_[0]
            q["choice"] = True
    return doc, qs


def dotted_blanks(page, y0, y1):
    """Answer lines and 'extra space' prompts to paint out before squeezing (span by span, so a mark
    printed at the end of an answer line stays)."""
    out = []
    rot = page.rotation_matrix if page.rotation else None
    for bl in page.get_text("dict")["blocks"]:
        for ln in bl.get("lines", []):
            for sp in ln["spans"]:
                t = sp["text"].strip()
                if not t:
                    continue
                r = pymupdf.Rect(sp["bbox"])
                if rot is not None:
                    r = r * rot
                if not (y0 - 2 <= r.y0 <= y1):
                    continue
                if re.fullmatch(r"[\s.…_·]{4,}", t) or re.fullmatch(r"\d\s*[.…_]{6,}", t) or re.fullmatch(r"\[?Extra space\]?", t, re.I) \
                        or re.fullmatch(r"(Answer|answer)\s*[=:]?\s*[.…_]{6,}", t):
                    out.append((r.x0 - 1, r.y0 - 1, r.x1 + 1, r.y1 + 1))
    W, H = page.rect.width, page.rect.height
    for d in page.get_drawings():
        r = d["rect"]
        if y0 <= r.y0 <= y1 and r.height < 1.5 and r.width > W * 0.45 and not d.get("fill"):     # ruled answer lines
            out.append((r.x0 - 1, r.y0 - 1, r.x1 + 1, r.y1 + 1))
        elif r.width > W * 0.6 and r.height > H * 0.4:                                            # page frame
            out += [(r.x0 - 1.5, r.y0 - 1.5, r.x1 + 1.5, r.y0 + 1.5), (r.x0 - 1.5, r.y1 - 1.5, r.x1 + 1.5, r.y1 + 1.5),
                    (r.x0 - 1.5, r.y0 - 1.5, r.x0 + 1.5, r.y1 + 1.5), (r.x1 - 1.5, r.y0 - 1.5, r.x1 + 1.5, r.y1 + 1.5)]
        elif r.width < 2.5 and r.height > H * 0.4:                                                # margin rule
            out.append((r.x0 - 1.5, r.y0 - 1.5, r.x1 + 1.5, r.y1 + 1.5))
    return out


def regions(doc, q):
    out = regions(doc, q["ctx"]) if q.get("ctx") else []
    p0, y0 = q["start"]
    p1, y1 = q.get("end", (max(q["pages"]), None))
    for pn in range(p0, p1 + 1):
        page = doc[pn]
        H = page.rect.height
        if pn not in q["pages"] and pn != p1:
            continue
        ys = (y0 - 5) if pn == p0 else H * 0.058
        if pn == p1 and y1 is not None:
            ye = y1 - 5
        else:
            last = max((l["y1"] for l in body(page, lines_of(page)) if l["y"] >= ys), default=None)
            drw = [d["rect"].y1 for d in page.get_drawings() if d["rect"].y0 >= ys and d["rect"].y1 < H * 0.94 and d["rect"].width < page.rect.width * 0.85]
            if last is None and not drw:
                continue
            ye = min(H * 0.945, max([last or 0] + drw) + 6)
        if ye - ys > 14:
            out.append((pn, ys, ye))
    return out


FIGCAP = re.compile(r"^Figures?\s+(\d{1,2})\s*[a-z]?\b")
FIGREF = re.compile(r"\bFigures?\s+(\d{1,2})[a-z]?(?:\s*(?:,|and|&)\s*(\d{1,2})[a-z]?)?", re.I)


def booklet_figures(doc, qs):
    """{figure number: [(page, y0, y1)]} from booklet pages after the last question (BOOKLET in legacy_spec).
    A page without a caption that follows a figure page continues that figure."""
    last = max(max(q["pages"]) for q in qs if q["pages"])
    figs, cur = {}, None
    for pn in range(last + 1, len(doc)):
        page = doc[pn]
        H = page.rect.height
        ls = body(page, lines_of(page))
        txt = " ".join(l["t"] for l in ls)
        if not ls or re.search(r"BLANK PAGE|Do not return the (Resource|Source) Booklet|Resource Booklet\s*$", txt, re.I) and len(ls) < 12:
            cur = None
            continue
        caps = [int(m.group(1)) for l in ls for m in [FIGCAP.match(l["t"])] if m]
        if caps and figs and min(caps) < max(figs) and min(caps) not in (cur,):     # numbering restarts: another section's sources
            break
        if caps:
            for n in dict.fromkeys(caps):
                figs.setdefault(n, []).append((pn, H * 0.058, H * 0.945))
            cur = caps[-1]
        elif cur is not None:
            figs[cur].append((pn, H * 0.058, H * 0.945))
    return figs


def figure_regions(q, figs):
    text = q["stem"] + " " + " ".join(p["text"] for p in q["parts"])
    want = []
    for m in FIGREF.finditer(text):
        for g in m.groups():
            if g and int(g) in figs and int(g) not in want:
                want.append(int(g))
    out = []
    for n in want:
        out += [r for r in figs[n] if r not in out]
    return out


def squeeze_img(img, keep_px):
    a = np.asarray(img)
    h, w = a.shape
    band = a[:, int(w * 0.01):int(w * 0.99)]
    blank = ~(band < 215).any(axis=1)
    keep, run = [], 0
    for y, b in enumerate(blank):
        run = run + 1 if b else 0
        if run <= keep_px:
            keep.append(y)
    img = Image.fromarray(a[keep])
    g = np.asarray(img)
    rows = (g < 200).any(axis=1)
    last = len(rows) - 1
    while last > 0 and not rows[last]:
        last -= 1
    return img.crop((0, 0, img.width, min(img.height, last + 10)))


def render(doc, regs, path, zoom=1.5, labels=None):
    ims = []
    for pn, ys, ye in regs:
        page = doc[pn]
        W = page.rect.width
        x0, x1 = 26, W - 40
        pix = page.get_pixmap(clip=pymupdf.Rect(x0, ys, x1, ye), matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csGRAY)
        img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")
        dr = ImageDraw.Draw(img)
        for bx0, by0, bx1, by1 in dotted_blanks(page, ys, ye):
            dr.rectangle([(bx0 - x0) * zoom, (by0 - ys) * zoom, (bx1 - x0) * zoom, (by1 - ys) * zoom], fill=255)
        for lpn, (lx, ly, lw, lh) in (labels or []):      # mask question numbers (builder papers renumber them)
            if lpn == pn and ys - 2 <= ly <= ye:
                dr.rectangle([(lx - 2 - x0) * zoom, (ly - 2 - ys) * zoom, (lx + lw + 2 - x0) * zoom, (ly + lh + 2 - ys) * zoom], fill=255)
        ims.append(squeeze_img(img, int(16 * zoom)))
    ims = [i for i in ims if i.height > 8]
    if not ims:
        return None
    Wd = max(i.width for i in ims)
    gap = 12
    canvas = Image.new("L", (Wd, sum(i.height for i in ims) + gap * (len(ims) - 1)), 255)
    y = 0
    for i, im in enumerate(ims):
        canvas.paste(im, (0, y))
        y += im.height
        if i < len(ims) - 1:
            for x in range(0, Wd, 8):
                for dx in range(4):
                    if x + dx < Wd:
                        canvas.putpixel((x + dx, y + gap // 2), 185)
            y += gap
    canvas.quantize(colors=16).save(path, optimize=True)
    return list(canvas.size)


def print_region(page, x0, x1, y0, y1, labels, blanks, zoom=2.0, keep_pt=16):
    """Builder print image (same encoding as gen/printimg): blanks and labels painted white, empty runs squeezed,
    label positions kept relative to the squeezed image."""
    pix = page.get_pixmap(clip=pymupdf.Rect(x0, y0, x1, y1), matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csGRAY)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")
    dr = ImageDraw.Draw(img)
    for (bx0, by0, bx1, by1) in blanks:
        dr.rectangle([(bx0 - x0) * zoom, (by0 - y0) * zoom, (bx1 - x0) * zoom, (by1 - y0) * zoom], fill=255)
    out = []
    for (lx, ly, lw, lh, kind, part) in labels:
        pad = 1.2
        dr.rectangle([(lx - x0 - pad) * zoom, (ly - y0 - pad) * zoom, (lx - x0 + lw + pad) * zoom, (ly - y0 + lh + pad) * zoom], fill=255)
        out.append([round(lx - x0, 2), round(ly - y0, 2), round(lw, 2), round(lh, 2), kind, part])
    a = np.asarray(img)
    w = a.shape[1]
    blank = ~(a[:, int(w * 0.01):int(w * 0.99)] < 215).any(axis=1)
    for l in out:
        r0, r1 = int(l[1] * zoom), int((l[1] + l[3]) * zoom) + 1
        blank[max(0, r0):r1] = False
    keep, run = [], 0
    for y, bl in enumerate(blank):
        run = run + 1 if bl else 0
        if run <= keep_pt * zoom:
            keep.append(y)
    newy = np.cumsum(np.isin(np.arange(len(blank)), keep)) - 1
    a = a[keep]
    for l in out:
        l[1] = round(float(newy[min(len(newy) - 1, int(l[1] * zoom))]) / zoom, 2)
    rows = (a < 200).any(axis=1)
    last = len(rows) - 1
    while last > 0 and not rows[last]:
        last -= 1
    floor = int(max([(l[1] + l[3]) * zoom + 10 for l in out] or [0]))
    a = a[:max(min(len(a), last + 8), min(len(a), floor))]
    img = Image.fromarray(a)
    return {"w": img.width, "h": img.height, "z": zoom, "d": printimg.encode(img), "l": out}


def print_regions(doc, regs, labels):
    if printimg is None:
        return []
    out = []
    for pn, ys, ye in regs:
        page = doc[pn]
        here = [(x, y, w, h, "txt", None) for (lp, (x, y, w, h)) in labels if lp == pn and ys - 2 <= y < ye]
        out.append(print_region(page, 30, page.rect.width - 40, ys, ye, here, dotted_blanks(page, ys, ye)))
    return out


# ----------------------------------------------------------------------------- mark schemes
MSLAB = re.compile(r"^(?:Question\s*|Q\s*|No\.?\s*)?(\d{1,2})\s*(?:\.|\(\s*[a-z]|[a-z](?:[ivx]+)?\b|\s+(?-i:[A-Z][a-z])|$)", re.I)


def parse_ms(path, qnums):
    """[(qn, page, y, label_box)] - where each question's rows start, chosen as the run of labels that best
    follows the question order (so guidance pages and numbers inside answers are skipped)."""
    doc = pymupdf.open(path)
    cands = []
    for pn in range(len(doc)):
        page = doc[pn]
        ls_ = body(page, lines_of(page))
        for j, l in enumerate(ls_):
            if re.fullmatch(r"Question", l["t"], re.I) and j + 1 < len(ls_) and re.fullmatch(r"\d{1,2}", ls_[j + 1]["t"]) \
                    and ls_[j + 1]["y"] - l["y"] < 40:      # "Question" and its number on separate lines (a table cell)
                cands.append((int(ls_[j + 1]["t"]), pn, l["y"], l))
                continue
            if l["x"] < l["W"] * 0.3:
                m = MSLAB.match(l["first"]) or MSLAB.match(l["t"])
                if m and not re.search(r"\b(19|20)\d\d\b|marks? scheme|\bmark\b.*\bfor\b", l["t"], re.I):
                    cands.append((int(m.group(1)), pn, l["y"], l))
    best = []
    for i, c in enumerate(cands):
        if c[0] != qnums[0]:
            continue
        seq, k = [c], 1
        for d in cands[i + 1:]:
            if k < len(qnums) and d[0] == qnums[k] and (d[1], d[2]) > (seq[-1][1], seq[-1][2]):
                seq.append(d)
                k += 1
        if len(seq) > len(best):
            best = seq
    out = []
    for qn, pn, y, l in best:
        out.append((qn, pn, y, number_box(doc[pn], l, qn)))
    return doc, out


def ms_regions(doc, start, stop):
    out = []
    p0, y0 = start
    p1, y1 = stop if stop else (min(p0 + 3, len(doc) - 1), None)
    for pn in range(p0, p1 + 1):
        page = doc[pn]
        H = page.rect.height
        ls = body(page, lines_of(page))
        if not ls:
            continue
        ys = (y0 - 4) if pn == p0 else max(H * 0.058, min(l["y"] for l in ls) - 4)
        if pn == p1 and y1 is not None:
            ye = y1 - 4
        else:
            ye = max(l["y1"] for l in ls) + 6
        if stop is None and pn > p0 and out:
            break
        if ye - ys > 10:
            out.append((pn, ys, ye))
    return out


# ----------------------------------------------------------------------------- main
def files():
    out = {}
    for n in os.listdir(SRC):
        m = re.match(r"LEG-([A-Z0-9]+)-(QP|MS|INS)-([A-Z]{3}\d\d)\.pdf$", n)
        if m:
            out.setdefault((m.group(1), m.group(3)), {})[m.group(2)] = n
    return out


def series_key(s):
    mon = {"JAN": 1, "FEB": 2, "MAR": 3, "MAY": 5, "JUN": 6, "OCT": 10, "NOV": 11}
    return (int(s[3:]), mon.get(s[:3], 6))


def main():
    crops, pdfdata = "--crops" in sys.argv, "--pdfdata" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    os.makedirs(IMG, exist_ok=True)
    os.makedirs(PDFDATA, exist_ok=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    recs, bad = [], 0
    for (unit, series), fs in sorted(files().items(), key=lambda kv: (kv[0][0], series_key(kv[0][1]))):
        if "QP" not in fs or (only and f"{unit}-{series}" not in only):
            continue
        try:
            doc, qs = parse_qp(os.path.join(SRC, fs["QP"]))
        except Exception as e:
            print(f"!! {unit} {series}: {e}")
            bad += 1
            continue
        if not qs or sum(1 for p in doc for _ in [0] if p.get_text().strip()) < 2:
            print(f"!! {unit} {series}: no questions found (scanned or unusual layout)")
            bad += 1
            continue
        qnums = [q["q"] for q in qs]
        figs = booklet_figures(doc, qs) if getattr(_LS, "BOOKLET", False) else {}
        msdoc, msl = (None, [])
        if fs.get("MS"):
            try:
                msdoc, msl = parse_ms(os.path.join(SRC, fs["MS"]), qnums)
            except Exception as e:
                print(f"   MS error {unit} {series}: {e}")
        total = sum(q["marks"] for q in qs)
        print(f"   {unit:6s} {series}  questions={len(qs):2d}  marks={total:3d}  ms_matched={len(msl):2d}/{len(qs)}")
        rec = {"unit": unit, "series": series, "qp": fs["QP"], "ms": fs.get("MS"), "ins": fs.get("INS"), "total": total, "items": []}
        msmap = {m[0]: m for m in msl}
        for q in qs:
            iid = f"L-{unit}-{series}-{q['q']:02d}"
            regs = regions(doc, q)
            regs = regs + [r for r in figure_regions(q, figs) if r not in regs] if figs else regs
            subs = [{"part": p["part"], "marks": p["marks"], "text": re.sub(r"\s+", " ", p["text"]).strip()} for p in q["parts"]]
            if not subs:
                subs = [{"part": None, "marks": q["marks"], "text": re.sub(r"\s+", " ", q["stem"]).strip()}]
                stem = ""
            else:
                stem = re.sub(r"\s+", " ", q["stem"]).strip()
            it = {"id": iid, "q": q["q"], "marks": q["marks"], "stem": stem, "subs": subs, "shared": bool(q.get("shared")),
                  "page": regs[0][0] + 1 if regs else q["start"][0] + 1, "pages": sorted({r[0] + 1 for r in regs})}
            labels = [q["label"]] + q["labels"]
            if crops and regs:
                it["img"] = iid + ".png"
                it["size"] = render(doc, regs, os.path.join(IMG, it["img"]))
                if getattr(_LS, "NONUM", False):
                    os.makedirs(os.path.join(ROOT, "past", "nonum"), exist_ok=True)
                    render(doc, regs, os.path.join(ROOT, "past", "nonum", it["img"]), labels=labels)
            pq, pms = [], []
            if pdfdata and regs:
                pq = print_regions(doc, regs, labels)
            if q["q"] in msmap and msdoc is not None:
                _, mp, my, mbox = msmap[q["q"]]
                nxt = [m for m in msl if m[0] > q["q"]]
                stop = (nxt[0][1], nxt[0][2]) if nxt else None
                mregs = ms_regions(msdoc, (mp, my), stop)
                it["ms_page"] = mp + 1
                if crops and mregs:
                    it["ms_img"] = iid + "-ms.png"
                    it["ms_size"] = render(msdoc, mregs, os.path.join(IMG, it["ms_img"]), zoom=1.3)
                if pdfdata and mregs:
                    pms = print_regions(msdoc, mregs, [(mp, mbox)])
            if pq:
                with open(os.path.join(PDFDATA, iid + ".json"), "w") as f:
                    json.dump({"q": pq, "ms": pms}, f, separators=(",", ":"))
            rec["items"].append(it)
        recs.append(rec)
    if only and os.path.exists(OUT):
        keep = [r for r in json.load(open(OUT, encoding="utf-8")) if f"{r['unit']}-{r['series']}" not in only]
        recs = sorted(keep + recs, key=lambda r: (r["unit"], series_key(r["series"])))
    json.dump(recs, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{len(recs)} papers, {sum(len(r['items']) for r in recs)} questions; {bad} papers skipped")


if __name__ == "__main__":
    main()
