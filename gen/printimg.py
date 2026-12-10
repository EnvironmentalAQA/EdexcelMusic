"""Print-quality question images for the paper builder's PDF export.

A question (or its mark scheme) is a list of *regions*: vertical slices of an A4 page, each rendered
at ZOOM in 16 grey levels, with every question-number label blanked out and its position recorded,
so the browser can draw new numbers (01, 02 ...) in the same place.  Each region is encoded the way a
PDF image XObject wants it (4 bits per pixel, rows byte-aligned, zlib = /FlateDecode), base64'd:

    {"w": px, "h": px, "z": zoom, "d": base64, "l": [[x, y, w, h, kind, part], ...]}

x, y, w, h are points from the region's top-left; kind is "box" (AQA boxed label) or "txt" (mark-scheme label).
"""
import base64, io, zlib
import numpy as np
import pymupdf
from PIL import Image, ImageDraw

ZOOM = 2.0


def encode(img):
    a = np.asarray(img.convert("L"), dtype=np.uint8) >> 4
    h, w = a.shape
    if w % 2:
        a = np.hstack([a, np.full((h, 1), 15, np.uint8)])
    packed = (a[:, 0::2] << 4) | a[:, 1::2]
    return base64.b64encode(zlib.compress(packed.astype(np.uint8).tobytes(), 9)).decode("ascii")


def trim_bottom(img, pad=8):
    """Cut trailing white space, and a page-frame rule running the full width at the bottom."""
    g = np.asarray(img.convert("L"))
    dk = g < 200
    rows = dk.any(axis=1)
    full = dk.mean(axis=1) > 0.95
    last = len(rows) - 1
    while last > 0 and (not rows[last] or full[last]):
        last -= 1
    return img.crop((0, 0, img.width, min(img.height, last + pad)))


def region(page, x0, x1, y0, y1, labels, blanks=(), zoom=ZOOM, trim=True, squeeze=False, keep_pt=22):
    """Render page area (x0..x1, y0..y1 in pt).  labels: [(x, y, w, h, kind, part)] in page pt, blanked and
    returned relative to the region.  blanks: extra page-pt rectangles to paint white (answer lines, 'continued').
    squeeze: collapse blank runs taller than keep_pt (working space); label positions follow the squeeze."""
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
    if squeeze:
        a = np.asarray(img)
        blank = ~(a < 215).any(axis=1)
        for l in out:        # a blanked label is not empty space
            r0, r1 = int(l[1] * zoom), int((l[1] + l[3]) * zoom) + 1
            blank[max(0, r0):r1] = False
        keep, run = [], 0
        for y, b in enumerate(blank):
            run = run + 1 if b else 0
            if run <= keep_pt * zoom:
                keep.append(y)
        if len(keep) < len(blank):
            newy = np.cumsum(np.isin(np.arange(len(blank)), keep)) - 1
            img = Image.fromarray(a[keep])
            for l in out:
                l[1] = round(float(newy[min(len(newy) - 1, int(l[1] * zoom))]) / zoom, 2)
    if trim:
        # never trim above the lowest label (e.g. the total line under a block of answer lines)
        floor = int(max([(l[1] + l[3]) * zoom + 10 for l in out] or [0]))
        full = img
        img = trim_bottom(img)
        if img.height < floor:
            img = full.crop((0, 0, full.width, min(full.height, floor)))
    return {"w": img.width, "h": img.height, "z": zoom, "d": encode(img), "l": out}


def box_labels(page, ys, xmax=118):
    """Find AQA boxed labels near each y (label text tops): union of the thin box rules left of xmax.
    ys: [(y_text_top, part)] -> [(x, y, w, h, 'box', part)]"""
    rects = []
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "re":
                r = it[1]
                if r.x0 < xmax and (r.width < 2 or r.height < 2) and max(r.width, r.height) < 40:
                    rects.append(r)
            elif it[0] == "l":
                a, b = it[1], it[2]
                if min(a.x, b.x) < xmax and max(abs(a.x - b.x), abs(a.y - b.y)) < 40:
                    rects.append(pymupdf.Rect(min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y)))
    out = []
    for y, part in ys:
        near = [r for r in rects if y - 4 <= r.y0 <= y + 18 and y - 4 <= r.y1 <= y + 19]
        if near:
            x0 = min(r.x0 for r in near); x1 = max(r.x1 for r in near)
            y0 = min(r.y0 for r in near); y1 = max(r.y1 for r in near)
        else:
            x0, x1, y0, y1 = 44.5, (111 if part is not None else 82), y - 1, y + 15
        out.append((x0, y0, x1 - x0, y1 - y0, "box", part))
    return out
