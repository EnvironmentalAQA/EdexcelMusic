"""Give a question the printed material it needs but that sits outside its own crop: the scenario printed before its number,
a scenario shared with an earlier question, or a page of an insert / resource booklet.

data/context.json: {item id: {"qp": pdf, "body": [[page, y0, y1], ...], "ctx": [[pdf, page, y0, y1], ...], "label": str, "below": true}}
  body  the question's own crop (pages from 0, points), starting at its scenario and ending before the next question's
  ctx   shared material in a grey labelled block, above the question (or under it if below: long inserts and booklets)

Run after tools/past.py --crops --pdfdata and build.py (re-runnable: every image is drawn again from official-papers/):
    python tools/context.py [ID ...]      -> site/past/ID.png, site/pdfdata/ID.js
"""
import inspect, io, json, os, sys
import pymupdf
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import past

SITE = os.path.join(past.ROOT, "site")
DOCS = {}


def doc_of(name):
    if name not in DOCS:
        DOCS[name] = pymupdf.open(os.path.join(past.SRC, name))
    return DOCS[name]


def context_blocks(ctx, label, zoom):
    """One shaded image per region, the first under a dark label bar."""
    out = []
    for name, pn, y0, y1 in ctx:
        page = doc_of(name)[pn]
        pix = page.get_pixmap(clip=pymupdf.Rect(30, y0, page.rect.width - 25, min(y1, page.rect.height)),
                              matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csGRAY)
        im = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")
        for x in [*range(int(26 * zoom)), *range(im.width - int(26 * zoom), im.width)]:      # the page frame, so blank space under it can be cut
            if sum(im.crop((x, 0, x + 1, im.height)).histogram()[:225]) > im.height * 0.5:
                im.paste(255, (max(0, x - 1), 0, x + 2, im.height))
        im = past.squeeze(past.trim_bottom(im))
        bar = 0 if out else int(24 * zoom)
        im = im.point(lambda v: 236 if v >= 250 else int(v * 0.9 + 23.6) if v > 120 else v)
        block = Image.new("L", (im.width, im.height + bar + int(6 * zoom)), 236)
        block.paste(im, (0, bar + int(3 * zoom)))
        d = ImageDraw.Draw(block)
        if bar:
            d.rectangle((0, 0, block.width, bar), fill=90)
            d.text((8 * zoom, 5 * zoom), label, fill=255, font=ImageFont.load_default(11.5 * zoom))
        out.append(block)
    return out


def main():
    spec = json.load(open(os.path.join(past.ROOT, "data", "context.json"), encoding="utf-8"))
    papers = json.load(open(past.OUT_JSON, encoding="utf-8"))
    ids, parsed = sys.argv[1:] or list(spec), {}
    kw = {"nolines": True} if "nolines" in inspect.signature(past.render).parameters else {}
    items = {i["id"]: (p, i) for p in papers for i in p["items"]}
    for id_ in ids:
        s, (rec, item) = spec[id_], items[id_]
        doc = doc_of(s["qp"])
        png = os.path.join(SITE, "past", item["img"])
        past.render(doc, s["body"], png, **kw)
        ims = context_blocks(s.get("ctx", []), s.get("label", ""), 1.5)
        at = 0 if s.get("below") else len(ims)
        ims.insert(at, Image.open(png).convert("L"))
        canvas = Image.new("L", (max(i.width for i in ims), sum(i.height for i in ims) + (12 if len(ims) > 1 else 0)), 255)
        y = 0
        for k, im in enumerate(ims):
            y += 12 if k and k == (at or 1) else 0
            canvas.paste(im, (0, y))
            y += im.height
        canvas.quantize(colors=16).save(png, optimize=True)
        item["size"] = list(canvas.size)
        js = os.path.join(SITE, "pdfdata", id_ + ".js")
        if os.path.exists(js):
            from gen import printimg
            head, body = open(js, encoding="utf-8").read().split("]=", 1)
            data = json.loads(body.rstrip().rstrip(";"))
            if s["qp"] not in parsed:
                parsed[s["qp"]] = past.parse_qp(os.path.join(past.SRC, s["qp"]), rec["paper"])[0]
            ps = [p for p in parsed[s["qp"]] if p["q"] == item["q"]]
            q = past.print_regions_qp(doc, s["body"], ps)
            c = [{"w": b.width, "h": b.height, "z": 2.0, "d": printimg.encode(b), "l": []}
                 for b in context_blocks(s.get("ctx", []), s.get("label", ""), 2.0)]
            data["q"] = q + c if s.get("below") else c + q
            with open(js, "w", encoding="utf-8") as f:
                f.write(head + "]=" + json.dumps(data, separators=(",", ":")) + ";\n")
    with open(past.OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(papers, f, indent=1, ensure_ascii=False)
    print(len(ids), "questions given their context")


if __name__ == "__main__":
    main()
