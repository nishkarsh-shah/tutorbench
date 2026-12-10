#!/usr/bin/env python3
"""Check a Tutorbench course file and build the single-page tutor.

    python3 build.py course.json tutor.html

Standard library only. Exits with status 1 and a list of problems if the
course is not safe to publish; warnings are printed but do not stop the build.
"""
import json, re, sys, html, sqlite3
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder clean
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sheetfit

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "player.html"
ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,60}$")
TYPES = {"mcq", "num", "short", "table", "entries", "order", "match", "code", "sql", "written", "card"}
PRIORITIES = {"certain", "likely", "nice"}
MODES = {"exam", "learn"}
PACKAGES = {"numpy", "pandas", "scipy", "scikit-learn", "sympy", "statsmodels"}  # loadable in the student's browser
CHECKS = {"code", "key", "source", "self"}
COMPUTED = {"num", "table", "entries", "code", "sql"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
UNITS = {"page", "slide", "question", "image", "section"}  # how a source is cited: by page, slide, question number, image number or heading
SPAN = re.compile(r"^\s*(\d+)\s*(?:[-–—]\s*(\d+))?\s*$")


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check(course):
    errs, warns = [], []
    E, W = errs.append, warns.append
    dataset_checks(course, E, W)
    for k in ("id", "title", "topics"):
        if not course.get(k):
            E(f"course is missing '{k}'")
    if course.get("id") and not ID.match(course["id"]):
        E("course id must be lowercase letters, digits and hyphens")
    if course.get("mode", "exam") not in MODES:
        E("mode must be 'exam' or 'learn'")
    if course.get("testDate") and not DATE.match(course["testDate"]):
        E("testDate must look like 2026-12-03")
    for d in course.get("busyDays", []):
        if not DATE.match(d):
            E(f"busyDays entry '{d}' must look like 2026-11-27")
    seen = set()
    for t in course.get("topics", []):
        tid = t.get("id", "?")
        if not ID.match(str(tid)):
            E(f"topic id '{tid}' must be lowercase letters, digits and hyphens")
        if tid in seen:
            E(f"duplicate id '{tid}'")
        seen.add(tid)
        if not t.get("title"):
            E(f"topic {tid}: missing title")
        if t.get("group") is not None and not isinstance(t["group"], str):
            E(f"topic {tid}: group must be text")
        if course.get("mode", "exam") == "exam" and t.get("priority") not in PRIORITIES:
            E(f"topic {tid}: priority must be one of {sorted(PRIORITIES)}")
        for layer in ("bridge", "rule", "example"):
            if not t.get(layer) and not t.get("brief"):
                W(f"topic {tid}: no '{layer}' layer")
        qs = t.get("questions", [])
        if not qs:
            W(f"topic {tid}: no practice questions")
        for q in qs:
            check_q(q, tid, seen, E, W)
    visual_checks(course, E, W)
    readability_checks(course, W)
    refresher_checks(course, E, W)
    source_checks(course, E, W)
    if course.get("sheetPages") not in (None, 1, 2):
        E("sheetPages must be 1 or 2")
    if course.get("paper") not in (None, "letter", "a4"):
        E("paper must be 'letter' or 'a4'")
    sheet = course.get("sheet", [])
    for s in sheet:
        if not s.get("title") or not s.get("body"):
            E("every sheet section needs a title and a body")
        if s.get("short") is not None and not isinstance(s["short"], str):
            E(f"sheet section '{s.get('title')}': short must be text")
        if "onePage" in s:
            E(f"sheet section '{s.get('title')}': every section is always on the sheet, so remove onePage and give it a 'short' version instead")
    bad = sorted({c for s in sheet for f in ("title", "body", "short") for c in str(s.get(f) or "")
                  if c > "\xff" and sheetfit.clean(c) == "?"})
    if bad:
        W("these characters print as '?' on the PDF cheat sheet: " + " ".join(bad) +
          ". Rewrite them with characters that print (see 'Cheat sheet' in references/course-format.md), e.g. e^x instead of eˣ.")
    if not sheet:
        W("no cheat sheet")
    elif not errs:
        sheet_fit(course, E, W)
    return errs, warns


def refresher_checks(course, E, W):
    """refresher: true adds a check-in. Each lesson topic needs check-in questions the player can grade on the spot."""
    on = course.get("refresher", False)
    if not isinstance(on, bool):
        return E("refresher must be true or false")
    flagged = [(t, q) for t in course.get("topics", []) for q in t.get("questions", []) if q.get("checkin")]
    if not on:
        if flagged:
            W("some questions have 'checkin' but refresher is not true, so the player ignores them")
        return
    for t, q in flagged:
        if q.get("checkin") is not True:
            E(f"question {q.get('id')} ({t.get('id')}): checkin must be true")
        if q.get("type") in ("written", "card"):
            E(f"question {q.get('id')} ({t.get('id')}): check-in questions must be graded by the player, so not {q.get('type')}")
    for t in course.get("topics", []):
        qs = t.get("questions", [])
        if not qs or (t.get("brief") and not t.get("rule")):
            continue  # instructor review and mock problems are always practised, never skipped
        ci = [q for q in qs if q.get("checkin")]
        if len(ci) < 2:
            E(f"topic {t.get('id')}: refresher courses need at least 2 questions with \"checkin\": true in every lesson topic (found {len(ci)})")
        elif all(q.get("type") == "mcq" for q in ci) and any(q.get("type") not in ("mcq", "written", "card") for q in qs):
            W(f"topic {t.get('id')}: every check-in question is multiple choice, so a lucky guess can skip the topic. Flag one of its other questions as a check-in too")


def source_checks(course, E, W):
    """Every question in a course built from materials says where it comes from: a ref to a source
    (page, slide, question, image or section that exists) or a 'beyond' note saying it goes past them."""
    srcs = course.get("sources") or []
    if not isinstance(srcs, list):
        return E("sources must be a list")
    cited, ids = {}, set()
    for s in srcs:
        name = s.get("name") if isinstance(s, dict) else None
        if not name:
            E("every source needs a name")
            continue
        if "unit" not in s:
            continue
        sid, unit = s.get("id"), s.get("unit")
        where = f"source '{name}'"
        if not isinstance(sid, str) or not ID.match(sid):
            E(f"{where}: needs an id (lowercase letters, digits and hyphens) so questions can cite it")
        elif sid in ids:
            E(f"{where}: duplicate source id '{sid}'")
        ids.add(sid)
        if unit not in UNITS:
            E(f"{where}: unit must be one of {sorted(UNITS)}")
            continue
        if unit == "section":
            secs = s.get("sections")
            if not isinstance(secs, list) or not secs or not all(isinstance(x, str) and x.strip() for x in secs):
                E(f"{where}: unit 'section' needs 'sections', the list of headings it has")
                continue
            if len({x.strip().lower() for x in secs}) != len(secs):
                E(f"{where}: section names must be different from each other")
        else:
            first, last = s.get("first", 1), s.get("last")
            if not isinstance(first, int) or not isinstance(last, int) or isinstance(first, bool) or isinstance(last, bool) or first < 0 or last < first:
                E(f"{where}: unit '{unit}' needs 'last' (and 'first' if it doesn't start at 1), whole numbers with first <= last")
                continue
        if isinstance(sid, str):
            cited[sid] = s
    if srcs and not cited and not any(isinstance(s, dict) and "unit" in s for s in srcs):
        W("sources have no 'unit', so questions can't show where they come from. Give each source an id, a unit and its range "
          "(see 'Sources and references' in references/course-format.md), then a 'ref' on every question")
    qs = [(t, q) for t in course.get("topics", []) for q in t.get("questions", [])]
    beyond = sum(where_from(q, f"question {q.get('id', '?')} ({t.get('id', '?')})", cited, E, W) == "beyond" for t, q in qs)
    for t in course.get("topics", []):
        if isinstance(t.get("visual"), dict):
            where_from(t["visual"], f"topic {t.get('id', '?')}: visual", cited, E, W)
    if cited and qs and beyond > len(qs) / 3:
        W(f"{beyond} of {len(qs)} questions go beyond the materials. Base more of them on what the student shared, "
          "or check that the sources list is complete")
    return beyond if cited else None


def where_from(item, where, cited, E, W):
    """Check one question's or visual's 'ref' or 'beyond'. Returns 'beyond' when it goes past the materials."""
    ref, by = item.get("ref"), item.get("beyond")
    if by is not None and (not isinstance(by, str) or not by.strip()):
        E(f"{where}: beyond must be a short note, such as \"standard Calc 1: your files don't cover related rates\"")
        return
    if not cited:
        if ref is not None or by is not None:
            E(f"{where}: has 'ref' or 'beyond', but no source has a unit, so there is nothing to cite. Add id, unit and range to the sources")
        return
    if ref is None and by is None:
        E(f"{where}: say where this comes from: 'ref' to the page, slide, question, image or section it uses, "
          "or 'beyond' if your materials don't cover it")
        return
    if ref is not None and by is not None:
        E(f"{where}: use 'ref' or 'beyond', not both")
        return
    if by is not None:
        if len(by) > 140:
            W(f"{where}: keep 'beyond' short (one line)")
        return "beyond"
    refs = ref if isinstance(ref, list) else [ref]
    if not refs:
        E(f"{where}: ref is empty")
    for r in refs:
        if not isinstance(r, dict) or "src" not in r or "at" not in r:
            E(f"{where}: each ref needs 'src' (a source id) and 'at' (where in it)")
            continue
        if r.get("note") is not None and not isinstance(r["note"], str):
            E(f"{where}: a ref's note must be text")
        s = cited.get(r["src"])
        if not s:
            E(f"{where}: ref cites '{r['src']}', which is not a source id with a unit")
            continue
        at = r["at"]
        if s["unit"] == "section":
            names = {x.strip().lower() for x in s["sections"]}
            if not isinstance(at, str) or at.strip().lower() not in names:
                E(f"{where}: '{at}' is not one of the sections listed for '{s['name']}'")
            continue
        m = SPAN.match(str(at)) if isinstance(at, (int, str)) and not isinstance(at, bool) else None
        if not m:
            E(f"{where}: 'at' for '{s['name']}' must be a {s['unit']} number or a range like 8-10")
            continue
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        lo, hi = s.get("first", 1), s["last"]
        if b < a:
            E(f"{where}: range {at} runs backwards")
        elif a < lo or b > hi:
            E(f"{where}: {s['unit']}{'s' if b > a else ''} {a}{f'-{b}' if b > a else ''} {'are' if b > a else 'is'} outside '{s['name']}', which runs from {lo} to {hi}")


VKINDS = {"plot", "steps", "timeline"}
MARKS = {"point", "circle", "vline", "hline"}


def visual_checks(course, E, W):
    """Visuals are rare and data-only: the player draws them, so check every field it reads."""
    tops = course.get("topics", [])
    vis = [(t, t["visual"]) for t in tops if t.get("visual") is not None]
    for t, v in vis:
        where = f"topic {t.get('id', '?')}: visual"
        if not isinstance(v, dict):
            E(f"{where} must be an object")
            continue
        kind, alt = v.get("kind"), v.get("alt")
        if kind not in VKINDS:
            E(f"{where}: kind must be one of {sorted(VKINDS)}")
            continue
        if not isinstance(alt, str) or not alt.strip():
            E(f"{where}: needs 'alt', one or two sentences saying what it shows and what to notice")
        elif len(alt) > 300:
            W(f"{where}: keep 'alt' to one or two sentences")
        layer = v.get("layer", "rule")
        if layer not in ("rule", "example") or not t.get(layer):
            E(f"{where}: layer must be 'rule' or 'example', and the topic needs that layer")
        short = lambda x, n: isinstance(x, str) and x.strip() and len(x) <= n
        if kind == "steps":
            items = v.get("items")
            if not isinstance(items, list) or not 2 <= len(items) <= 8 or not all(short(x, 90) for x in items):
                E(f"{where}: steps needs 'items', 2 to 8 short lines (90 characters at most)")
            if v.get("loop") not in (None, True, False):
                E(f"{where}: loop must be true or false")
        elif kind == "timeline":
            ev = v.get("events")
            if not isinstance(ev, list) or not 2 <= len(ev) <= 10 or not all(
                    isinstance(e, dict) and short(e.get("when"), 24) and short(e.get("what"), 110) for e in ev):
                E(f"{where}: timeline needs 'events', 2 to 10 of {{when, what}} (when: 24 characters at most, what: 110)")
        else:
            axes = {}
            for a in ("x", "y"):
                ax = v.get(a)
                if not isinstance(ax, dict) or not is_num(ax.get("min")) or not is_num(ax.get("max")) or ax["min"] >= ax["max"]:
                    E(f"{where}: '{a}' needs numbers 'min' and 'max', with min below max")
                    continue
                if ax.get("label") is not None and not short(ax["label"], 30):
                    E(f"{where}: the {a} label must be short text (30 characters at most)")
                if ax.get("step") is not None and (not is_num(ax["step"]) or ax["step"] <= 0 or (ax["max"] - ax["min"]) / ax["step"] > 12):
                    E(f"{where}: {a} step must be a positive number giving 12 gridlines or fewer")
                axes[a] = ax
            if len(axes) < 2:
                continue
            inside = lambda x, y: axes["x"]["min"] <= x <= axes["x"]["max"] and axes["y"]["min"] <= y <= axes["y"]["max"]
            pair = lambda p: isinstance(p, list) and len(p) == 2 and all(is_num(c) for c in p)
            series = v.get("series") or []
            if not isinstance(series, list) or not 1 <= len(series) <= 4:
                E(f"{where}: plot needs 'series', 1 to 4 of them")
                series = []
            total = 0
            for i, sr in enumerate(series):
                sw = f"{where} series {i + 1}"
                if not isinstance(sr, dict) or sr.get("type") not in ("points", "line"):
                    E(f"{sw}: type must be 'points' or 'line'")
                    continue
                pts = sr.get("points")
                if not isinstance(pts, list) or not pts or not all(pair(p) for p in pts):
                    E(f"{sw}: points must be a list of [x, y] number pairs, computed by your script")
                    continue
                total += len(pts)
                if sr["type"] == "line" and len(pts) < 2:
                    E(f"{sw}: a line needs at least 2 points")
                out = [p for p in pts if not inside(*p)]
                if out and sr["type"] == "points":
                    E(f"{sw}: {len(out)} point(s) fall outside the axes, e.g. {out[0]}. Widen min/max")
                if sr.get("label") is not None and not short(sr["label"], 30):
                    E(f"{sw}: label must be short text")
                if len(series) > 1 and not sr.get("label"):
                    E(f"{sw}: with more than one series, each needs a 'label' for the key")
            if total > 400:
                E(f"{where}: {total} points is too many; 400 at most")
            marks = v.get("marks") or []
            if not isinstance(marks, list) or len(marks) > 6:
                E(f"{where}: marks must be a list of 6 at most")
                marks = []
            for m in marks:
                mt = m.get("type") if isinstance(m, dict) else None
                if mt not in MARKS:
                    E(f"{where}: each mark's type must be one of {sorted(MARKS)}")
                    continue
                for f in ("label", "key"):
                    if m.get(f) is not None and not short(m[f], 30):
                        E(f"{where}: a mark's {f} must be short text")
                if mt in ("point", "circle"):
                    if not pair(m.get("at")) or not inside(*m["at"]):
                        E(f"{where}: a {mt} mark needs 'at', an [x, y] pair inside the axes")
                if mt == "circle":
                    if not is_num(m.get("r")) or m["r"] <= 0:
                        E(f"{where}: a circle mark needs a positive radius 'r'")
                    if v.get("equal") is not True:
                        E(f"{where}: a circle shows distance, so set \"equal\": true or the axes would stretch it")
                if mt == "vline" and not (is_num(m.get("x")) and axes["x"]["min"] <= m["x"] <= axes["x"]["max"]):
                    E(f"{where}: a vline needs 'x' inside the x axis")
                if mt == "hline" and not (is_num(m.get("y")) and axes["y"]["min"] <= m["y"] <= axes["y"]["max"]):
                    E(f"{where}: an hline needs 'y' inside the y axis")
            if v.get("equal") not in (None, True, False):
                E(f"{where}: equal must be true or false")
            elif v.get("equal"):
                xr, yr = axes["x"]["max"] - axes["x"]["min"], axes["y"]["max"] - axes["y"]["min"]
                if max(xr / yr, yr / xr) > 4:
                    E(f"{where}: with equal axes, the x and y ranges must be within 4x of each other, or the plot is too thin to read")
    if len(vis) > max(3, len(tops) // 8):
        W(f"{len(vis)} of {len(tops)} topics have a visual. Visuals are for the few ideas words can't teach well; "
          "remove the ones a sentence or table already covers")


COMBINING = re.compile("[\u0300-\u036f]")


def readability_checks(course, W):
    """Lessons teach; the cheat sheet compresses. Warn, grouped by problem, when lessons read like cheat-sheet notes."""
    found = {}
    add = lambda msg, tid: found.setdefault(msg, []).append(tid)
    for t in course.get("topics", []):
        tid = t.get("id", "?")
        if any(isinstance(t.get(k), str) and COMBINING.search(t[k]) for k in ("bridge", "rule", "example")):
            add("use a combining accent (like the hat in p̂), which many fonts draw out of place. "
                "Write it in words (\"p, the predicted probability\") or use a ready-made letter", tid)
        rule = t.get("rule")
        if not isinstance(rule, str) or not rule.strip():
            continue
        if re.match(r"^([-*] |\d+[.)] |\||\$\$|```)", rule.strip()):
            add("have a Rule that starts with a list or formula. Start with one plain sentence saying what it does", tid)
        bullets = [l.strip()[2:] for l in rule.split("\n") if re.match(r"^\s*[-*] ", l)]
        if any(len(x.split()) > 30 for x in bullets):
            add("have a Rule bullet over 30 words. Give each idea its own bullet", tid)
        if any(x.count("→") > 2 for x in bullets):
            add("have a Rule bullet with more than two arrows. Say it in words", tid)
        if any(len(re.findall(r"`[^`]+`", l)) > 2 for l in rule.split("\n")):
            add("have more than two code snippets on one Rule line. Put code details in a small 'In code' table or the Example", tid)
    for msg, ids in found.items():
        W(f"{len(ids)} topic(s) ({', '.join(ids[:6])}{', …' if len(ids) > 6 else ''}) {msg}")


FIT = {}


def sheet_fit(course, E, W):
    """Lay the cheat sheet out exactly as the player's PDF does and make sure it fits.
    Messages describe text size in words, never point sizes: the student shouldn't hear about font sizes."""
    for pages in (1, 2):
        pt, used, fill = sheetfit.fit(course, pages, course.get("paper", "letter"))
        FIT[pages] = (pt, used, fill)
        if pt is None or pt < sheetfit.MIN_OK:
            biggest = ", ".join(f"{t} ({n} chars)" for n, t in sheetfit.section_sizes(course, pages)[:4])
            field = "'short'" if pages == 1 else "'body'"
            E(f"the {'one' if pages == 1 else 'two'}-page cheat sheet does not fit {pages} {'A4' if course.get('paper') == 'a4' else 'Letter'} page{'s' if pages > 1 else ''} at "
              f"a readable text size. Keep every section, but tighten the {field} text of the longest ones: {biggest}. "
              "Cut words, not topics: use symbols, merge lines, turn prose into short lists or tables.")
    if errs_before_fit(E):
        return
    for pages, field in ((1, "'short'"), (2, "'body'")):
        pt, used, fill = FIT[pages]
        word = "one" if pages == 1 else "two"
        learn = course.get("mode") == "learn"  # a quick reference needn't fill the page
        if pages == 1 and pt >= 12 and not learn:
            W(f"the one-page cheat sheet prints in very large text, so there is room for more. Check that every term and formula your questions test "
              "is on it, and add worked mini-examples or traps to 'short' if the topics have more worth knowing.")
        if pt < 7:
            W(f"the {word}-page cheat sheet only fits in very small text, which is hard to read. Tighten the {field} text of the longest sections.")
        if pt == sheetfit.SIZES[0] and fill < 0.8 and not learn:
            W(f"the {word}-page cheat sheet fills only {round(fill * 100)}% of {'the page' if pages == 1 else 'two pages'} even in the largest text. "
              f"If these topics have more worth knowing (worked mini-examples, traps, a small table), add it to {field}. "
              "Don't pad a lean course with filler.")


def errs_before_fit(E):
    return any(v[0] is None or v[0] < sheetfit.MIN_OK for v in FIT.values())


def check_q(q, tid, seen, E, W):
    qid = q.get("id", "?")
    where = f"question {qid} ({tid})"
    if not ID.match(str(qid)):
        E(f"{where}: id must be lowercase letters, digits and hyphens")
    if qid in seen:
        E(f"duplicate id '{qid}'")
    seen.add(qid)
    ty = q.get("type")
    if ty not in TYPES:
        return E(f"{where}: type must be one of {sorted(TYPES)}")
    if q.get("check") not in CHECKS:
        E(f"{where}: set check to 'code' (your script computed it), 'key' (matches the instructor's key), 'source' (a fact taken from the materials) or 'self' (student marks it)")
    if ty in COMPUTED and q.get("check") not in ("code", "key"):
        E(f"{where}: {ty} answers must be computed by your script ('code') or match the instructor's key ('key')")
    if ty in ("written", "card") and q.get("check") != "self":
        E(f"{where}: {ty} questions are marked by the student, so set check to 'self'")
    if ty != "card" and not q.get("prompt"):
        E(f"{where}: missing prompt")
    if ty not in ("written", "card", "mcq", "sql") and not (q.get("solution") or q.get("explain")):
        E(f"{where}: needs a worked solution")
    if q.get("hints") is not None and (not isinstance(q["hints"], list) or not all(isinstance(h, str) and h for h in q["hints"])):
        E(f"{where}: hints must be a list of short strings")
    for v in [q] + list(q.get("variants", [])):
        check_body(ty, v, q, where, E, W)


def check_body(ty, v, base, where, E, W):
    g = lambda k: v.get(k, base.get(k))
    if ty == "mcq":
        opts, a = g("options") or [], g("answer")
        if len(opts) < 2:
            E(f"{where}: needs at least 2 options")
        if not isinstance(a, int) or not 0 <= a < len(opts):
            E(f"{where}: answer must be the index of the right option (0 = first)")
        why = g("why")
        if not why:
            W(f"{where}: no 'why' per option, so wrong picks get no explanation")
        elif len(why) != len(opts):
            E(f"{where}: 'why' needs one entry per option")
    elif ty == "num":
        if not is_num(g("answer")):
            E(f"{where}: answer must be a number")
        for t in g("traps") or []:
            if not is_num(t.get("value")) or not t.get("message"):
                E(f"{where}: each trap needs a numeric value and a message")
    elif ty == "short":
        if not g("accept"):
            E(f"{where}: needs a list of accepted answers")
    elif ty == "table":
        cols, rows = g("columns") or [], g("rows") or []
        blanks = 0
        for r in rows:
            if len(r) != len(cols):
                E(f"{where}: every row needs {len(cols)} cells")
            for c in r:
                if isinstance(c, dict):
                    blanks += 1
                    if not is_num(c.get("answer")):
                        E(f"{where}: blank cells need a numeric answer")
        if not blanks:
            E(f"{where}: table has no blank cells to fill in")
    elif ty == "entries":
        accts = set(g("accounts") or [])
        for key in [g("answer") or []] + list(g("alternates") or []):
            if not key:
                E(f"{where}: needs answer lines")
            dr = sum(l.get("amount", 0) for l in key if l.get("side") == "dr")
            cr = sum(l.get("amount", 0) for l in key if l.get("side") == "cr")
            if abs(dr - cr) > 0.005:
                E(f"{where}: answer debits {dr} do not equal credits {cr}")
            for l in key:
                if l.get("account") not in accts:
                    E(f"{where}: account '{l.get('account')}' is not in the accounts list")
                if l.get("side") not in ("dr", "cr") or not is_num(l.get("amount")):
                    E(f"{where}: each line needs side 'dr' or 'cr' and a numeric amount")
        for t in g("traps") or []:
            if not t.get("message") or not (t.get("account") or is_num(t.get("amount"))):
                E(f"{where}: each trap needs a message and an account or an amount")
        if len(accts) < len({l.get('account') for l in (g('answer') or [])}) + 2:
            W(f"{where}: add a few plausible wrong accounts so the list doesn't give the answer away")
    elif ty == "order":
        if len(g("items") or []) < 3:
            E(f"{where}: ordering needs at least 3 items")
    elif ty == "match":
        pairs = g("pairs") or []
        if len(pairs) < 2:
            E(f"{where}: needs at least 2 pairs")
        ch = g("choices")
        if ch and any(p[1] not in ch for p in pairs):
            E(f"{where}: every right answer must appear in choices")
    elif ty == "code":
        bad = [p for p in (g("packages") or []) if p not in PACKAGES]
        if bad:
            E(f"{where}: packages {bad} can't be loaded in the browser; use only {sorted(PACKAGES)}")
        tests = g("tests") or []
        if not tests or any(not t.get("call") or "expect" not in t for t in tests):
            E(f"{where}: needs tests, each with 'call' and 'expect' (Python expressions)")
    elif ty == "sql":
        sql_body(v, base, where, E, W)
    elif ty == "written":
        if not g("model"):
            E(f"{where}: needs a model answer")
        if not g("rubric"):
            W(f"{where}: no rubric, so the student can't mark themselves point by point")
    elif ty == "card":
        if not g("front") or not g("back"):
            E(f"{where}: needs front and back")


# ---------- SQL questions ----------
# The player runs SQLite in the student's browser (sql.js). Here every dataset, answer, check and tweak runs in
# Python's own SQLite first, so a broken or order-dependent answer never reaches the student.
DATASETS, DSNAMES = {}, set()
SQLJS_SQLITE = "3.49"  # SQLite inside sql.js 1.13.0, the version the player loads
NOW = re.compile(r"\brandom(blob)?\s*\(|'now'|\bcurrent_(date|time|timestamp)\b|\bunixepoch\s*\(\s*\)", re.I)
DIALECT = ("The tutor runs SQLite (here {v}; in the browser {b}). If the class uses MySQL, PostgreSQL or SQL Server, "
           "write this the SQLite way, or ask it as a short or written question instead.")


def strip_sql(sql):
    """SQL with strings, quoted names and comments blanked out, for simple pattern checks."""
    return re.sub(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"|--[^\n]*|/\*.*?\*/", " ", sql or "", flags=re.S)


def top_order_by(sql):
    """True when the last statement sorts its final result (an ORDER BY outside any brackets)."""
    stmts = [x for x in strip_sql(sql).split(";") if x.strip()]
    if not stmts:
        return False
    depth, flat = 0, []
    for ch in stmts[-1]:
        depth += ch == "("
        flat.append(ch if depth == 0 else " ")
        depth -= ch == ")"
    return bool(re.search(r"\border\s+by\b", "".join(flat), re.I))


def run_sql(setup, sql, verify=None, reverse=False):
    """Runs like the player: fresh database, setup, then the student's SQL; returns (cols, rows) of the last result."""
    db = sqlite3.connect(":memory:")
    try:
        if reverse:
            db.execute("PRAGMA reverse_unordered_selects = ON")
        if setup:
            db.executescript(setup)
        if reverse and not verify:
            # Store every table's rows in reverse order, so any tie or missing ORDER BY shows up as a different result.
            for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'").fetchall():
                q = '"' + name.replace('"', '""') + '"'
                db.executescript(f'ALTER TABLE {q} RENAME TO "_tb_rev"; CREATE TABLE {q} AS SELECT * FROM "_tb_rev" WHERE 0; '
                                 f'INSERT INTO {q} SELECT * FROM "_tb_rev" ORDER BY rowid DESC; DROP TABLE "_tb_rev";')
        last = None
        for st in split_sql(sql):
            cur = db.execute(st)
            if cur.description:
                last = ([d[0] for d in cur.description], [list(r) for r in cur.fetchall()])
        db.commit()
        if verify:
            last = None
            for st in split_sql(verify):
                cur = db.execute(st)
                if cur.description:
                    last = ([d[0] for d in cur.description], [list(r) for r in cur.fetchall()])
        return last
    finally:
        db.close()


def split_sql(sql):
    out, buf = [], ""
    for line in (sql or "").splitlines(keepends=True):
        buf += line
        if sqlite3.complete_statement(buf):
            if buf.strip():
                out.append(buf)
            buf = ""
    if buf.strip() and strip_sql(buf).strip():
        out.append(buf)
    return out


def norm_rows(rows, ordered):
    key = [json.dumps([round(x, 6) + 0 if isinstance(x, float) else x for x in r], default=str) for r in rows]
    return key if ordered else sorted(key)


def schema_of(setup, skip=()):
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(setup)
        out = []
        for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid"):
            if name in skip:
                continue
            q = '"' + name.replace('"', '""') + '"'
            cols = [[c[1], c[2]] for c in db.execute(f"PRAGMA table_info({q})")]
            n = db.execute(f"SELECT count(*) FROM {q}").fetchone()[0]
            sample = [[x if not isinstance(x, bytes) else "[blob]" for x in r] for r in db.execute(f"SELECT * FROM {q} LIMIT 3")]
            out.append({"t": name, "cols": cols, "n": n, "sample": sample})
        return out
    finally:
        db.close()


def dataset_checks(course, E, W):
    DATASETS.clear()
    DSNAMES.clear()
    ds = course.get("datasets")
    if ds is None:
        course.pop("_schema", None)
        return
    if not isinstance(ds, dict) or not all(isinstance(v, str) for v in ds.values()):
        return E("datasets must map a short name to the SQL that creates and fills its tables")
    schema = {}
    DSNAMES.update(ds)
    for name, sql in ds.items():
        if not ID.match(name):
            E(f"dataset '{name}': name must be lowercase letters, digits and hyphens")
        if NOW.search(strip_sql(sql)):
            E(f"dataset '{name}': uses random() or the current date, so the data would change between runs. Write fixed values")
        if len(sql) > 60000:
            E(f"dataset '{name}' is {len(sql) // 1000} KB. Keep practice data small (a few small tables); it ships inside the page")
        elif len(sql) > 25000:
            W(f"dataset '{name}' is {len(sql) // 1000} KB. Smaller tables are easier for the student to read")
        try:
            schema[name] = schema_of(sql)
        except sqlite3.Error as e:
            E(f"dataset '{name}' doesn't run in SQLite: {e}. " + DIALECT.format(v=sqlite3.sqlite_version, b=SQLJS_SQLITE))
            continue
        DATASETS[name] = sql
        if not schema[name]:
            E(f"dataset '{name}' creates no tables")
        for t in schema[name]:
            if t["n"] > 200:
                W(f"dataset '{name}': table {t['t']} has {t['n']} rows. Practice tables read best under about 50 rows")
    used = {q.get("db") for t in course.get("topics", []) for q in t.get("questions", []) if q.get("type") == "sql"}
    for name in set(ds) - used:
        W(f"dataset '{name}' isn't used by any sql question")
    course["_schema"] = schema


def sql_body(v, base, where, E, W):
    g = lambda k: v.get(k, base.get(k))
    db, setup, answer, verify, tweaks = g("db"), g("setup") or "", g("answer"), g("verify"), g("tweaks") or []
    for k in ("tests", "packages", "call", "expect"):
        if k in v:
            E(f"{where}: '{k}' belongs to Python code questions. sql questions are graded by comparing results with 'answer'")
    if not answer or not isinstance(answer, str):
        return E(f"{where}: needs 'answer', the SQL that gives the right result. The player runs it next to the student's query")
    if db is None and not setup:
        return E(f"{where}: needs 'db' (a dataset name) or 'setup' (SQL that builds its tables)")
    if db is not None and db not in DSNAMES:
        return E(f"{where}: db '{db}' isn't in datasets")
    if db is not None and db not in DATASETS:
        return  # that dataset's own error is listed above
    if not isinstance(tweaks, list) or not all(isinstance(t, str) and t.strip() for t in tweaks):
        return E(f"{where}: tweaks must be a list of SQL strings, each changing the data a little")
    for k, txt in (("answer", answer), ("setup", setup), ("verify", verify or ""), ("tweaks", ";".join(tweaks))):
        if NOW.search(strip_sql(txt)):
            E(f"{where}: {k} uses random() or the current date, so the right answer would change between runs. Use fixed values")
            return
    data = ";\n".join(x for x in (DATASETS.get(db, ""), setup) if x)
    ordered = top_order_by(verify or answer) if g("ordered") is None else g("ordered")
    if g("ordered") is not None and not isinstance(g("ordered"), bool):
        return E(f"{where}: ordered must be true or false")
    if ordered and not top_order_by(verify or answer):
        E(f"{where}: ordered is true but the {'verify query' if verify else 'answer'} has no ORDER BY, so the row order isn't defined")
    if v is base:
        base["ordered"] = bool(ordered)
    base_res = None
    for i, tw in enumerate([""] + tweaks):
        case = "" if not i else f" (tweak {i})"
        full = ";\n".join(x for x in (data, tw) if x)
        try:
            res = run_sql(full, answer, verify)
        except sqlite3.Error as e:
            return E(f"{where}{case}: the answer doesn't run: {e}. " + DIALECT.format(v=sqlite3.sqlite_version, b=SQLJS_SQLITE))
        if res is None:
            return E(f"{where}: the answer returns no table. End it with a SELECT, or add 'verify' (a SELECT that shows the changed rows) for questions that change data")
        cols, rows = res
        if len(set(c.lower() for c in cols)) < len(cols):
            W(f"{where}: the answer has two columns with the same name; give each an alias so the student can match them")
        try:
            rev = run_sql(full, answer, verify, reverse=True)
        except sqlite3.Error:
            rev = res
        if norm_rows(rows, ordered) != norm_rows(rev[1], ordered):
            E(f"{where}{case}: the result depends on the order SQLite happens to read rows (often LIMIT without ORDER BY, or ties in ORDER BY). Add a tie-breaker, e.g. ORDER BY total DESC, id")
        if len(rows) > 1000:
            W(f"{where}{case}: the answer returns {len(rows)} rows. Keep results short enough to read")
        if i == 0:
            base_res = res
            if not rows:
                W(f"{where}: the answer returns no rows, so an empty wrong query would also pass. Pick data where the answer has rows")
        elif norm_rows(rows, ordered) == norm_rows(base_res[1], ordered):
            W(f"{where}: tweak {i} doesn't change the answer's result, so it can't catch a hard-coded query. Change the data so the right result changes")
    st = g("starter")
    if st and st.strip():
        if strip_sql(st).split() == strip_sql(answer).split():
            E(f"{where}: the starter is the answer")
        else:
            try:
                got = run_sql(data, st, verify)
                if got and got[0] and norm_rows(got[1], ordered) == norm_rows(base_res[1], ordered) and len(got[0]) == len(base_res[0]):
                    E(f"{where}: the starter already gives the right result")
            except sqlite3.Error:
                pass
    if setup and v is base:
        try:
            have = {t["t"] for t in (schema_of(DATASETS[db]) if db in DATASETS else [])}
            extra = schema_of(data, skip=have)
            if extra:
                base["_schema"] = extra
        except sqlite3.Error as e:
            E(f"{where}: setup doesn't run: {e}")


def build(course, out):
    tpl = TEMPLATE.read_text(encoding="utf-8")
    data = json.dumps(course, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    for marker in ("/*COURSE_JSON*/", "/*COURSE_TITLE*/"):
        if tpl.count(marker) != 1:
            sys.exit(f"template is damaged: expected one {marker}")
    page = tpl.replace("/*COURSE_TITLE*/", html.escape(course["title"])).replace("/*COURSE_JSON*/", data)
    Path(out).write_text(page, encoding="utf-8")


def guides(course):
    """Reference files for the optional features this course uses, so a failed build points to the right one."""
    qs = [q for t in course.get("topics", []) for q in t.get("questions", [])]
    types = {q.get("type") for q in qs}
    out = []
    if "code" in types:
        out.append("references/code.md (Python code questions)")
    if "sql" in types or course.get("datasets"):
        out.append("references/sql.md (SQL questions)")
    if any(t.get("visual") for t in course.get("topics", [])):
        out.append("references/visuals.md (visuals)")
    if course.get("refresher") or any(q.get("checkin") for q in qs):
        out.append("references/refresher.md (check-in)")
    if any(isinstance(x, dict) and x.get("unit") for x in course.get("sources") or []):
        out.append("references/course-format.md, \"Sources and references\"")
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    course = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    errs, warns = check(course)
    for w in warns:
        print("warning:", w)
    if errs:
        print("\nNot built. Fix these first:")
        for e in errs:
            print(" -", e)
        docs = guides(course)
        if docs:
            print("\nFormat details for what this course uses: " + "; ".join(docs) + ".")
        sys.exit(1)
    build(course, sys.argv[2])
    nq = sum(len(t.get("questions", [])) for t in course["topics"])
    print(f"Built {sys.argv[2]}: {len(course['topics'])} topics, {nq} questions, {len(warns)} warnings.")
    print(f"Mode: {course.get('mode', 'exam')}{', refresher' if course.get('refresher') else ''}.")
    if any(isinstance(s, dict) and s.get("unit") for s in course.get("sources") or []):
        nb = sum(1 for t in course["topics"] for q in t.get("questions", []) if q.get("beyond"))
        print(f"Sources: {nq - nb} questions cite the materials, {nb} marked as going beyond them.")
    if course.get("refresher"):
        nci = sum(1 for t in course["topics"] for q in t.get("questions", []) if q.get("checkin"))
        print(f"Check-in: {nci} questions.")
    if FIT:
        (a, _, f1), (b, used, f2) = FIT[1], FIT[2]
        size = lambda pt: "very large" if pt >= 12 else "comfortable" if pt >= 8 else "small" if pt >= 7 else "very small"
        print(f"Cheat sheet: one page, {size(a)} text, {round(f1 * 100)}% full; two pages, {size(b)} text, {round(f2 * 100)}% of two pages full.")


if __name__ == "__main__":
    main()
