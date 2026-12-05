<div align="center">

<img src="docs/logo.svg" alt="Tutorbench logo" width="88">

# Tutorbench

**Turn your own course materials into a personal tutor.**

![Claude skill](https://img.shields.io/badge/Claude-skill-d97757)
![Python](https://img.shields.io/badge/python-3-3776ab)
![Dependencies](https://img.shields.io/badge/dependencies-none-2ea44f)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

<a href="docs/tutorbench-demo.mp4"><img src="docs/demo-poster.png" alt="Play the Tutorbench demo video" width="760"></a>

<sub>▶ <a href="docs/tutorbench-demo.mp4">Watch the demo (42 seconds)</a> · The demo and screenshots use a small test course.</sub>

</div>

## What it does

Type `/tutor` in Claude, hand over whatever you have (review sheet, slides, a Canvas course, or just a course name), and get a private web page with:

- a **day-by-day study plan** that skips your busy days
- **layered lessons** per topic: Bridge → Rule → Example → Practice
- **graded practice** in the test's own format, with hints and "new numbers"
- a **Weak spots** round built from your own mistakes
- a **quick check-in** if you've studied it before, so the plan skips what you still know
- a **cheat sheet** you can download as a real A4 PDF, in one page or two
- an **About & settings** panel: download or restore your progress, plus honest notes on how to use it

<p align="center"><img src="docs/home-exam.png" alt="Tutorbench study plan" width="760"></p>

It is a Claude skill: a folder of instructions, scripts and a fixed page template. No server, no accounts, no cost beyond your Claude plan.

## The Bridge: built for people new to the subject

Most study tools assume you already speak the subject's language. Tutorbench starts from yours. Every topic opens with a **Bridge**, a short paragraph that ties the new idea to something you already know, then moves through Rule, Example and Practice.

| If you are... | A topic is introduced through... |
|---|---|
| An engineer taking accounting | Conservation and balance: money in, money out |
| A cook taking statistics | Recipes and ratios |
| A nursing student weak at chemistry | Plain everyday language, not jargon |

You describe your background in your own words in the first popup. If there is no honest connection, the Bridge falls back to plain language instead of forcing an analogy.

## Get started in 3 steps

<p align="center"><img src="docs/install-steps.png" alt="Install in three steps: download, add to Claude, type /tutor" width="520"></p>

**1. Download the skill**

<a href="https://github.com/nishkarsh-shah/tutorbench/raw/main/dist/tutor.zip"><img src="docs/download.svg" alt="Tutorbench skill: download zip" width="100%"></a>

**2. Add it to Claude**

- **Claude app** (claude.ai or desktop): open **Settings → Plugins**, upload `tutor.zip` as it is (don't unzip it), and make sure it's switched on.
- **Claude Code**: paste this line. It installs once and stays installed for every future session.

  ```text
  /plugin install tutor --marketplace nishkarsh-shah/tutorbench
  ```

**3. Start a new chat and type**

```text
/tutor
```

Claude asks for your materials, then a few quick questions, and sends you a link to your tutor.

<details>
<summary><b>Something not working?</b></summary>

| Problem | Fix |
|---|---|
| `/tutor` isn't recognised | Start a **new** chat. Skills load when a chat begins. |
| No upload option under Plugins | Make sure code execution and file creation is switched on in your settings. On Team and Enterprise plans an admin may need to allow skills first. |
| Upload says the file is invalid | Upload the zip itself, not a folder or an unzipped copy. |
| The page can't read my Canvas or textbook site | That needs the Claude in Chrome extension. Without it, attach your files or paste the text instead; both work. |
| The PDF download does nothing | Open the tutor link in a normal browser tab and try again. |
| The Claude Code plugin line fails | Use the zip instead: `unzip -o ~/Downloads/tutor.zip -d ~/.claude/skills` (Windows: `Expand-Archive "$HOME\Downloads\tutor.zip" "$HOME\.claude\skills" -Force`). |

</details>

### Ways to start it

Typing `/tutor` on its own works: Claude asks for the rest. The more you say up front, the better the tutor and the fewer questions you get. Cover these:

| Tell it | Why it matters |
|---|---|
| The course and the test (or "no test") | Sets the mode and the countdown |
| The date | Builds the day-by-day plan |
| The format: multiple choice, free response, tables, code | Practice mirrors the real test |
| What you find hard | Those topics get extra questions |
| Whether you've studied it before | Turns on the refresher check-in |
| Time per day and busy days | The plan skips them |
| Your real materials: review sheet, slides, old quizzes | Questions come from your course, not generic ones |

```text
tutor: Calc 1 midterm next Friday, chapters 2-4. Free response plus a few multiple choice. Weak on limits and implicit differentiation. 45 minutes a day, busy Wednesday. Review sheet and two old quizzes attached.
```

```text
tutor: Learn AI and data basics from scratch. No test. I know a little Python. About three weeks.
```

Later, `tutor add: <new files or notes>` extends the same course, and `tutor help` lists the options.

## How it works

<p align="center"><img src="docs/how-it-works.png" alt="How Tutorbench works: share materials, Claude reads them, one popup, course written, build.py checks it, your tutor is published" width="440"></p>

Claude writes the **content**. A fixed, tested **player** handles the plan, grading, progress and PDF. That split keeps every course looking and behaving the same.

## Two modes

| | `exam` | `learn` |
|---|---|---|
| For | A test, certification or interview | Learning a subject, no test |
| Topic tags | certain / likely / nice | none |
| Plan | Countdown, skips busy days, saves a weak-spots round | Order of topics, continue button |
| Last two tabs | Weak spots, Cheat sheet | Review, Quick reference |
| Wording | "Check with your instructor" flags | "Worth knowing" notes |

**Refresher switch.** If you say you've studied the subject before (a re-sit, "I'm rusty", "took it last year"), either mode gets a short check-in on the Plan page. You answer a few questions per topic from memory. Topics you still know are marked and left out of your plan, and lessons open on the Rule instead of the Bridge. Skip the check-in and nothing changes. Leave the switch off and you never see it.

### Screens

<img src="docs/screens.png" alt="Learn and Practice tabs on a phone, and the downloaded A4 cheat sheet" width="100%">

The page works on phones too, and the cheat sheet downloads as a real A4 PDF with proper symbols.

## Why not just prompt Claude?

| A plain prompt | Tutorbench |
|---|---|
| Fresh page each time, uneven quality | One fixed player, same behaviour every time |
| Answers come from memory | Numeric answers are **computed by script** and checked against any answer key |
| Cheat sheet may run over the page | `build.py` lays the sheet out like the PDF and **refuses** one that won't fit |
| Reads whatever it finds | Read-only course-site rules; never touches open graded work |

## What's inside

```text
tutor/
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
- a refresher course without check-in questions in every lesson topic

It also warns about cheat-sheet characters the PDF can't print.

</details>

<details>
<summary><b>How the PDF fit is verified</b></summary>

Text is measured with the standard Helvetica widths and no kerning, the same way it is drawn, so `sheetfit.py` and the player agree exactly. Their page counts were compared at all 33 text sizes, for one page and two, on a long symbol-heavy test sheet, and matched. Symbols come from an embedded subset of DejaVu Sans, so θ, ∞, ∫, ≤, f′ and x⁴ print as themselves, in the right place.

</details>

## Limitations

- **Needs the right Claude setup.** You need a Claude plan with skills and artifacts. Reading Canvas or a textbook site also needs the Claude in Chrome extension; without it, attach your files or paste the text.
- **Progress stays in one browser.** It is saved locally. To move it to another device, download it from About & settings and restore it there.
- **Teaching quality varies.** Claude writes the lessons, so they depend on the model and on how complete your materials are. The build checks cover answers and layout, not how well something is explained.
- **Not for live graded work.** It won't solve open assignments or copy textbook passages.

## Licence

MIT. The bundled symbol font is a subset of DejaVu Sans under its own free licence ([`tutor/LICENSE-fonts.txt`](tutor/LICENSE-fonts.txt)).
