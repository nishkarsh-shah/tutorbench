# Course file format

One JSON file per course. `scripts/build.py` checks it and puts it into the player.

## Contents
- Course fields
- Sources and references
- Topic fields
- Text formatting
- Question types (mcq, num, short, table, entries, order, match, code, sql, written, card)
- Variants and traps
- Cheat sheet

## Course

```json
{
  "id": "chem-101-midterm",
  "title": "Chem 101 Midterm",
  "goal": "Score 85% or higher on the Oct 14 midterm",
  "summary": "Stoichiometry, gas laws and thermochemistry, in the format of the review sheet.",
  "testDate": "2026-10-14",
  "busyDays": ["2026-10-11"],
  "format": ["calculations", "multiple choice", "short written answers"],
  "sources": [{"id": "review", "name": "Midterm review", "unit": "question", "last": 12, "note": "Instructor review, with key"},
              {"id": "l5", "name": "Lecture 5 slides", "unit": "slide", "last": 28}],
  "flags": ["The syllabus says the midterm covers Ch 1–5, but the review sheet stops at Ch 4."],
  "topics": [ ... ],
  "sheetPages": 1,
  "sheet": [{"title": "Gas laws", "body": "- **PV = nRT**, R = 0.0821 L·atm/(mol·K)\n- Temperatures in **kelvin**"}],
  "checklist": ["Bring a calculator", "Convert °C to K before any gas law"]
}
```

| Field | Required | Notes |
|---|---|---|
| `id` | yes | lowercase letters, digits, hyphens. Progress is saved under this id, so keep it the same when you rebuild a course. |
| `title` | yes | Short: becomes the page title. |
| `mode` | no | `"exam"` (default) or `"learn"`. Learn mode is for learning with no test: the player drops priority tags, instructor wording and the countdown, and calls the last two pages "Review" and "Quick reference". In learn mode `priority` is not needed, `testDate` (if given) means "finish by", and `sheetPages` is ignored. |
| `refresher` | no | `true` when the student has studied this before (a re-sit, a refresher, "I'm rusty"). Works with either mode. The Plan page opens with a check-in card: the student answers each topic's check-in questions from memory, and topics they still get right are marked "Still know it" and left out of the plan. Lessons open on the Rule instead of the Bridge. Needs `"checkin": true` on at least two questions in every lesson topic (see below). |
| `goal`, `summary` | no | One line each, in the student's words where possible. |
| `testDate` | no | `YYYY-MM-DD`. Turns on the countdown and the day-by-day plan. |
| `busyDays` | no | Dates the plan skips. |
| `format` | no | How the student will be tested, as detected from their materials. |
| `sources` | no | What the course was built from. With an `id`, `unit` and range, questions can cite them: see "Sources and references". Leave it out when the student shared no materials. |
| `flags` | no | Contradictions or doubts in the materials. Shown at the top of the plan as "Check with your instructor." |
| `datasets` | for `sql` | Practice databases for `sql` questions: `{"shop": "CREATE TABLE …; INSERT INTO …;"}`. Each is SQLite SQL that builds a few small tables. Questions name one with `db`, so the data is written once. See `sql` below. |
| `topics` | yes | In teaching order. |
| `sheet` | recommended | Cheat-sheet sections. See "Cheat sheet" below. |
| `sheetPages` | no | `1` or `2`: how many A4 pages the class allows for a cheat sheet, if the materials say. Sets the default for the page toggle (1 if unset). |
| `checklist` | no | Final-run checklist. A sensible default is used if missing. |

## Sources and references

When the student shares materials, list each one in `sources` and give every question a `ref` (where in the materials the rule or fact it tests is taught) or a `beyond` note (it uses something the materials don't cover). The student sees one line under the feedback after answering, such as "Source: **Lecture 5 slides** · slides 8–10", and can open the file to check. `build.py` refuses a question with neither, a `ref` to an unknown source, or a page, slide, question or image number outside the source's range.

```json
"sources": [
  {"id": "ch3",   "name": "Textbook ch. 3",     "unit": "page",     "first": 112, "last": 148},
  {"id": "l5",    "name": "Lecture 5 slides",   "unit": "slide",    "last": 28},
  {"id": "pt",    "name": "Practice test 2025", "unit": "question", "last": 8, "note": "With answer key"},
  {"id": "notes", "name": "Your pasted notes",  "unit": "section",  "sections": ["Chain rule", "Related rates"]},
  {"id": "img",   "name": "Your images",        "unit": "image",    "last": 4},
  {"id": "syl",   "name": "Syllabus", "note": "Topic list only"}
]
```

| Material | `unit` | Range |
|---|---|---|
| PDF, scan, textbook chapter | `page` | `first` and `last`: the page numbers printed on the pages, so a chapter that runs pp. 112–148 is `first: 112, last: 148`. Use the PDF's own page count only when no numbers are printed. |
| Slide deck | `slide` | `last`: the number of slides |
| Practice test, review sheet, problem set | `question` | `last`: the number of questions (or problems) |
| Screenshots and photos | `image` | `last`: how many, numbered in the order the student shared them |
| Pasted text, notes, course site pages | `section` | `sections`: the headings as written. Without headings, use the first few words of each part, so the student can find it with Ctrl+F |

`first` defaults to 1. A source with no `unit` (a syllabus that only lists topics) is shown in the plan but can't be cited.

On a question:

```json
"ref": {"src": "l5", "at": "8-10"}
"ref": [{"src": "pt", "at": 6}, {"src": "l5", "at": 14}]
"ref": {"src": "img", "at": 2, "note": "whiteboard photo of the product rule"}
"ref": {"src": "notes", "at": "Related rates"}
"beyond": "standard Calc 1: your files don't cover linear approximation"
```

- `ref`: one reference or a list. `at` is a number, a range like `"8-10"`, or for `section` sources a heading from `sections`. `note` (optional) is a few words that help find it, mostly for images.
- `ref` points to where the method or fact is taught, not where the question came from: a new question with new numbers still cites the slide that teaches the method. Questions copied from a past test cite its question number.
- `beyond`: one short line saying what the question relies on instead. Use it honestly; it is better than a reference you are not sure of. `build.py` warns when more than a third of questions are `beyond`.
- Use `ref` or `beyond`, never both. Variants share their question's `ref`.
- With no `sources` that have a `unit` (no materials), leave both out.

## Topic

```json
{
  "id": "gas-laws",
  "title": "Gas laws",
  "priority": "certain",
  "summary": "PV = nRT and when to use the combined law.",
  "group": "Ch 5 · Gases",
  "bridge": "...", "rule": "...", "example": "...",
  "traps": ["Using °C instead of K"],
  "questions": [ ... ]
}
```

- `priority` (required in exam mode, leave out in learn mode): `certain` (on the review or stated by the instructor), `likely` (homework, heavy in lectures) or `nice` (mentioned once).
- `bridge`: connects the idea to something the student already knows, using their background.
- `rule`: the rule itself, exact and easy to read: a plain first sentence, key formulas on their own `$$ … $$` lines with each symbol explained, then one idea per bullet. Code details go in a small table or the Example. `build.py` warns when a Rule reads like cheat-sheet notes. `traps` are shown under it.
- `example`: one fully worked example with every step.
- `group` (optional): a heading that topics are listed under, such as a chapter. Use it whenever there are more than about eight topics.
- `brief` (optional): a shared setup for case-style problems (an instructor review question with parts, a mock exam problem). It is shown above the topic's questions, and above each of them in mixed practice. A topic can have only `brief` and `questions`, with no lesson layers.
- `questions`: practice. Question ids must be unique across the whole course.
- `visual` (optional, rare): see "Visuals" below.

## Visuals

Most topics have none. Add one only when SKILL.md's test says words can't do the job. It is data only: the player draws it, in the dark theme and at phone width. It is never on the PDF cheat sheet. One per topic at most.

Every visual has `kind`, `alt` (one or two sentences: what it shows and what to notice; shown as the caption and read by screen readers), optional `layer` (`"rule"`, the default, or `"example"`) and, when the course has sources, `ref` or `beyond` like a question.

**plot**: points and lines on axes. Every number comes from your script, never typed by hand.

```json
"visual": {"kind": "plot", "layer": "example", "equal": true,
  "alt": "8 students by hours studied and practice tests. The circle around (5, 3) holds its 5 nearest: 3 Pass, 2 Fail, so it is Pass.",
  "x": {"min": 0, "max": 8, "label": "Hours studied"}, "y": {"min": -1, "max": 8, "label": "Practice tests"},
  "series": [{"type": "points", "label": "Pass", "points": [[2,4],[3,5],[5,5],[5,0],[6,7]]},
             {"type": "points", "label": "Fail", "points": [[6,2],[7,4],[1,2]]}],
  "marks": [{"type": "point", "at": [5,3], "label": "(5, 3)", "key": "New student"},
            {"type": "circle", "at": [5,3], "r": 3, "key": "Its 5 nearest"}]}
```

- `x`, `y`: `min`, `max`, optional `label` and `step` (gridlines; 12 or fewer).
- `series`: 1 to 4. `points` draws markers (each series gets its own shape and color); `line` joins points in order, so a curve is 30 to 100 computed points. Give each a `label` when there's more than one. 400 points at most in all.
- `marks` (6 at most): `point` (a highlighted [x, y]), `circle` (`at` and radius `r`), `vline` (`x`), `hline` (`y`). Each can have a short `label` drawn on the plot, or `key` shown in the key under it.
- `equal: true` draws one unit the same length on both axes. Required for a `circle` and for anything about distance or angle. The two ranges must be within 4x of each other.

**steps**: an ordered process, 2 to 8 short lines. `"loop": true` adds "then back to step 1" for a cycle.

```json
"visual": {"kind": "steps", "alt": "The four stages of mitosis in order.", "items": ["Prophase: ...", "Metaphase: ...", "Anaphase: ...", "Telophase: ..."]}
```

**timeline**: 2 to 10 dated events in order.

```json
"visual": {"kind": "timeline", "alt": "Key events from 1789 to 1799.", "events": [{"when": "1789", "what": "..."}, {"when": "1793", "what": "..."}]}
```

## Text formatting

Prompts, layers, solutions and sheet bodies accept a small, safe subset of Markdown. Raw HTML is shown as text.

- Paragraphs are separated by a blank line; a single newline is a line break.
- `**bold**`, `*italic*`, `` `code` ``
- Lists: every line of the block starts with `- ` or `1. `
- Tables: every line starts with `|`. A column of numbers is right-aligned with its header.
- Quote: every line starts with `> `
- Formula: a line written as `$$ z = w₀ + w₁x₁ $$` shows on its own, centered and larger. Several in a row stay together. On the PDF cheat sheet they print as plain lines.
- Code block: fenced with three backticks.
- Math: there is no LaTeX. Write powers as x², x⁴ or xⁿ (superscript digits print on the cheat sheet; use x^(n+1) for longer powers), multiplication as × or · (a lone `*` starts italics), and fractions as a/b.

## Question types

Every question has `id`, `type`, `prompt` (not `card`), and `check`, which says where the answer comes from:

- `"code"`: your script computed it. Required for `num`, `table`, `entries`, `code` and `sql` unless the answer is in an instructor key.
- `"key"`: it matches the instructor's answer key. The student sees "From your instructor's key".
- `"source"`: a fact or rule taken from the materials, or standard subject knowledge when there are no materials (most `mcq`, `short`, `order` and `match` questions). Nothing to compute.
- `"self"`: the student marks it (`written` and `card` only). The student sees "You mark this one".

Only `key` and `self` show a label, so questions don't all repeat the same badge.

Optional on any question: `hints`, a list of short nudges revealed one at a time (never the answer), and `"trap": true` to put it in the Weak spots trap drill.

Refresher courses only: `"checkin": true` puts a question in the check-in. Give every lesson topic at least two (topics that are only an instructor review or mock problem, with a `brief` and no `rule`, are exempt and always stay in the plan). Pick questions that show whether the core skill is still there, not the trickiest ones. At least one per topic should be something other than multiple choice, so a lucky guess can't skip a topic. Check-in questions can't be `written` or `card`, because the player has to grade them on the spot. The check-in hides hints and the solution until the student answers, and a topic ends after its first miss or "I don't remember".

Every question except `mcq`, `sql`, `written` and `card` needs a `solution` (worked steps). For `sql` the answer query is shown as the solution; add a `solution` to explain it.

### mcq
```json
{"id":"g1","type":"mcq","check":"source","prompt":"Which unit must temperature be in for PV = nRT?","options":["°C","K","°F"],"answer":1,
 "why":["Celsius has a false zero, so ratios break.","Right. Kelvin starts at absolute zero.","Fahrenheit has the same problem as Celsius."]}
```
`answer` is the index (0 = first). `why` has one entry per option. The player shuffles the options for display (the same way each time for a given question), so write them in any order. It keeps your order when an option says "all of the above", "none of the above", "both", or refers to other options by letter, or when you set `"keepOrder": true`.

### num
```json
{"id":"g2","type":"num","check":"code","prompt":"2.0 mol of gas at 300 K in 10.0 L. Pressure in atm?","answer":4.926,"tol":0.01,"suffix":"atm",
 "traps":[{"value":0.164,"message":"You divided by n instead of multiplying."}],
 "solution":"P = nRT / V = 2.0 × 0.0821 × 300 / 10.0 = **4.93 atm**"}
```
`tol` is an absolute tolerance; `tolPct` a percentage. Default is about ±0.005. `prefix`/`suffix` show units beside the box. The student may type commas, `$`, `%` or parentheses for negatives.

### short
```json
{"id":"g3","type":"short","check":"source","prompt":"Name the law that relates V and T at constant P.","accept":["Charles's law","charles law","re:^charles"],"solution":"**Charles's law**: V/T is constant."}
```
Matching ignores case, extra spaces and a final period. Entries starting with `re:` are regular expressions.

### table
```json
{"id":"g4","type":"table","check":"code","prompt":"Fill in the blanks.","columns":["Quantity","Before","After"],
 "rows":[["Pressure (atm)","1.0",{"answer":2.0}],["Volume (L)","4.0",{"answer":2.0}]],
 "signNote":"Type a minus sign for decreases.","solution":"..."}
```
A cell is plain text, or `{"answer": number, "tol": optional}` for a blank.

### entries
Debit and credit lines (accounting journal entries, or any two-sided ledger). Graded line by line in any order.
```json
{"id":"a1","type":"entries","check":"key","prompt":"Record the sale of 100 shares at $12 (par $1).",
 "accounts":["Cash","Common Stock","APIC","Retained Earnings","Treasury Stock"],
 "answer":[{"account":"Cash","side":"dr","amount":1200},{"account":"Common Stock","side":"cr","amount":100},{"account":"APIC","side":"cr","amount":1100}],
 "alternates":[],
 "traps":[{"account":"Retained Earnings","message":"Issuing stock never touches retained earnings."},{"amount":1200,"message":"Common Stock is recorded at par, not at the price."}],
 "solution":"..."}
```
Always include a few plausible wrong accounts. A trap matches on `account` (optionally with `side`) or on `amount`. `labels` can rename the three columns.

### order
```json
{"id":"o1","type":"order","check":"source","prompt":"Order the steps.","items":["First","Second","Third"],"solution":"..."}
```
Write `items` in the correct order; the player shuffles them.

### match
```json
{"id":"m1","type":"match","check":"source","prompt":"Match each change to its effect.","pairs":[["A went up","Subtract"],["B went down","Add"]],"choices":["Add","Subtract"],"solution":"..."}
```

### code
Runs Python in the student's browser (loaded only when they press Run).
```json
{"id":"c1","type":"code","check":"code","prompt":"Write `total_positive(nums)`.","starter":"def total_positive(nums):\n    return 0\n",
 "tests":[{"call":"total_positive([1, -2, 3])","expect":"4"},{"call":"total_positive([])","expect":"0"}],"solution":"..."}
```
`call` and `expect` are Python expressions compared with `==`. Add `"packages": ["numpy"]` to load numpy, pandas, scipy, scikit-learn, sympy or statsmodels in the student's browser (the first run is slower). With arrays and tables, compare plain values: `round(float(f(x)), 3)` or `.tolist()`. Put any data the task needs inside the starter code.

### sql
Runs SQLite in the student's browser, including inside Claude's viewer (unlike Python). The student sees the tables (columns, row counts and a few sample rows), writes a query, can **Run** it as often as they like without being graded, and **Check** it when ready.
```json
{"id":"q1","type":"sql","check":"code","db":"shop","prompt":"List the names of customers in Boston.","starter":"SELECT ",
 "answer":"SELECT name FROM customers WHERE city = 'Boston';",
 "tweaks":["INSERT INTO customers VALUES (6, 'Fay', 'Boston', '2024-06-01');"],"solution":"Filter rows with WHERE, then keep one column."}
```
- `db` names a course dataset; `setup` adds SQL for this question only (or replaces `db` for a one-off table).
- Grading runs the student's SQL and `answer` on fresh copies of the same data and compares the results, so any correct query passes. Only the last statement's table counts. Column names don't matter, except that columns named like the answer's may come in any order. Numbers are compared to 6 decimal places, so `AVG` results match.
- `ordered` (true/false): whether row order counts. Left out, it's true when the answer ends with `ORDER BY`. Ask for a sort in the prompt when it counts, and break ties (`ORDER BY total DESC, id`): `build.py` refuses an answer whose result depends on how ties fall, and `LIMIT` without `ORDER BY`.
- `tweaks`: SQL that changes the data a little (add a row, change a value). Each one gives a second check on changed data, so a query hard-coded to today's rows (`WHERE id IN (2, 5)`) fails. Give one to every filter, join and aggregate question; `build.py` warns if a tweak doesn't change the answer's result.
- Questions that change data (`INSERT`, `UPDATE`, `DELETE`, `CREATE`): set `verify` to a `SELECT` that shows the changed rows; it runs after the student's SQL and after `answer`, and those results are compared.
- SQLite only. `build.py` runs every dataset, answer, tweak and `verify` in SQLite and refuses ones that fail, so MySQL, PostgreSQL or SQL Server syntax is caught. No `random()` or `'now'` dates: results must not change between runs.
- Keep data small: a few tables, under about 50 rows each, with realistic names and values. The page holds it, and the student reads it.
- A query that runs more than 8 seconds is stopped, and results over 5,000 rows are cut off with a hint about missing join conditions.

### written
```json
{"id":"w1","type":"written","check":"self","prompt":"Explain why ...","model":"A model answer.","rubric":["Mentions X","Contrasts with Y"],"pass":0.67}
```
The student writes, sees the model answer, ticks the rubric points they covered. `pass` is the share of points needed to count as right.

### card
```json
{"id":"f1","type":"card","check":"self","front":"Avogadro's number","back":"**6.022 × 10²³** per mole"}
```

## Variants

Any question can carry `variants`: a list of objects that override fields (usually `prompt`, `answer`, `solution`, `traps`). The student gets a "New numbers" button. Compute every variant in your script, exactly like the main question.

## Cheat sheet

```json
{"title": "Gas laws", "body": "...the two-page version, with a worked mini-example...", "short": "...the same topics, tightened for one page..."}
```

- `body` (required): the section on the two-page sheet. Write it to fill two pages: the rules, a worked mini-example with numbers, and the traps.
- `short` (recommended): the same section tightened for the one-page sheet. Without it, the one-page sheet uses `body`.

Every section appears on both sheets; nothing is ever left out. The student switches between one page and two, and downloads an A4 PDF in two columns. The player uses the largest text that fits. `build.py` runs the same layout and reports how full each version is and whether the text is very large, comfortable, small or very small (for example, "one page, comfortable text, 97% full"). It refuses a version whose text would be too small to read, and warns when the text is very small or a version fills less than 80% of its pages. Don't pass text sizes on to the student. Keep bodies to short paragraphs, lists and small tables, and put the most important sections first.

The PDF prints Latin text in Helvetica plus a built-in symbol font, so write real symbols. These print as they are:

- Greek letters, upper and lower case (θ, Σ, Δ, π, μ, σ, λ …)
- superscripts and subscripts: x², x⁴, xⁿ, x₀, xₙ, a⁻¹
- arrows: → ← ↑ ↓ ↔ ⇒ ⇔ ⇌ ↦
- math: ≤ ≥ ≠ ≈ ≡ ± × ÷ · − √ ∛ ∞ ∫ ∬ ∮ ∂ ∇ ∑ ∏ ∈ ∉ ⊂ ⊆ ∪ ∩ ∀ ∃ ∅ ∝ ∠ ⊥ ∥ ∴ ∘ ⌊ ⌋ ⌈ ⌉ ⟨ ⟩
- ℝ ℕ ℤ ℚ ℂ, ° ℃ ℉, ½ ⅓ ¾ ⅛, ′ ″, ✓ ✗, ■ □ ● ○ ▲ △ ★, en and em dashes

Anything else outside Latin-1 (emoji, Chinese, most other scripts) prints as "?", so avoid it on the sheet. The screen version shows everything.
