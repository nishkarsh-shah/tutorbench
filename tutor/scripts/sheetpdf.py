#!/usr/bin/env python3
"""Make the cheat sheet as a PDF file, drawn the same way as the tutor's own "Download PDF" button.

    python3 sheetpdf.py course.json cheat-sheet.pdf --pages 1 [--paper letter]

course.json is a full Tutorbench course, or a sheet-only file: {"title", "sheet": [...], optional "mode",
"testDate", "sheetPages", "paper"}. With --pages 1 each section's 'short' text is used when it has one.
Standard library only. Exits with status 1 and a list of problems if the sheet can't be made readable.
"""
import argparse, base64, datetime, json, re, struct, sys, zlib
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder clean
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sheetfit

PLAYER = Path(__file__).resolve().parent.parent / "assets" / "player.html"
K = 72 / 25.4  # PDF points per mm


# ---------- the embedded symbol font (the same DejaVu Sans subset the player embeds) ----------

def symbol_font():
    m = re.search(r"const SYMFONT = '([^']+)'", PLAYER.read_text(encoding="utf-8"))
    if not m:
        sys.exit("player.html is damaged: the symbol font is missing")
    data = base64.b64decode(m.group(1))
    n = struct.unpack(">H", data[4:6])[0]
    tab = {}
    for i in range(n):
        tag, _, off, ln = struct.unpack(">4sIII", data[12 + 16 * i:28 + 16 * i])
        tab[tag.decode("latin-1")] = (off, ln)
    off = tab["head"][0]
    upm = struct.unpack(">H", data[off + 18:off + 20])[0]
    bbox = struct.unpack(">hhhh", data[off + 36:off + 44])
    off = tab["hhea"][0]
    asc, desc = struct.unpack(">hh", data[off + 4:off + 8])
    nh = struct.unpack(">H", data[off + 34:off + 36])[0]
    off = tab["hmtx"][0]
    adv = [struct.unpack(">H", data[off + 4 * i:off + 4 * i + 2])[0] for i in range(nh)]
    cmap = {}
    off = tab["cmap"][0]
    for i in range(struct.unpack(">H", data[off + 2:off + 4])[0]):
        pid, eid, so = struct.unpack(">HHI", data[off + 4 + 8 * i:off + 12 + 8 * i])
        t = off + so
        fmt = struct.unpack(">H", data[t:t + 2])[0]
        if fmt == 4:
            segx2 = struct.unpack(">H", data[t + 6:t + 8])[0]
            seg = segx2 // 2
            ends = struct.unpack(f">{seg}H", data[t + 14:t + 14 + segx2])
            starts = struct.unpack(f">{seg}H", data[t + 16 + segx2:t + 16 + 2 * segx2])
            deltas = struct.unpack(f">{seg}h", data[t + 16 + 2 * segx2:t + 16 + 3 * segx2])
            ro_at = t + 16 + 3 * segx2
            ros = struct.unpack(f">{seg}H", data[ro_at:ro_at + segx2])
            for k in range(seg):
                for c in range(starts[k], ends[k] + 1):
                    if c == 0xFFFF:
                        continue
                    if ros[k] == 0:
                        g = (c + deltas[k]) & 0xFFFF
                    else:
                        p = ro_at + 2 * k + ros[k] + 2 * (c - starts[k])
                        g = struct.unpack(">H", data[p:p + 2])[0]
                        g = (g + deltas[k]) & 0xFFFF if g else 0
                    if g:
                        cmap.setdefault(c, g)
        elif fmt == 12:
            ng = struct.unpack(">I", data[t + 12:t + 16])[0]
            for k in range(ng):
                a, b, g0 = struct.unpack(">III", data[t + 16 + 12 * k:t + 28 + 12 * k])
                for c in range(a, b + 1):
                    cmap.setdefault(c, g0 + c - a)
    gid = {chr(c): g for c, g in cmap.items()}
    width = {ch: adv[min(g, nh - 1)] * 1000 / upm for ch, g in gid.items()}
    s = lambda v: round(v * 1000 / upm)
    return {"data": data, "gid": gid, "width": width, "bbox": [s(v) for v in bbox], "asc": s(asc), "desc": s(desc)}


# ---------- PDF writing ----------

def pdf_str(b):
    return b"(" + b.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)") + b")"


def info_str(s):
    s = str(s)
    try:
        return pdf_str(s.encode("latin-1"))
    except UnicodeEncodeError:
        return b"<FEFF" + s.encode("utf-16-be").hex().upper().encode() + b">"


def write_pdf(ops, pages, paper, title, out, sym):
    PW, PH = sheetfit.PAPER[paper]
    used = sorted({c for op in ops if op[0] == "text" for c in op[4] if sheetfit.is_sym(c)})
    missing = [c for c in used if c not in sym["gid"]]
    if missing:
        sys.exit("symbol font is missing: " + " ".join(missing))
    fonts = {("helvetica", False): b"F1", ("helvetica", True): b"F2", ("courier", False): b"F3", ("courier", True): b"F3"}
    streams = {p: [] for p in range(1, pages + 1)}
    rgb = lambda c: " ".join(f"{v / 255:.4f}" for v in c).encode()
    f = lambda v: f"{v:.3f}".encode()
    for op in ops:
        page = op[1]
        if page > pages:
            continue
        S = streams[page]
        if op[0] == "rect":
            _, _, x, y, w, h, c = op
            S.append(rgb(c) + b" rg " + b" ".join(f(v) for v in (x * K, (PH - y - h) * K, w * K, h * K)) + b" re f")
        elif op[0] == "line":
            _, _, x1, y1, x2, y2, w, c = op
            S.append(rgb(c) + b" RG " + f(w * K) + b" w " + f(x1 * K) + b" " + f((PH - y1) * K) + b" m " +
                     f(x2 * K) + b" " + f((PH - y2) * K) + b" l S")
        else:
            _, _, x, base, s, face, bold, size, c = op
            S.append(rgb(c) + b" rg")
            for run, is_sym in sheetfit._runs(s):
                if is_sym:
                    code = b"<" + "".join(f"{sym['gid'][ch]:04X}" for ch in run).encode() + b">"
                    S.append(b"BT /F4 " + f(size) + b" Tf " + f(x * K) + b" " + f((PH - base) * K) + b" Td " + code + b" Tj ET")
                    x += sum(sym["width"][ch] for ch in run) / 1000 * size / K
                else:
                    S.append(b"BT /" + fonts[(face, bold)] + b" " + f(size) + b" Tf " + f(x * K) + b" " + f((PH - base) * K) +
                             b" Td " + pdf_str(run.encode("cp1252", errors="replace")) + b" Tj ET")
                    x += sheetfit.width(run, size, bold, face == "courier")
    objs = []

    def add(body):
        objs.append(body)
        return len(objs)

    def stream(raw, extra=b""):
        z = zlib.compress(raw, 9)
        return b"<< /Length " + str(len(z)).encode() + b" /Filter /FlateDecode " + extra + b">>\nstream\n" + z + b"\nendstream"

    catalog = add(None)
    pages_id = add(None)
    f1 = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    f2 = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    f3 = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>")
    ff = add(stream(sym["data"], b"/Length1 " + str(len(sym["data"])).encode() + b" "))
    desc = add(b"<< /Type /FontDescriptor /FontName /DejaVuSansSubset /Flags 4 /FontBBox [" +
               " ".join(str(v) for v in sym["bbox"]).encode() + b"] /ItalicAngle 0 /Ascent " + str(sym["asc"]).encode() +
               b" /Descent " + str(sym["desc"]).encode() + b" /CapHeight " + str(sym["asc"]).encode() +
               b" /StemV 80 /FontFile2 " + str(ff).encode() + b" 0 R >>")
    widths = b" ".join(str(sym["gid"][c]).encode() + b" [" + str(round(sheetfit._SW[c])).encode() + b"]" for c in used)
    cid = add(b"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /DejaVuSansSubset /CIDSystemInfo << /Registry (Adobe) "
              b"/Ordering (Identity) /Supplement 0 >> /FontDescriptor " + str(desc).encode() + b" 0 R /DW 1000 /W [" +
              widths + b"] /CIDToGIDMap /Identity >>")
    bf = "".join(f"<{sym['gid'][c]:04X}> <{c.encode('utf-16-be').hex().upper()}>\n" for c in used)
    cmap = ("/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) "
            "/Supplement 0 >> def\n/CMapName /Adobe-Identity-UCS def\n/CMapType 2 def\n1 begincodespacerange\n<0000> <FFFF>\n"
            f"endcodespacerange\n{len(used)} beginbfchar\n{bf}endbfchar\nendcmap\nCMapName currentdict /CMap defineresource pop\nend\nend")
    tou = add(stream(cmap.encode()))
    f4 = add(b"<< /Type /Font /Subtype /Type0 /BaseFont /DejaVuSansSubset /Encoding /Identity-H /DescendantFonts [" +
             str(cid).encode() + b" 0 R] /ToUnicode " + str(tou).encode() + b" 0 R >>")
    res = (b"<< /Font << /F1 " + str(f1).encode() + b" 0 R /F2 " + str(f2).encode() + b" 0 R /F3 " + str(f3).encode() +
           b" 0 R /F4 " + str(f4).encode() + b" 0 R >> >>")
    kids = []
    for p in range(1, pages + 1):
        content = add(stream(b"\n".join(streams[p])))
        kids.append(add(b"<< /Type /Page /Parent " + str(pages_id).encode() + b" 0 R /MediaBox [0 0 " + f(PW * K) + b" " +
                        f(PH * K) + b"] /Resources " + res + b" /Contents " + str(content).encode() + b" 0 R >>"))
    objs[pages_id - 1] = (b"<< /Type /Pages /Count " + str(pages).encode() + b" /Kids [" +
                          b" ".join(str(k).encode() + b" 0 R" for k in kids) + b"] >>")
    objs[catalog - 1] = b"<< /Type /Catalog /Pages " + str(pages_id).encode() + b" 0 R >>"
    info = add(b"<< /Title " + info_str(title) + b" /Producer (Tutorbench) >>")
    out_b = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offs = []
    for i, body in enumerate(objs, 1):
        offs.append(len(out_b))
        out_b += str(i).encode() + b" 0 obj\n" + body + b"\nendobj\n"
    xref = len(out_b)
    out_b += b"xref\n0 " + str(len(objs) + 1).encode() + b"\n0000000000 65535 f \n"
    out_b += b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
    out_b += (b"trailer\n<< /Size " + str(len(objs) + 1).encode() + b" /Root " + str(catalog).encode() + b" 0 R /Info " +
              str(info).encode() + b" 0 R >>\nstartxref\n" + str(xref).encode() + b"\n%%EOF\n")
    Path(out).write_bytes(bytes(out_b))


# ---------- the sheet ----------

def day(s):
    try:
        d = datetime.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None
    return f"{d.strftime('%a')}, {d.strftime('%b')} {d.day}"


def check(course, pages, paper):
    errs, warns = [], []
    sheet = course.get("sheet") or []
    if not course.get("title"):
        errs.append("missing 'title'")
    if not sheet:
        errs.append("no 'sheet' sections")
    for s in sheet:
        if not s.get("title") or not s.get("body"):
            errs.append("every sheet section needs a title and a body")
    bad = sorted({c for s in sheet for k in ("title", "body", "short") for c in str(s.get(k) or "")
                  if c > "\xff" and sheetfit.clean(c) == "?"})
    if bad:
        warns.append("these characters print as '?': " + " ".join(bad) + ". Rewrite them with characters that print "
                     "(see 'Cheat sheet' in references/course-format.md).")
    if errs:
        return errs, warns, None
    pt, used, fill = sheetfit.fit(course, pages, paper)
    word = "one page" if pages == 1 else "two pages"
    if pt is None or pt < sheetfit.MIN_OK:
        biggest = ", ".join(f"{t} ({n} chars)" for n, t in sheetfit.section_sizes(course, pages)[:4])
        errs.append(f"the sheet does not fit {word} at a readable text size. Keep every section, but tighten the longest: "
                    f"{biggest}. Cut words, not topics: use symbols, merge lines, turn prose into short lists or tables.")
        return errs, warns, None
    if pt < 7:
        warns.append(f"it only fits {word} in very small text, which is hard to read. Tighten the longest sections.")
    if pt == sheetfit.SIZES[0] and fill < 0.8 and course.get("mode") != "learn":
        warns.append(f"it fills only {round(fill * 100)}% of {word} even in the largest text. If the topics have more worth "
                     "knowing (worked mini-examples, traps, a small table), add it. Don't pad with filler.")
    return errs, warns, (pt, used, fill)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("course")
    ap.add_argument("out")
    ap.add_argument("--pages", type=int, choices=(1, 2))
    ap.add_argument("--paper", choices=sorted(sheetfit.PAPER))
    a = ap.parse_args()
    course = json.loads(Path(a.course).read_text(encoding="utf-8"))
    pages = a.pages or course.get("sheetPages") or 1
    paper = a.paper or course.get("paper") or "a4"
    if pages not in (1, 2) or paper not in sheetfit.PAPER:
        sys.exit("pages must be 1 or 2, and paper a4 or letter")
    errs, warns, res = check(course, pages, paper)
    for w in warns:
        print("warning:", w)
    if errs:
        print("\nNo PDF made. Fix these first:")
        for e in errs:
            print(" -", e)
        print("\nFormat details: references/sheet-only.md and 'Cheat sheet' in references/course-format.md.")
        sys.exit(1)
    pt, used, fill = res
    learn = course.get("mode") == "learn"
    label = "Quick reference" if learn else "Cheat sheet" + (f"  |  Test {day(course.get('testDate'))}" if day(course.get("testDate")) else "")
    ops = []
    used, _ = sheetfit.layout(sheetfit.sections_for(course, pages), pt, paper, ops, (course["title"], label))
    PH = sheetfit.PAPER[paper][1]
    for i in range(1, used + 1):
        ops.append(("text", i, 10, PH - 5, sheetfit.clean(course["title"]) + f"  |  {i} of {used}", "helvetica", False, 7, (140, 140, 150)))
    write_pdf(ops, used, paper, course["title"], a.out, symbol_font())
    size = "very large" if pt >= 12 else "comfortable" if pt >= 8 else "small" if pt >= 7 else "very small"
    print(f"Made {a.out}: {used} {'page' if used == 1 else 'pages'} of {'A4' if paper == 'a4' else 'US Letter'}, "
          f"{size} text, {round(fill * 100)}% full.")


if __name__ == "__main__":
    main()
