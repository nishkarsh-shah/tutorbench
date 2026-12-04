# Course file format

One JSON file per course. `scripts/build.py` checks it and puts it into the player.

## Contents
- Course fields
- Topic fields
- Text formatting
- Question types (mcq, num, short, table, entries, order, match, code, written, card)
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
  "sources": [{"name": "Midterm review.pdf", "note": "Instructor review, 12 questions"}],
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
| `sources` | no | What the course was built from. |
| `flags` | no | Contradictions or doubts in the materials. Shown at the top of the plan as "Check with your instructor." |
| `topics` | yes | In teaching order. |
| `sheet` | recommended | Cheat-sheet sections. See "Cheat sheet" below. |
| `sheetPages` | no | `1` or `2`: how many A4 pages the class allows for a cheat sheet, if the materials say. Sets the default for the page toggle (1 if unset). |
| `checklist` | no | Final-run checklist. A sensible default is used if missing. |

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
- `rule`: the rule itself, short and exact. `traps` are shown under it.
- `example`: one fully worked example with every step.
- `group` (optional): a heading that topics are listed under, such as a chapter. Use it whenever there are more than about eight topics.
- `brief` (optional): a shared setup for case-style problems (an instructor review question with parts, a mock exam problem). It is shown above the topic's questions, and above each of them in mixed practice. A topic can have only `brief` and `questions`, with no lesson layers.
- `questions`: practice. Question ids must be unique across the whole course.

## Text formatting

Prompts, layers, solutions and sheet bodies accept a small, safe subset of Markdown. Raw HTML is shown as text.

- Paragraphs are separated by a blank line; a single newline is a line break.
- `**bold**`, `*italic*`, `` `code` ``
- Lists: every line of the block starts with `- ` or `1. `
- Tables: every line starts with `|`. Number-looking cells are right-aligned.
- Quote: every line starts with `> `
- Code block: fenced with three backticks.
- Math: there is no LaTeX. Write powers as x², x⁴ or xⁿ (superscript digits print on the cheat sheet; use x^(n+1) for longer powers), multiplication as × or · (a lone `*` starts italics), and fractions as a/b.

## Question types

Every question has `id`, `type`, `prompt` (not `card`), and `check`, which says where the answer comes from:

- `"code"`: your script computed it. Required for `num`, `table`, `entries` and `code` unless the answer is in an instructor key.
- `"key"`: it matches the instructor's answer key. The student sees "From your instructor's key".
- `"source"`: a fact or rule taken from the materials, or standard subject knowledge when there are no materials (most `mcq`, `short`, `order` and `match` questions). Nothing to compute.
- `"self"`: the student marks it (`written` and `card` only). The student sees "You mark this one".

Only `key` and `self` show a label, so questions don't all repeat the same badge.

Optional on any question: `hints`, a list of short nudges revealed one at a time (never the answer), and `"trap": true` to put it in the Weak spots trap drill.

Refresher courses only: `"checkin": true` puts a question in the check-in. Give every lesson topic at least two (topics that are only an instructor review or mock problem, with a `brief` and no `rule`, are exempt and always stay in the plan). Pick questions that show whether the core skill is still there, not the trickiest ones. At least one per topic should be something other than multiple choice, so a lucky guess can't skip a topic. Check-in questions can't be `written` or `card`, because the player has to grade them on the spot. The check-in hides hints and the solution until the student answers, and a topic ends after its first miss or "I don't remember".

Every question except `mcq`, `written` and `card` needs a `solution` (worked steps).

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
