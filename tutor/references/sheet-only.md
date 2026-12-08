# `tutor sheet:` a cheat sheet only, as a PDF file

The student wants just the cheat sheet: no tutor, no lessons, no practice. You hand back a PDF file, not an artifact. It is the same sheet a full tutor makes, drawn the same way as the tutor's own "Download PDF" button.

## Settle the size first

- **Pages**: take it from the command (`1p`, `2p`, "one page", "two pages", "one sheet, both sides" = 2). If the command doesn't say, use the limit the materials state. If neither says, ask this one question before anything else (options "1 page", "2 pages"). Don't pick silently.
- **Paper**: A4 unless the student says Letter, US Letter or 8.5 × 11. Then use `--paper letter`.
- **An index card or anything smaller than a page**: say in one line that it won't print readably that small, and offer one page instead.
- **The class wants a handwritten sheet**: make it anyway, and say it's a draft to copy from.

## A tutor already exists in this chat

Don't rebuild anything. Run the script below on its `course.json` with the pages and paper asked for, and send the PDF. One page uses each section's `short` text, two pages its `body`.

## Otherwise, build the sheet

1. **Materials**: same as a full tutor. Read what they attached or pasted (step 2 of SKILL.md), and work out the topics in scope and the test date (step 3). With nothing but a course name, follow `references/minimal.md` for the topics, and say the topics are a best guess.
2. **Write `sheet.json`**:
   ```json
   {"title": "Chem 101 Midterm", "testDate": "2026-10-14", "sheetPages": 1, "paper": "a4",
    "sheet": [{"title": "Gas laws", "body": "- **PV = nRT**, R = 0.0821 L·atm/(mol·K)\n- ..."}]}
   ```
   Add `"mode": "learn"` when there is no test; the header then says "Quick reference". Leave `testDate` out if nobody gave one.
3. **Write each section** the way step 4 of SKILL.md describes the cheat sheet, for the chosen page count only: one section per topic area, with formulas, rules, a worked mini-example with numbers, and traps. Every topic in scope gets a section; cut words, never topics. Compute every number in a worked example with code (step 5). Write real symbols; the "Cheat sheet" part of `references/course-format.md` lists what prints.
4. **Make the PDF**:
   ```bash
   python3 <skill-dir>/scripts/sheetpdf.py sheet.json cheat-sheet.pdf --pages 1
   ```
   It refuses a sheet that can't fit at a readable size and says which sections to tighten. Read the warnings: "fills only N%" means there is room for more worked examples or traps; "very small text" means tighten the longest sections. Rerun until it prints "Made".

## Hand it over

- Share `cheat-sheet.pdf` as a file the student can download. Name it after the course, e.g. `chem-101-midterm-cheat-sheet-1p.pdf`.
- One line on what's in it: the topics, pages and paper size.
- One line offering more: "Want practice questions too? `tutor:` builds a full tutor with this sheet in it." Keep `sheet.json`, so a full tutor can reuse its sections.
- If you can't share files here, or can't run Python, say so in one line. Offer the full tutor instead, whose page can download the PDF. Never paste a long sheet into the chat as a substitute.
