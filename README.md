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

## Get started in 3 steps

<p align="center"><img src="docs/install-steps.png" alt="Install in three steps: download, add to Claude, type /tutorbench" width="100%"></p>

No coding needed.

**1. Download the skill**
[**⬇ tutorbench.zip**](https://github.com/nishkarsh-shah/tutorbench/raw/main/dist/tutorbench.zip) (about 200 KB). Don't unzip it.

**2. Add it to Claude**

| You use | Do this |
|---|---|
| **Claude** (claude.ai or the desktop app) | Open **Settings → Capabilities → Skills**, click the upload button, choose the zip, and switch it on. |
| **Claude Code** | Paste this into Claude Code and press Enter: <br>`Install the Tutorbench skill from github.com/nishkarsh-shah/tutorbench into ~/.claude/skills, then tell me when it's ready.` |

**3. Start a new chat and type**

```text
/tutorbench
```

That's it. Claude asks for your materials, then a few quick questions, and sends you a link to your tutor.

<details>
<summary><b>Something not working?</b></summary>

| Problem | Fix |
|---|---|
| `/tutorbench` isn't recognised | Start a **new** chat. Skills load when a chat begins. |
| Upload says the file is invalid | Upload the zip itself, not a folder or an unzipped copy. |
| The page can't read my Canvas or textbook site | That needs the Claude in Chrome extension. Without it, attach your files or paste the text instead; both work. |
| The PDF download does nothing | Open the tutor link in a normal browser tab and try again. |
| I'd rather use the terminal | `git clone https://github.com/nishkarsh-shah/tutorbench /tmp/tb && cp -R /tmp/tb/tutorbench ~/.claude/skills/` |

</details>

### Ways to start it

```text
/tutorbench
tb: calc 1 midterm next friday, chapters 2-4
tb: I want to learn AI and data basics, no test
```

Add `tb add: <new files or notes>` later to extend the same course, and `tb help` to see the list.

## How it works

<p align="center"><img src="docs/how-it-works.png" alt="How Tutorbench works: materials, Claude reads, one popup, course written, checked, your tutor" width="100%"></p>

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
