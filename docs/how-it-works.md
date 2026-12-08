# How Tutorbench works

[← Back to the README](../README.md)

<p align="center"><img src="how-it-works.png" alt="How Tutorbench works: share materials, Claude reads them, one popup, course written, build.py checks it, your tutor is published" width="440"></p>

Claude writes the **content**: the plan, the lessons, the questions and the cheat sheet, as one `course.json` file. A fixed, tested **player** (`assets/player.html`) handles everything else: the plan, grading, progress, the check-in and the PDF. That split keeps every course looking and behaving the same, whatever the subject.

Before anything is published, `build.py` checks the course and refuses to build one with mistakes it can catch.

## What to tell it

Each part of your first message changes what you get:

| Tell it | Why it matters |
|---|---|
| The course and the test (or "no test") | Sets the mode and the countdown |
| The date | Builds the day-by-day plan |
| The format: multiple choice, free response, tables, code | Practice mirrors the real test |
| What you find hard | Those topics get extra questions |
| Whether you've studied it before | Turns on the refresher check-in |
| Time per day and busy days | The plan skips them |
| Your real materials: review sheet, slides, old quizzes | Questions come from your course, not generic ones |

## Where each answer comes from

When you share materials, every question is tied to them. After you answer, a line under the explanation shows the source, such as "Source: **Lecture 5 slides** · slides 8–10" or "**Practice test 2025** · question 6", so you can open the file and check. Questions can still be new, with new numbers: the source points to where the method they test is taught.

When a question needs something your materials don't cover, it says so instead, in amber: "Not from your materials · standard Calc 1". The Plan page lists every file the course used and how many questions go beyond them.

Pasted notes are cited by their headings, screenshots and photos by number in the order you shared them, and textbook chapters by the page numbers printed on the pages. A course built with no materials shows no sources. It says once, at the top of the plan, that it was built from general knowledge.

The check catches references that don't exist. It can't prove a page says what an answer claims, which is why you see the source and can look.

## The refresher check-in

When you say you've studied a subject before (a re-sit, "I'm rusty", "took it last year"), the course turns on the refresher switch. It works in both modes:

- The Plan page opens with a short check-in: a few questions per topic, answered from memory, with no hints.
- A topic counts as "still known" only if you get every one of its check-in questions right.
- Known topics are tagged, moved to the end of the list and left out of the day-by-day plan.
- Lessons open on the Rule instead of the Bridge, since you've seen the basics.
- You can skip the check-in or retake it. Skipping changes nothing, and with the switch off you never see it.

## Eleven question types

Multiple choice, number, short answer, table, journal entries, ordering, matching, Python code, SQL, written, and flashcard.

- **Python code** runs in your browser, with numpy and pandas, and is graded by tests.
- **SQL** runs on a small practice database in your browser (SQLite), including inside Claude's viewer. You can see the tables, run a query as often as you like without being graded, then check it. Any query that gives the right result passes, and a second check on slightly changed data catches answers hard-coded to the rows you can see.
- **Other languages** (Java, C++, R and so on) have no runner in the page, so they're practised with short-answer, ordering, multiple-choice and written questions about real code.

Numeric answers are computed by a script, not recalled from memory, and checked against any answer key in your materials.

## How lessons are written

Each topic is a Bridge, a Rule, a worked Example and Practice. The Rule is written to be read, not crammed: one plain sentence saying what it does, key formulas on their own lines with each symbol explained, then one idea per bullet. Library and code details go in a small table or the Example. Squeezing everything onto a page is left to the cheat sheet.

## Graphs and diagrams, only when needed

Most lessons are text, tables and worked examples. A topic gets a visual only when you need to see something words can't show well: the shape of a graph, points and distances, or a long fixed order like a cycle or a timeline. There are three kinds: a plot, numbered steps and a timeline. The numbers in a plot come from the same script as the answers. Each one has a short description under it, works on phones, and is left off the PDF cheat sheet. Visuals are rare by design, so building a tutor doesn't use much more of your Claude plan.

## What `build.py` refuses to build

- a wrong option index or a missing solution
- debits and credits that don't balance
- blank table cells with no answer
- computed question types not marked as computed or keyed
- duplicate ids
- a cheat sheet that can't fit its page at a readable size
- a refresher course without check-in questions in every lesson topic
- a question that doesn't say where it comes from, or cites a file, page, slide or question that isn't in your materials
- a visual without a description, with points outside its axes, or with a distance circle on stretched axes
- a SQL question whose answer doesn't run in SQLite, uses random values or today's date, or gives a result that depends on how ties happen to fall

It also warns about cheat-sheet characters the PDF can't print, and about Rules that read like cheat-sheet notes.

## How the PDF fit is verified

Text is measured with the standard Helvetica widths and no kerning, the same way it is drawn, so `sheetfit.py` and the player agree exactly. Their page counts were compared at all 33 text sizes, for one page and two, on a long symbol-heavy test sheet, and matched. Symbols come from an embedded subset of DejaVu Sans, so θ, ∞, ∫, ≤, f′ and x⁴ print as themselves, in the right place.

## What's inside

```text
tutor/
├── SKILL.md                  # the instructions Claude follows
├── assets/player.html        # the fixed page template
├── scripts/
│   ├── build.py              # validates course.json, builds tutor.html
│   ├── sheetfit.py           # Python port of the PDF layout
│   ├── sheetpdf.py           # draws that layout as a PDF, for tutor sheet:
│   ├── update_check.py       # one check for a newer Tutorbench
│   └── pdf_metrics.json      # font metrics used by the port
└── references/             # read only when a build needs them
    ├── course-format.md      # course fields and the common question types
    ├── code.md               # Python code questions
    ├── sql.md                # SQL courses and questions
    ├── visuals.md            # when and how to add a graph or diagram
    ├── refresher.md          # check-in questions for refresher courses
    ├── minimal.md            # building from just a course name
    ├── sheet-only.md         # tutor sheet: a cheat sheet PDF on its own
    ├── commands.md           # tutor help and tutor update
    ├── sources.md            # Canvas, LMS and textbook-site rules
    └── edge-cases.md         # what to do when something is missing
```

`SKILL.md` holds only what every build needs. Everything else sits in `references/`, and the skill reads a file only when the course uses it, so a typical build loads less text.

## What the page loads

The tutor page is a single file. It loads its fonts from Google Fonts, the PDF library (jsPDF) and SQLite for SQL questions (sql.js) from cdnjs, and Python for code questions (Pyodide) from jsDelivr. Nothing you type is sent to them: your answers and progress stay in your browser.
