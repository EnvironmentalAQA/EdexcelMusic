"""Text markup -> HTML (site), reportlab paragraph markup (PDF) and plain text (search).

Maths sits in $...$ (inline) or $$...$$ (display) and is written in the LaTeX subset KaTeX and matplotlib mathtext
both accept.  On the site it becomes \\( \\) / \\[ \\] for KaTeX auto-render; in PDFs each snippet is rendered to a
PNG by gen/mathtex.py and placed inline.  Outside maths the source may use <b>, <i>, <br> and &entities;.
"""
import re, html as _html
from . import mathtex

_TOK = re.compile(r"(\$\$.+?\$\$|\$.+?\$)", re.S)


def _spans(s):
    for tok in _TOK.split(s or ""):
        if not tok:
            continue
        if tok.startswith("$$"):
            yield True, True, tok[2:-2].strip()
        elif tok.startswith("$") and tok.endswith("$") and len(tok) > 1:
            yield True, False, tok[1:-1].strip()
        else:
            yield False, False, tok


def html(s):
    out = []
    for is_math, disp, c in _spans(s):
        if is_math:
            c = c.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            out.append(f'<span class="mjx-d">\\[{c}\\]</span>' if disp else f"\\({c}\\)")
        else:
            out.append(c)
    return "".join(out)


SYM_CHARS = "☐✓♭♯♮‑"


def pdf(s, size=11.0):
    out = []
    for is_math, disp, c in _spans(s):
        if is_math:
            if re.fullmatch(r"\^\{?(-?\d)\}?", c):
                out.append(f"<super>{c.strip('^{}')}</super>")
                continue
            png, w, h, d = mathtex.render_math(c, size=size + (1 if disp else 0))
            img = f'<img src="{png}" width="{w:.2f}" height="{h:.2f}" valign="{-d:.2f}"/>'
            out.append(f"<br/>{img}<br/>" if disp else img)
        else:
            out.append(c.replace("<br>", "<br/>"))
    s = "".join(out)
    s = re.sub(f"([{SYM_CHARS}])", r'<font name="Sym">\1</font>', s)
    return s


_CMD = {"\\times": "×", "\\div": "÷", "\\pi": "π", "\\theta": "θ", "\\alpha": "α", "\\beta": "β", "\\mu": "μ", "\\sigma": "σ", "\\rho": "ρ",
        "\\lambda": "λ", "\\leq": "≤", "\\geq": "≥", "\\neq": "≠", "\\infty": "∞", "\\int": "∫", "\\sum": "Σ", "\\sqrt": "√", "\\pm": "±",
        "\\approx": "≈", "\\in": "∈", "\\mathbb{R}": "ℝ", "\\cdot": "·", "\\to": "→", "\\Rightarrow": "⇒", "\\phi": "φ", "\\delta": "δ", "\\omega": "ω"}


def plain(s):
    """Markup -> readable plain text (search index, titles)."""
    out = []
    for is_math, disp, c in _spans(s or ""):
        if is_math:
            for k, v in _CMD.items():
                c = c.replace(k, v)
            c = re.sub(r"\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", c)
            c = re.sub(r"\\(mathrm|mathbf|text|left|right|,|;|!|quad|dfrac|frac|binom|operatorname)", " ", c)
            c = re.sub(r"\\([a-zA-Z]+)", r"\1", c)
            c = c.replace("{", "").replace("}", "").replace("^", "^")
            out.append(c)
        else:
            out.append(c)
    s = re.sub(r"<[^>]+>", " ", "".join(out))
    return re.sub(r"\s+", " ", _html.unescape(s)).strip()


def check(s):
    """Raise if a maths snippet cannot be rendered for the PDFs."""
    for is_math, disp, c in _spans(s or ""):
        if is_math and not re.fullmatch(r"\^\{?(-?\d)\}?", c):
            mathtex.check_math("$" + c + "$")
