<div align="center">

# Tutorbench

**Turn your own course materials into a personal tutor, built and published by Claude.**

![Claude skill](https://img.shields.io/badge/Claude-skill-d97757)
![Python](https://img.shields.io/badge/python-3-3776ab)
![Dependencies](https://img.shields.io/badge/dependencies-none-2ea44f)
![Status](https://img.shields.io/badge/status-college%20project-8957e5)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

<img src="docs/home-exam.png" alt="Tutorbench study plan" width="760">

<sub>A tutor generated from a one-line prompt. Screenshots are from small test courses.</sub>

</div>

## What it does

Type `/tutorbench` in Claude, hand over whatever you have (review sheet, slides, a Canvas course, or just a course name), and get a private web page with:

- a **day-by-day study plan** that skips your busy days
- **layered lessons** per topic: Bridge → Rule → Example → Practice
- **graded practice** in the test's own format, with hints and "new numbers"
- a **final run** built from your own mistakes
- a **cheat sheet** you can download as a real A4 PDF, in one page or two

It is a Claude skill: a folder of instructions, scripts and a fixed page template. No server, no accounts, no cost beyond your Claude plan.

## How it works

```mermaid
flowchart LR
    A[Your materials<br/>files, Canvas, textbook site] --> B[Claude reads and scopes]
    B --> C[One popup for the gaps<br/>goal, date, background]
    C --> D[Claude writes course.json<br/>answers computed by script]
    D --> E{build.py<br/>validates}
    E -- errors --> D
    E -- ok --> F[tutor.html<br/>fixed player + course]
    F --> G[Published as a<br/>Claude artifact]
```

Claude writes the **content**. A fixed, tested **player** handles the plan, grading, progress and PDF. That split keeps every course looking and behaving the same.

## Two modes

| | `exam` | `learn` |
|---|---|---|
| For | A test, certification or interview | Learning a subject, no test |
| Topic tags | certain / likely / nice | none |
| Plan | Countdown, skips busy days, saves a final run | Order of topics, continue button |
| Last two tabs | Final run, Cheat sheet | Review, Quick reference |
| Wording | "Check with your instructor" flags | "Worth knowing" notes |

<details>
<summary><b>See more screens</b></summary>

| Practice | Cheat sheet | Learn mode |
|---|---|---|
| <img src="docs/practice.png" width="300"> | <img src="docs/cheat-sheet.png" width="300"> | <img src="docs/home-learn.png" width="300"> |

**Downloaded PDF (A4, two columns, real symbols)**

<img src="docs/pdf-page1.png" width="420">

</details>

## Why not just prompt Claude?

| A plain prompt | Tutorbench |
|---|---|
| Fresh page each time, uneven quality | One fixed player, same behaviour every time |
| Answers come from memory | Numeric answers are **computed by script** and checked against any answer key |
| Cheat sheet may run over the page | `build.py` lays the sheet out like the PDF and **refuses** one that won't fit |
| Reads whatever it finds | Read-only course-site rules; never touches open graded work |
| Starts over to update | `tb update` rebuilds from the saved `course.json` |

## Install

**Claude Code**

```bash
unzip dist/tutorbench.zip -d ~/.claude/skills/
```

**Claude (web or desktop)**: Settings → Capabilities → Skills → upload `dist/tutorbench.zip`.

Start a new session afterwards, since skills load at session start.

## Use

```text
/tutorbench
tb: calc 1 midterm next friday, chapters 2-4
```

| Command | What it does |
|---|---|
| `/tutorbench` or `tb` | Starts a tutor. It works out new vs update by itself |
| `tb add: <materials>` | Adds materials to an existing tutor |
| `tb update` | Rebuilds with the latest skill, content unchanged |
| `tb update learn` / `exam` | Same, and switches the mode |
| `tb help` | Lists the commands |

Order of work: materials first (files can't go through a popup) → Claude reads them → one question popup for only what's still unknown.

## What's inside

```text
tutorbench/
├── SKILL.md                  # the instructions Claude follows
├── assets/player.html        # the fixed page template
├── scripts/
│   ├── build.py              # validates course.json, builds tutor.html
│   ├── sheetfit.py           # Python port of the PDF layout
│   └── pdf_metrics.json      # font metrics used by the port
└── references/
    ├── course-format.md      # every field and question type
    ├── sources.md            # Canvas, LMS and textbook-site rules
    └── edge-cases.md         # what to do when something is missing
```

**Ten question types:** multiple choice, number, short answer, table, journal entries, ordering, matching, code (Python in the browser, with numpy and pandas), written, flashcard.

<details>
<summary><b>What <code>build.py</code> refuses to build</b></summary>

- a wrong option index or a missing solution
- debits and credits that don't balance
- blank table cells with no answer
- computed question types not marked as computed or keyed
- duplicate ids
- a cheat sheet that can't fit its page at a readable size

</details>

<details>
<summary><b>How the PDF fit is verified</b></summary>

The page counts from `sheetfit.py` were compared with the browser's jsPDF output at all 33 text sizes on a symbol-heavy test sheet, and matched. Symbols come from an embedded subset of DejaVu Sans, so θ, ∞, ∫, ≤ and x⁴ print as themselves.

</details>

## Limitations

- Built and tested by one person on a handful of courses (calculus, intro psychology, a learn-mode data course). No real-student study yet.
- Needs a Claude plan with skills and artifacts. Reading Canvas or textbook sites needs Claude in Chrome; without it, you attach files or paste text.
- Progress is saved in the browser only.
- It does not solve open graded work and does not copy textbook passages.
- Claude writes the lesson text, so quality varies with the model; the checks cover answers and layout, not teaching quality.

## Roadmap

- [ ] Baseline test: skill vs plain prompt on the same materials
- [ ] A trial with real students
- [ ] Spaced review for learn mode
- [ ] Shareable course export

## Licence

MIT. The bundled symbol font is a subset of DejaVu Sans under its own free licence ([`tutorbench/LICENSE-fonts.txt`](tutorbench/LICENSE-fonts.txt)).
