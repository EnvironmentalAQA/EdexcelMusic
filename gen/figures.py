"""Render graphs once and cache them by content hash: matplotlib -> SVG (site) and PNG (PDF),
drawn black-on-white on graph paper like an AQA paper.  Files: site/fig/<hash>.svg, build/fig/<hash>.png."""
import hashlib, json, os, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator

from .model import C
from . import markup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "site", "fig")
PNG_DIR = os.path.join(ROOT, "build", "fig")
plt.rcParams.update({"font.family": "Arial", "font.size": 10, "axes.linewidth": 0.9, "svg.fonttype": "path", "mathtext.default": "regular"})


def _key(obj):
    return hashlib.md5(json.dumps(obj.__dict__, sort_keys=True, default=str).encode()).hexdigest()[:14]


def _paths(k):
    os.makedirs(SVG_DIR, exist_ok=True)
    os.makedirs(PNG_DIR, exist_ok=True)
    return os.path.join(SVG_DIR, k + ".svg"), os.path.join(PNG_DIR, k + ".png")


def _mt(s):
    """Labels use the site's $...$ maths, which matplotlib mathtext reads directly."""
    return re.sub(r"<[^>]+>", "", s or "")


def _graph_paper(ax):
    ax.xaxis.set_minor_locator(AutoMinorLocator(5))
    ax.yaxis.set_minor_locator(AutoMinorLocator(5))
    ax.grid(which="major", color="#9a9a9a", linewidth=0.6)
    ax.grid(which="minor", color="#d4d4d4", linewidth=0.35)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def chart(c: C):
    k = "c" + _key(c)
    svgp, pngp = _paths(k)
    if os.path.exists(svgp) and os.path.exists(pngp):
        return k + ".svg", pngp
    fig, ax = plt.subplots(figsize=c.size)
    _graph_paper(ax)
    marks = ["x", "o", "s", "^"]
    if c.style == "bars":
        labels = [str(p[0]) for p in next(iter(c.series.values()))]
        n = len(c.series)
        w = 0.7 / n
        for i, (lab, pts) in enumerate(c.series.items()):
            xs = [j + (i - (n - 1) / 2) * w for j in range(len(pts))]
            ys = [p[1] for p in pts]
            errs = [p[2] if len(p) > 2 else 0 for p in pts]
            ax.bar(xs, ys, width=w, color=["white", "#bdbdbd", "#6f6f6f"][i % 3], edgecolor="black", hatch=["", "", "///"][i % 3], label=_mt(lab),
                   yerr=errs if any(errs) else None, capsize=4, error_kw={"elinewidth": 0.9})
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels([_mt(l) for l in labels])
        ax.grid(which="both", axis="x", visible=False)
        ax.xaxis.set_minor_locator(plt.NullLocator())
    elif c.style != "blank":
        for i, (lab, pts) in enumerate(c.series.items()):
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            errs = [p[2] if len(p) > 2 else 0 for p in pts]
            if c.style == "points":
                ax.plot(xs, ys, linestyle="none", marker=marks[i % 4], color="black", markersize=6, markerfacecolor="white" if i else "black", label=_mt(lab))
            elif c.style == "curve" and len(xs) > 3:
                import numpy as np
                from scipy.interpolate import PchipInterpolator
                xx = np.linspace(min(xs), max(xs), 240)
                ax.plot(xx, PchipInterpolator(xs, ys)(xx), color="black", linewidth=1.4, linestyle=["-", "--", ":", "-."][i % 4], label=_mt(lab))
            else:
                ax.plot(xs, ys, color="black", linewidth=1.3, marker=marks[i % 4] if len(xs) < 15 else None, markersize=5,
                        markerfacecolor="white" if i % 2 else "black", linestyle=["-", "--", ":", "-."][i % 4], label=_mt(lab))
            if any(errs):
                ax.errorbar(xs, ys, yerr=errs, fmt="none", ecolor="black", elinewidth=0.9, capsize=4)
    if c.logy:
        ax.set_yscale("log")
    if c.xlim:
        ax.set_xlim(*c.xlim)
    if c.ylim:
        ax.set_ylim(*c.ylim)
    ax.set_xlabel(_mt(c.x_label))
    ax.set_ylabel(_mt(c.y_label))
    if len(c.series) > 1 and c.style != "blank":
        ax.legend(frameon=True, fancybox=False, edgecolor="black", fontsize=9)
    fig.savefig(svgp, format="svg", bbox_inches="tight", facecolor="white")
    fig.savefig(pngp, format="png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return k + ".svg", pngp


def render(f):
    if type(f).__name__ == "S":
        svg, png, fw, fh = staff(f)
        return {"svg": svg, "png": png, "w": int(fw * 96), "h": int(fh * 96)}
    svg, png = chart(f)
    return {"svg": svg, "png": png, "w": int(f.size[0] * 96), "h": int(f.size[1] * 96)}


# ----------------------------------------------------------------------------- staff notation
from .model import S
from matplotlib.patches import Ellipse, Rectangle
from matplotlib.font_manager import FontProperties

_SYM = FontProperties(fname=r"C:\Windows\Fonts\seguisym.ttf")
_STEP = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
_BEATS = {"w": 4.0, "h": 2.0, "q": 1.0, "e": 0.5, "s": 0.25}
_SHARPS = [38, 35, 39, 36, 33, 37, 34]
_FLATS = [34, 37, 33, 36, 32, 35, 31]
UNIT = 0.11          # inches per staff space


def parse_notes(src):
    """[(kind, pitch_idx|None, accidental, dur, dots)] and '|' markers."""
    out = []
    for tok in src.split():
        if tok == "|":
            out.append("|")
            continue
        p, d = tok.split("/")
        dots = d.count(".")
        d = d.strip(".")
        if p == "r":
            out.append(("rest", None, "", d, dots))
            continue
        m = re.fullmatch(r"([A-G])(#|b|n)?(\d)", p)
        out.append(("note", int(m.group(3)) * 7 + _STEP[m.group(1)], m.group(2) or "", d, dots))
    return out


def beats(tok):
    return _BEATS[tok[3]] * (1.5 if tok[4] == 1 else 1.75 if tok[4] == 2 else 1)


def bars_of(src):
    bars, cur = [], []
    for t in parse_notes(src):
        if t == "|":
            bars.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        bars.append(cur)
    return bars


def staff(f: S):
    k = "s" + _key(f)
    svgp, pngp = _paths(k)
    bars = bars_of(f.notes)
    num, den = (int(x) for x in f.time.split("/"))
    bar_beats = num * 4 / den
    base = 30 if f.clef == "treble" else 18          # pitch index of the bottom line (E4 / G2)
    xs = 4.2 + 1.0 * abs(f.key) + 2.0
    layout = []
    for bi, bar in enumerate(bars):
        bno = f.bar1 + bi
        x0 = xs
        if bno in f.blank:
            xs += 3.4 * bar_beats + 1.0
            layout.append((bno, x0, xs, []))
            continue
        x = xs + 1.2
        pos = []
        for t in bar:
            x += 1.1 if t[2] else 0
            pos.append((x, t))
            x += 1.8 + 2.4 * beats(t)
        xs = x + 0.2
        layout.append((bno, x0, xs, pos))
    W = xs + 0.3
    lo = min([-3.0] + [(t[1] - base) / 2 - 3.6 for _b, _a, _c, ps in layout for _x, t in ps if t[0] == "note"])
    hi = max([7.5] + [(t[1] - base) / 2 + 4.0 for _b, _a, _c, ps in layout for _x, t in ps if t[0] == "note"])
    fw, fh = W * UNIT, (hi - lo) * UNIT
    fig = plt.figure(figsize=(fw, fh))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(lo, hi)
    ax.axis("off")
    pt = 72 * UNIT                                         # points per staff space
    lw = 0.9
    for y in range(5):
        ax.plot([0.2, W - 0.1], [y, y], color="black", linewidth=0.7)
    ax.plot([0.2, 0.2], [0, 4], color="black", linewidth=lw)
    if f.clef == "treble":
        ax.text(0.5, -1.55, "\U0001D11E", fontproperties=_SYM, fontsize=pt * 6.2, va="baseline", ha="left")
    else:
        ax.text(0.5, 0.95, "\U0001D122", fontproperties=_SYM, fontsize=pt * 3.6, va="baseline", ha="left")
    kx = 4.0
    for i in range(abs(f.key)):
        idx = (_SHARPS if f.key > 0 else _FLATS)[i] - (30 - base)
        ax.text(kx + i * 1.0, (idx - base) / 2, "♯" if f.key > 0 else "♭", fontproperties=_SYM, fontsize=pt * 2.4, va="center", ha="center")
    tx = 4.2 + 1.0 * abs(f.key) + 0.8
    for y, s_ in ((3, num), (1, den)):
        ax.text(tx, y, str(s_), fontsize=pt * 2.0, fontweight="bold", va="center", ha="center", family="DejaVu Serif")
    for bno, x0, x1, pos in layout:
        ax.plot([x1, x1], [0, 4], color="black", linewidth=lw if bno != layout[-1][0] else 2.2)
        ax.text(x0 + 0.2, 4.9, str(bno), fontsize=pt * 0.95, style="italic", va="bottom", ha="left")
        for x, t in pos:
            kind, idx, acc, d, dots = t
            if kind == "rest":
                if d == "w":
                    ax.add_patch(Rectangle((x - 0.55, 2.5), 1.1, 0.5, color="black"))
                elif d == "h":
                    ax.add_patch(Rectangle((x - 0.55, 2.0), 1.1, 0.5, color="black"))
                else:
                    g = {"q": "\U0001D13D", "e": "\U0001D13E", "s": "\U0001D13F"}[d]
                    ax.text(x, 2.0, g, fontproperties=_SYM, fontsize=pt * 4.6, va="center", ha="center")
                if dots:
                    ax.add_patch(Ellipse((x + 1.0, 2.5), 0.32, 0.32, color="black"))
                continue
            y = (idx - base) / 2
            if acc:
                ax.text(x - 1.3, y, {"#": "♯", "b": "♭", "n": "♮"}[acc], fontproperties=_SYM, fontsize=pt * 2.4, va="center", ha="center")
            for lv in range(base - 2, idx - 1, -2):
                ax.plot([x - 1.0, x + 1.0], [(lv - base) / 2] * 2, color="black", linewidth=0.7)
            for lv in range(base + 10, idx + 1, 2):
                ax.plot([x - 1.0, x + 1.0], [(lv - base) / 2] * 2, color="black", linewidth=0.7)
            filled = d in ("q", "e", "s")
            ax.add_patch(Ellipse((x, y), 1.35, 0.92, angle=22, facecolor="black" if filled else "white", edgecolor="black", linewidth=1.3))
            if d != "w":
                up = y < 2
                sx = x + 0.6 if up else x - 0.6
                sy = y + (3.4 if up else -3.4)
                ax.plot([sx, sx], [y + (0.1 if up else -0.1), sy], color="black", linewidth=lw)
                for fi in range({"e": 1, "s": 2}.get(d, 0)):
                    fy = sy - (0.8 * fi if up else -0.8 * fi)
                    sg = -1 if up else 1
                    ax.plot([sx, sx + 0.35, sx + 0.95, sx + 0.8], [fy, fy + sg * 0.7, fy + sg * 1.5, fy + sg * 2.2], color="black", linewidth=1.3)
            for di in range(dots):
                dy = y + 0.5 if (idx - base) % 2 == 0 else y
                ax.add_patch(Ellipse((x + 1.0 + 0.5 * di, dy), 0.32, 0.32, color="black"))
    fig.savefig(svgp, format="svg", facecolor="white")
    fig.savefig(pngp, format="png", dpi=260, facecolor="white")
    plt.close(fig)
    return k + ".svg", pngp, fw, fh
