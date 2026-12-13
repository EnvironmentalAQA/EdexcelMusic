"""Small helpers for writing deep-dive SVG diagrams by hand (shared by every deep/*.py file).

Colours are mid-tones drawn with light fills, so diagrams read in both the light and dark themes.
Any helper takes **a: extra attributes, e.g. s=3 -> data-s="3", only="2 3" -> data-only, hl=4 -> data-hl.
"""
import html as _h
import math

C = dict(blue="#3b82f6", green="#22a06b", orange="#f08c00", red="#e03131", purple="#7c3aed", teal="#0ea5a4",
         gold="#d4a017", grey="#8a93a3", pink="#d6336c", brown="#a0522d")


def _attrs(a):
    out = []
    for k, v in a.items():
        if v is None:
            continue
        k = {"s": "data-s", "only": "data-only", "hl": "data-hl", "cls": "class"}.get(k, k.replace("_", "-"))
        out.append(f'{k}="{v}"')
    return (" " + " ".join(out)) if out else ""


def svg(w, h, *parts):
    defs = ("<defs>" + "".join(
        f'<marker id="dk-ar-{n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for n, c in list(C.items()) + [("ink", "#6b7280")]) + "</defs>")
    return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{defs}' + "".join(parts) + "</svg>"


def g(*parts, **a):
    return f"<g{_attrs(a)}>" + "".join(parts) + "</g>"


def text(x, y, s, size=14, anchor="middle", weight=None, fill=None, **a):
    lines = s.split("|")
    st = f' font-weight="{weight}"' if weight else ""
    fl = f' style="fill:{fill}"' if fill else ""
    if len(lines) == 1:
        return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="middle"{st}{fl}{_attrs(a)}>{s}</text>'
    y0 = y - (len(lines) - 1) * size * 0.6
    return (f'<text x="{x}" y="{y0}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="middle"{st}{fl}{_attrs(a)}>'
            + "".join(f'<tspan x="{x}" dy="{0 if i == 0 else size * 1.2}">{ln}</tspan>' for i, ln in enumerate(lines)) + "</text>")


def box(x, y, w, h, label="", color="blue", size=14, r=10, weight="600", fo=0.16, sw=2, under=True, **a):
    """Rounded box centred on (x, y)."""
    c = C.get(color, color)
    under = f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{r}" fill="var(--card,#fff)"/>' if fo < 1 and under else ""
    return g(under + f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{r}" fill="{c}" fill-opacity="{fo}" stroke="{c}" stroke-width="{sw}"/>',
             text(x, y, label, size, weight=weight) if label else "", **a)


def circle(x, y, r, color="blue", label="", size=13, fo=0.18, sw=2, **a):
    c = C.get(color, color)
    under = f'<circle cx="{x}" cy="{y}" r="{r}" fill="var(--card,#fff)"/>' if fo < 1 else ""
    return g(under + f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" fill-opacity="{fo}" stroke="{c}" stroke-width="{sw}"/>',
             text(x, y, label, size, weight="600") if label else "", **a)


def line(x1, y1, x2, y2, color="ink", w=2, dash=None, arrow=True, both=False, **a):
    c = C.get(color, "#6b7280")
    m = f' marker-end="url(#dk-ar-{color})"' if arrow else ""
    if both:
        m += f' marker-start="url(#dk-ar-{color})"'
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d}{m}{_attrs(a)}/>'


def path(d, color="ink", w=2, fill="none", arrow=False, dash=None, **a):
    c = C.get(color, color if color.startswith("#") else "#6b7280")
    m = f' marker-end="url(#dk-ar-{color})"' if arrow else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    f = C.get(fill, fill)
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{f}"{ds}{m}{_attrs(a)}/>'


def arc(cx, cy, r, a0, a1, color="ink", w=3, arrow=True, **a):
    """Clockwise arc (screen angles in degrees, 0 = right, 90 = down)."""
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return path(f"M{x0:.1f},{y0:.1f} A{r},{r} 0 {large} 1 {x1:.1f},{y1:.1f}", color, w, arrow=arrow, **a)


def polar(cx, cy, r, ang):
    return cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang))


def mover(d, color="gold", r=7, dur=4, label="", **a):
    """A dot (optionally labelled) that travels along path d for ever (SMIL)."""
    c = C.get(color, color)
    lab = f'<text font-size="10" text-anchor="middle" dominant-baseline="middle" class="lt" font-weight="700">{label}</text>' if label else ""
    return (f'<g{_attrs(a)}><g><circle r="{r}" fill="{c}"/>{lab}'
            f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="{d}"/></g></g>')


def pulse(x, y, r, color="gold", **a):
    c = C.get(color, color)
    return g(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="3">'
             f'<animate attributeName="r" values="{r};{r * 1.5};{r}" dur="1.6s" repeatCount="indefinite"/>'
             f'<animate attributeName="stroke-opacity" values="1;0.2;1" dur="1.6s" repeatCount="indefinite"/></circle>', **a)


def esc(s):
    return _h.escape(s)


def smooth(pts, t=0.5):
    """Smooth path through points (Catmull-Rom converted to cubic Beziers)."""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) * t / 3, p1[1] + (p2[1] - p0[1]) * t / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * t / 3, p2[1] - (p3[1] - p1[1]) * t / 3)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def axes(x0, y0, x1, y1, xlabel="", ylabel="", xticks=(), yticks=()):
    """Axes with origin (x0, y0) bottom-left and (x1, y1) top-right; ticks are (pixel, label)."""
    out = [line(x0, y0, x1 + 10, y0, "ink", 1.5), line(x0, y0, x0, y1 - 10, "ink", 1.5)]
    out += [text((x0 + x1) / 2, y0 + 34, xlabel, 12, cls="mu"), text(x0 - 46, (y0 + y1) / 2, ylabel, 12, cls="mu",
            transform=f"rotate(-90 {x0 - 46} {(y0 + y1) / 2})")]
    out += [text(x, y0 + 15, s, 11, cls="mu") for x, s in xticks]
    out += [text(x0 - 8, y, s, 11, "end", cls="mu") for y, s in yticks]
    return "".join(out)
