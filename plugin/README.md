![Tutorbench icon](images/logo.png)

# Tutorbench

**Turn your own course materials into a personal study tutor.**

Type `/tutor`, share what you have for a course (a review sheet, syllabus, slides, notes, or just the course name and test date), and Claude builds you a private study page as a Claude artifact. It has:

- a **day-by-day plan** up to your test date that skips your busy days
- **lessons** for each topic: Bridge (links the idea to something you already know), Rule, worked Example, then Practice, with a graph or diagram only where words aren't enough
- **graded practice** in your test's own format: multiple choice, numbers, tables, journal entries, ordering, matching, short and written answers, flashcards, and Python and SQL that run and are checked in the page (other languages are practised with short and written questions)
- a **Weak spots** round built from the questions you got wrong
- a **cheat sheet** you can download as a one- or two-page PDF (US Letter, or A4 if you ask), or get on its own with `tutor sheet: 1p`

Numeric answers are computed by a script, not recalled from memory, and a build check refuses a course with a wrong answer key or a cheat sheet that won't fit its page.

![The Learn and Practice pages on a phone, and the downloaded cheat sheet](images/screens.png)

## Start here

1. Open a **new chat** after installing. An older chat keeps the skills it already loaded.
2. Type `/tutor`, or start a message with `tutor:` followed by your course and test. In Claude Code the command may be listed as `/tutorbench:tutor`.
3. Attach or paste your materials when Claude asks. It then asks at most four short questions (goal, date, your background) in one popup.
4. Claude writes the course, checks it, and publishes it as an artifact that only you can see. Open the link and start with **Plan**.

You need a Claude plan with artifacts and code execution turned on, because the build step runs a Python script.

## Example prompts

```text
tutor: Calc 1 midterm next Friday, chapters 2 to 4. Free response plus a few multiple choice. Weak on limits. Review sheet attached.
```

```text
tutor: Intro psychology exam 2 on the 18th. Here is the study guide my instructor posted: [paste]
```

```text
tutor: Learn SQL basics from scratch, no test. I know Excel well. About two weeks.
```

The first two build an exam tutor. The third has no test, so it builds a learning path instead, with a "Quick reference" in place of the cheat sheet. If you say you've studied a subject before, the tutor opens with a short check-in and leaves out the topics you still know.

Later, `tutor add: <new files or notes>` extends the same course and keeps your progress, and `tutor help` lists the options.

## What it runs, reads and sends

**While building your tutor (in your Claude chat):**

- Claude reads the files, text and links you give it.
- If you name a course website (such as Canvas) and you have the Claude in Chrome extension, Claude reads that site in your own browser, with your sign-in, **read-only**: it never submits anything, never starts a quiz and never types a password. Without the extension it asks you for files instead.
- It runs Python scripts from this plugin: `scripts/build.py` and `scripts/sheetfit.py` check the course and put it into the page template, and `scripts/sheetpdf.py` draws the cheat sheet PDF for `tutor sheet:`. They use only the Python standard library and make no network requests.
- It publishes the finished page as a private artifact in your Claude account.

**When you use the tutor page:**

- Your answers and progress are saved only in your browser (local storage). You can download a copy or restore it from **About & settings**.
- The page loads fonts from `fonts.googleapis.com` and `fonts.gstatic.com`.
- The first time you download the cheat sheet, it loads the jsPDF library from `cdnjs.cloudflare.com`.
- The first time you run a code question, it loads Python (Pyodide) and any packages the question needs, such as numpy, from `cdn.jsdelivr.net`.
- The first time you run a SQL question, it loads SQLite (sql.js) from `cdnjs.cloudflare.com`. Your queries run in your browser and are not sent anywhere.
- Nothing is sent to the author of Tutorbench or to any other server.

## What's inside

- `skills/tutor/SKILL.md`: the instructions Claude follows.
- `skills/tutor/references/`: the course file format, how to read course sites, and what to do when something is missing.
- `skills/tutor/scripts/`: `build.py`, `sheetfit.py` and `pdf_metrics.json` (font widths used to check that the cheat sheet fits).
- `skills/tutor/assets/player.html`: the fixed page template. It includes a small subset of the DejaVu Sans font, stored as base64 text, so math symbols print in the PDF. The font's free licence is in `LICENSE-fonts.txt`.

No hooks, no MCP servers, no background processes.

## Good to know

- **Built for studying, not for graded work.** It won't solve homework or quizzes that are still open for credit, and it won't copy textbook passages.
- **Claude can make mistakes.** Check anything high-stakes against your own course materials. Dates and test details are best guesses until your instructor confirms them.
- **Progress stays in one browser** unless you download it and restore it elsewhere.

## Troubleshooting

| Problem | What to do |
|---|---|
| `/tutor` does nothing | Start a new chat, then try again. You can also start a message with `tutor:`. |
| Claude can't read your course site | Install Claude in Chrome and sign in to the site, or attach the files instead. |
| The build step fails | Make sure code execution is turned on in your Claude settings. |
| A progress file won't load | It only loads into the same course it was saved from. |
| Something else | Open an issue: https://github.com/nishkarsh-shah/tutorbench/issues |

## Privacy

Tutorbench doesn't collect, store or send your data. Full details: [PRIVACY.md](PRIVACY.md).

## More

Source and full documentation: https://github.com/nishkarsh-shah/tutorbench

MIT licensed. Made by Nishkarsh Shah.
