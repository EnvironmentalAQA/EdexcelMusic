"""Print images of the site's own questions and mark schemes for the paper builder's PDF export.

Each question is laid out exactly as in the mock-paper PDFs (gen/pdf.py), with its labels recorded
instead of drawn, rasterised, and cut into one region per page (see gen/printimg.py).  Results are
cached in build/qimg/ by a hash of the question, so only changed questions are re-rendered."""
import hashlib, json, os
import pymupdf
from reportlab.platypus import Spacer

from . import pdf, printimg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "build", "qimg")
VERSION = "1"


def _regions(path, rec):
    doc = pymupdf.open(path)
    H = pdf.PAGE_H
    out = []
    for i, page in enumerate(doc):
        labs = [(x, H - (y + h), w, h, kind, part) for (pg, x, y, w, h, kind, part) in rec if pg == i + 1]
        x0, x1 = pdf.LM - 4, pdf.PAGE_W - pdf.RM + 4
        out.append(printimg.region(page, x0, x1, pdf.TM - 6, H - pdf.BM + 4, labs))
    doc.close()
    return [r for r in out if r["h"] > 20]


def render(q):
    key = hashlib.md5((VERSION + repr(q)).encode()).hexdigest()[:12]
    os.makedirs(CACHE, exist_ok=True)
    cpath = os.path.join(CACHE, f"{q.id}-{key}.json")
    if os.path.exists(cpath):
        return json.load(open(cpath))
    for old in os.listdir(CACHE):
        if old.startswith(q.id + "-"):
            os.remove(os.path.join(CACHE, old))
    avail = pdf.PAGE_W - pdf.LM - pdf.RM
    tmp = os.path.join(CACHE, "_tmp.pdf")
    pdf.RECORD = []
    try:
        doc = pdf.Doc(tmp, "", deco=False)
        doc.build(pdf.question_flow(1, q, avail))
        qreg = _regions(tmp, pdf.RECORD)
        pdf.RECORD = []
        rows = [pdf.part_ms_cells(f"01.{j}", p) for j, p in enumerate(q.parts, 1)]
        rows.append([pdf.para("", "msc"), pdf.para("<b>Question total</b>", "msb"), pdf.para(f"<b>{q.marks}</b>", "msb"), pdf.para("", "msc")])
        doc = pdf.Doc(tmp, "", deco=False)
        doc.build([pdf.ms_table(rows), Spacer(1, 4)])
        mreg = _regions(tmp, pdf.RECORD)
    finally:
        pdf.RECORD = None
    data = {"q": qreg, "ms": mreg}
    json.dump(data, open(cpath, "w"), separators=(",", ":"))
    return data
