"""Measure how the cheat sheet lays out on A4, exactly as the player's PDF export does.

The player (assets/player.html, drawSheet) draws the sheet in two columns and picks the
largest font size, 14 pt down to 6 pt, at which it fits the page limit. This module repeats
that layout with the same font metrics (pdf_metrics.json, taken from jsPDF 2.5.1) so
build.py can refuse a sheet that would not fit before it is published.

If you change drawSheet in the player, change layout() here to match.
"""
import json, math, re
from pathlib import Path

_M = json.loads((Path(__file__).resolve().parent / "pdf_metrics.json").read_text(encoding="utf-8"))
_W = {False: dict(zip(_M["chars"], _M["normal"])), True: dict(zip(_M["chars"], _M["bold"]))}
_K = {False: _M["kern"]["normal"], True: _M["kern"]["bold"]}
_SW = dict(zip(_M["sym"]["chars"], _M["sym"]["w"]))  # embedded symbol font (DejaVu Sans subset)
_SF = 72 / 25.4  # jsPDF points per mm

SIZES = [14 - i * 0.25 for i in range(33)]  # 14 .. 6
MIN_OK = 6.5  # build.py requires a fit at this size or larger, leaving the player a margin

PDFMAP = {'∞': 'inf','θ': 'theta','α': 'alpha','β': 'beta','γ': 'gamma','δ': 'delta','λ': 'lambda','σ': 'sigma','ρ': 'rho','ε': 'epsilon','φ': 'phi','ω': 'omega','Σ': 'Sum','′':"'",'″':"''",'⁴': '^4','⁵': '^5','⁶': '^6','⁷': '^7','⁸': '^8','⁹': '^9','⁰': '^0','⁻': '^-','₅': '5','₆': '6','₇': '7','₈': '8','₉': '9','∫': 'integral','∂': 'd','∈': 'in','≡': '=','∝': 'prop. to','⇒': '=>','⇔': '<=>','↔': '<->','→': '->', '←': '<-', '↑': 'up', '↓': 'down', '−': '-', '–': '-', '—': '-', '≥': '>=', '≤': '<=', '≈': '~', '≠': '!=',
          '✓': 'ok', '✗': 'x', '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', 'ⁿ': '^n', '√': 'sqrt', '∑': 'sum', 'Δ': 'delta',
          'π': 'pi', 'µ': 'u', 'μ': 'u', ' ': ' '}
WIN = '€‚ƒ„…†‡ˆ‰Š‹ŒŽ‘’“”•˜™š›œžŸ–—'


def is_sym(c):
    return c > '\xff' and c not in WIN and c in _SW


def clean(s):
    return re.sub(r'[^\x00-\xff]', lambda m: m.group(0) if (m.group(0) in WIN or m.group(0) in _SW) else PDFMAP.get(m.group(0), '?'), str(s or ''))


def plain(s):
    s = re.sub(r'\*\*([^*]+)\*\*', r'\1', str(s or ''))
    s = re.sub(r'`([^`]+)`', r'\1', s)
    s = re.sub(r'(^|[\s(])\*([^*\s][^*]*)\*', r'\1\2', s)
    return clean(s)


def _runs(text):
    out = []
    for c in text:
        sy = is_sym(c)
        if out and out[-1][1] == sy:
            out[-1][0] += c
        else:
            out.append([c, sy])
    return out


def width(text, pt, bold=False, courier=False):
    # Same split as the player: symbols come from the embedded font, everything else from Helvetica/Courier.
    w, k, u = _W[bold], _K[bold], 0.0
    for run, sy in _runs(text):
        if sy:
            u += sum(_SW[c] for c in run)
        elif courier:
            u += len(run) * _M["courier"]
        else:
            u += sum(w.get(c, 556) for c in run) + sum(k.get(run[i:i + 2], 0) for i in range(len(run) - 1))
    return u / 1000 * pt / _SF


def blocks(src):
    if not src:
        return []
    if isinstance(src, list):
        src = "\n\n".join(src)
    out = []
    parts = []
    for c in re.split(r'\n{2,}', str(src).replace('\r', '')):
        if parts and parts[-1].startswith('```') and len(re.findall(r'^```', parts[-1], re.M)) % 2:
            parts[-1] += '\n\n' + c  # a code fence may contain blank lines
        else:
            parts.append(c)
    for b in parts:
        L = b.split('\n')
        if not b.strip():
            continue
        if b.startswith('```'):
            out.append(('pre', re.sub(r'\n?```$', '', re.sub(r'^```\w*\n?', '', b))))
        elif all(re.match(r'^\s*[-*] ', l) for l in L):
            out.append(('ul', [re.sub(r'^\s*[-*] ', '', l) for l in L]))
        elif all(re.match(r'^\s*\d+[.)] ', l) for l in L):
            out.append(('ol', [re.sub(r'^\s*\d+[.)] ', '', l) for l in L]))
        elif len(L) > 1 and all(l.strip().startswith('|') for l in L):
            rows = [l for l in L if not re.match(r'^\s*\|[\s:|-]+\|\s*$', l)]
            out.append(('table', [[c.strip() for c in re.sub(r'^\||\|$', '', l.strip()).split('|')] for l in rows]))
        elif all(l.startswith('>') for l in L):
            out.append(('quote', ' '.join(re.sub(r'^>\s?', '', l) for l in L)))
        elif all(re.match(r'^\s*\$\$.+\$\$\s*$', l) for l in L):
            out.append(('p', [l.strip()[2:-2].strip() for l in L]))  # formula lines print as plain lines, like the player's PDF
        else:
            out.append(('p', L))
    return out


def layout(sections, pt):
    """Lay the sections out at pt and return the number of pages used."""
    M, GAP, COLS, H = 10, 6, 2, 297
    BOT, CW = H - 11, (210 - 2 * M - GAP) / COLS
    dense = pt < 7.5
    G = 0.55 if dense else 1
    lh = lambda p: p * 0.3528 * (1.18 if dense else 1.28)
    st = {"col": 0, "top": M + 10, "y": M + 10, "pages": 1}

    def brk():
        st["col"] += 1
        if st["col"] >= COLS:
            st["pages"] += 1
            st["col"] = 0
            st["top"] = M
        st["y"] = st["top"]

    def need(h):
        if st["y"] + h > BOT and st["y"] > st["top"] + 0.01:
            brk()

    def chop(word, w, p, bold=False, courier=False):
        out, cur = [], ''
        for ch in word:
            if cur and width(cur + ch, p, bold, courier) > w:
                out.append(cur)
                cur = ''
            cur += ch
        if cur:
            out.append(cur)
        return out

    def wrap(text, w, p, bold_all=False):
        runs = []
        for part in re.split(r'(\*\*[^*]+\*\*)', str(text)):
            if not part:
                continue
            b = bold_all or part.startswith('**')
            for wd in re.split(r'(\s+)', plain(part)):
                if wd:
                    runs.append([' ' if re.fullmatch(r'\s+', wd) else wd, b, 0.0])
        lines, cw = [[]], 0.0
        for r in runs:
            r[2] = width(r[0], p, r[1])
            if r[0] == ' ':
                if cw == 0:
                    continue
                lines[-1].append(r)
                cw += r[2]
                continue
            parts = [[x, r[1], width(x, p, r[1])] for x in chop(r[0], w, p, r[1])] if r[2] > w else [r]
            for q in parts:
                if cw + q[2] > w and cw > 0:
                    L = lines[-1]
                    while L and L[-1][0] == ' ':
                        cw -= L.pop()[2]
                    lines.append([])
                    cw = 0.0
                lines[-1].append(q)
                cw += q[2]
        return lines

    def para(text, dx, p):
        for _ in wrap(text, CW - dx, p):
            need(lh(p))
            st["y"] += lh(p)

    def table(rows):
        p, pad = pt - 0.6, 1.1
        n = max(len(r) for r in rows)
        nat = [max(width(plain(r[c] if c < len(r) else ''), p, ri == 0) for ri, r in enumerate(rows)) + 2 * pad + 0.5 for c in range(n)]
        cap = [min(v, CW * 0.55) for v in nat]
        total = sum(cap)
        ws = [v + (CW - total) if i == 0 else v for i, v in enumerate(cap)] if total <= CW else [v * CW / total for v in cap]
        max_lines = max(1, math.floor((BOT - M - 2 * pad) / lh(p)))

        def row(r, ri):
            cl = [wrap(r[c] if c < len(r) else '', w - 2 * pad, p, ri == 0)[:max_lines] for c, w in enumerate(ws)]
            hgt = max(len(l) for l in cl) * lh(p) + 2 * pad
            moved = st["y"] + hgt > BOT and st["y"] > st["top"] + 0.01
            need(hgt)
            if moved and ri > 0:
                row(rows[0], 0)
            st["y"] += hgt

        need(lh(p) * 2 + 4 * pad)
        for ri, r in enumerate(rows):
            row(r, ri)

    for s in sections:
        need(lh(pt + 1.6) + 1.6 + lh(pt) * 2)
        st["y"] += lh(pt + 1.6) + 0.4 + 1.3
        for kind, b in blocks(s["body"]):
            if kind == 'p':
                for l in b:
                    para(l, 0, pt)
                st["y"] += 0.9 * G
            elif kind in ('ul', 'ol'):
                ind = 3 if kind == 'ul' else width(f"{len(b)}.", pt) + 1.4
                for it in b:
                    need(lh(pt))
                    para(it, ind, pt)
                    st["y"] += 0.2 * G
                st["y"] += 0.8 * G
            elif kind == 'quote':
                para(b, 2, pt)
                st["y"] += 0.9 * G
            elif kind == 'pre':
                p = pt - 0.5
                for raw in clean(b).split('\n'):
                    for _ in (chop(raw, CW - 2, p, courier=True) if raw else ['']):
                        need(lh(p))
                        st["y"] += lh(p)
                st["y"] += 0.9 * G
            elif kind == 'table':
                table(b)
                st["y"] += 1.6 * G
        st["y"] += 2.2 * G
    # Share of the allowed columns that is filled: whole columns before the last, plus the last one's height.
    cols_before = (st["pages"] - 1) * COLS + st["col"]
    st["fill_cols"] = cols_before + (st["y"] - st["top"]) / (BOT - st["top"])
    return st["pages"], st["fill_cols"]


def sections_for(course, pages):
    return [{"title": s.get("title", ""), "body": (s.get("short") if pages == 1 and s.get("short") else s.get("body", ""))}
            for s in course.get("sheet", [])]


def fit(course, pages):
    """Largest size at which the sheet fits in `pages` A4 pages (or None), the pages used, and the share of them filled."""
    secs = sections_for(course, pages)
    for pt in SIZES:
        used, cols = layout(secs, pt)
        if used <= pages:
            return pt, used, cols / (2 * pages)
    used, cols = layout(secs, SIZES[-1])
    return None, used, cols / (2 * pages)


def section_sizes(course, pages):
    """Rough share of the sheet each section takes, largest first, to say what to shorten."""
    secs = sections_for(course, pages)
    sizes = [(len(plain(s["body"])), s["title"]) for s in secs]
    return sorted(sizes, reverse=True)
