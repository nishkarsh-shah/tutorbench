#!/usr/bin/env python3
"""Check a Tutorbench course file and build the single-page tutor.

    python3 build.py course.json tutor.html

Standard library only. Exits with status 1 and a list of problems if the
course is not safe to publish; warnings are printed but do not stop the build.
"""
import json, re, sys, html
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder clean
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sheetfit

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "player.html"
ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,60}$")
TYPES = {"mcq", "num", "short", "table", "entries", "order", "match", "code", "written", "card"}
PRIORITIES = {"certain", "likely", "nice"}
MODES = {"exam", "learn"}
PACKAGES = {"numpy", "pandas", "scipy", "scikit-learn", "sympy", "statsmodels"}  # loadable in the student's browser
CHECKS = {"code", "key", "source", "self"}
COMPUTED = {"num", "table", "entries", "code"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
UNITS = {"page", "slide", "question", "image", "section"}  # how a source is cited: by page, slide, question number, image number or heading
SPAN = re.compile(r"^\s*(\d+)\s*(?:[-–—]\s*(\d+))?\s*$")


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check(course):
    errs, warns = [], []
    E, W = errs.append, warns.append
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
    refresher_checks(course, E, W)
    source_checks(course, E, W)
    if course.get("sheetPages") not in (None, 1, 2):
        E("sheetPages must be 1 or 2")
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
    beyond = 0
    for t, q in qs:
        where = f"question {q.get('id', '?')} ({t.get('id', '?')})"
        ref, by = q.get("ref"), q.get("beyond")
        if by is not None and (not isinstance(by, str) or not by.strip()):
            E(f"{where}: beyond must be a short note, such as \"standard Calc 1: your files don't cover related rates\"")
            continue
        if not cited:
            if ref is not None or by is not None:
                E(f"{where}: has 'ref' or 'beyond', but no source has a unit, so there is nothing to cite. Add id, unit and range to the sources")
            continue
        if ref is None and by is None:
            E(f"{where}: say where this comes from: 'ref' to the page, slide, question, image or section it uses, "
              "or 'beyond' if your materials don't cover it")
            continue
        if ref is not None and by is not None:
            E(f"{where}: use 'ref' or 'beyond', not both")
            continue
        if by is not None:
            beyond += 1
            if len(by) > 140:
                W(f"{where}: keep 'beyond' short (one line)")
            continue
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
    if cited and qs and beyond > len(qs) / 3:
        W(f"{beyond} of {len(qs)} questions go beyond the materials. Base more of them on what the student shared, "
          "or check that the sources list is complete")
    return beyond if cited else None


FIT = {}


def sheet_fit(course, E, W):
    """Lay the cheat sheet out exactly as the player's PDF does and make sure it fits.
    Messages describe text size in words, never point sizes: the student shouldn't hear about font sizes."""
    for pages in (1, 2):
        pt, used, fill = sheetfit.fit(course, pages)
        FIT[pages] = (pt, used, fill)
        if pt is None or pt < sheetfit.MIN_OK:
            biggest = ", ".join(f"{t} ({n} chars)" for n, t in sheetfit.section_sizes(course, pages)[:4])
            field = "'short'" if pages == 1 else "'body'"
            E(f"the {'one' if pages == 1 else 'two'}-page cheat sheet does not fit {pages} A4 page{'s' if pages > 1 else ''} at "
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
    if ty not in ("written", "card", "mcq") and not (q.get("solution") or q.get("explain")):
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
    elif ty == "written":
        if not g("model"):
            E(f"{where}: needs a model answer")
        if not g("rubric"):
            W(f"{where}: no rubric, so the student can't mark themselves point by point")
    elif ty == "card":
        if not g("front") or not g("back"):
            E(f"{where}: needs front and back")


def build(course, out):
    tpl = TEMPLATE.read_text(encoding="utf-8")
    data = json.dumps(course, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    for marker in ("/*COURSE_JSON*/", "/*COURSE_TITLE*/"):
        if tpl.count(marker) != 1:
            sys.exit(f"template is damaged: expected one {marker}")
    page = tpl.replace("/*COURSE_TITLE*/", html.escape(course["title"])).replace("/*COURSE_JSON*/", data)
    Path(out).write_text(page, encoding="utf-8")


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
