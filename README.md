<div align="center">

<img src="docs/logo.svg" alt="Tutorbench logo" width="160">

# Tutorbench

**Turn your own course materials into a personal tutor.**

[![Claude skill](https://img.shields.io/badge/Claude-skill-d97757)](#install)
[![Free skill, no extra cost](https://img.shields.io/badge/skill-free-2ea44f)](#good-to-know)
[![Latest release](https://img.shields.io/github/v/release/nishkarsh-shah/tutorbench?label=release&color=3a8cff)](https://github.com/nishkarsh-shah/tutorbench/releases/latest)
[![MIT licence](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

[Install](#install) · [Ways to start](#ways-to-start) · [Two modes](#two-modes) · [How it works](docs/how-it-works.md) · [Good to know](#good-to-know)

</div>

https://github.com/user-attachments/assets/e3b4715d-cb5d-4e77-93d5-058e20d83c7f

<p align="center"><sub>The demo and screenshots use a small test course.</sub></p>

## What you get

Type `/tutor` in Claude, share what you have for a course (review sheet, slides, notes, a Canvas course, or just its name), and get a private study page with:

- a **day-by-day study plan** up to your test that skips your busy days
- **lessons** for every topic: Bridge → Rule → Example → Practice
- **graded practice** in your test's own format, with hints and fresh numbers
- a **Weak spots** round built from your own mistakes
- a **quick check-in** if you've studied it before, so the plan skips what you still know
- a **cheat sheet** you can download as a real A4 PDF, in one page or two

No server, no accounts, no cost beyond your Claude plan.

## Install

<p align="center"><img src="docs/install-steps.png" alt="Install in three steps: download, add to Claude, type /tutor" width="520"></p>

<a href="https://github.com/nishkarsh-shah/tutorbench/releases/latest/download/tutor.zip"><img src="docs/download.svg" alt="Tutorbench skill: download zip" width="100%"></a>

1. **Download** `tutor.zip` above. Don't unzip it.
2. **Add it to Claude:** in **Settings → Capabilities**, turn on **Create and edit files**. Then go to **Settings → Plugins → Browse plugins**, click **Add**, choose **Upload plugin** and pick the zip.
3. **Start a new chat** and type `/tutor`. Claude asks for your materials and a few quick questions, then sends you a link to your tutor.

**Claude Code:** paste this once and it stays installed for every session.

```text
/plugin install tutor --marketplace nishkarsh-shah/tutorbench
```

<details>
<summary><b>Something not working?</b></summary>

| Problem | Fix |
|---|---|
| `/tutor` isn't recognised | Start a **new** chat. Skills load when a chat begins. |
| No upload option under Plugins | Turn on **Create and edit files** in Settings → Capabilities first. On Team and Enterprise plans an admin may need to allow plugins first. |
| Upload says the file is invalid | Upload the zip itself, not a folder or an unzipped copy. |
| The page can't read my Canvas or textbook site | That needs the Claude in Chrome extension. Without it, attach your files or paste the text instead; both work. |
| The PDF download does nothing | Open the tutor link in a normal browser tab and try again. |
| The Claude Code plugin line fails | Use the zip instead: `unzip -o ~/Downloads/tutor.zip -d ~/.claude/skills` (Windows: `Expand-Archive "$HOME\Downloads\tutor.zip" "$HOME\.claude\skills" -Force`). |

</details>

## Ways to start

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

## The Bridge: built for people new to the subject

Most study tools assume you already speak the subject's language. Tutorbench starts from yours. Every topic opens with a **Bridge**, a short paragraph that ties the new idea to something you already know, then moves through Rule, Example and Practice.

| If you are... | A topic is introduced through... |
|---|---|
| An engineer taking accounting | Conservation and balance: money in, money out |
| A cook taking statistics | Recipes and ratios |
| A nursing student weak at chemistry | Plain everyday language, not jargon |

You describe your background in your own words in the first popup. If there is no honest connection, the Bridge falls back to plain language instead of forcing an analogy.

## Two modes

| | `exam` | `learn` |
|---|---|---|
| For | A test, certification or interview | Learning a subject, no test |
| Topic tags | certain / likely / nice | none |
| Plan | Countdown, skips busy days, saves a weak-spots round | Order of topics, continue button |
| Last two tabs | Weak spots, Cheat sheet | Review, Quick reference |
| Wording | "Check with your instructor" flags | "Worth knowing" notes |

**Studied it before?** Say so and either mode starts with a short check-in on the Plan page. Topics you still know drop out of your plan. Skip it and nothing changes. [More on the check-in](docs/how-it-works.md#the-refresher-check-in)

## Screens

<img src="docs/screens.png" alt="Learn and Practice tabs on a phone, and the downloaded A4 cheat sheet" width="100%">

The page works on phones too, and the cheat sheet downloads as a real A4 PDF with proper symbols.

## Why not just prompt Claude?

| A plain prompt | Tutorbench |
|---|---|
| Fresh page each time, uneven quality | One fixed player, same behaviour every time |
| Answers come from memory | Numeric answers are **computed by script** and checked against any answer key |
| Cheat sheet may run over the page | `build.py` lays the sheet out like the PDF and **refuses** one that won't fit |
| Reads whatever it finds | Read-only course-site rules; never touches open graded work |

Curious how it's built? See [How Tutorbench works](docs/how-it-works.md): the checks behind every course, the ten question types and how the PDF fit is verified.

## Good to know

- **Needs the right Claude setup.** You need a Claude plan with skills and artifacts. Reading Canvas or a textbook site also needs the Claude in Chrome extension; without it, attach your files or paste the text.
- **Progress stays in one browser.** It is saved locally. To move it to another device, download it from About & settings and restore it there.
- **Teaching quality varies.** Claude writes the lessons, so they depend on the model and on how complete your materials are. The build checks cover answers and layout, not how well something is explained.
- **Not for live graded work.** It won't solve open assignments or copy textbook passages.

## Privacy

Your materials are used only to build your tutor, inside your own Claude chat. The tutor is published as a Claude artifact that stays private to you unless you share it. Your answers and progress are saved only in your browser. The page loads fonts and two open-source libraries from public CDNs, and nothing you type is sent to them. Details: [privacy policy](https://github.com/nishkarsh-shah/tutorbench/blob/directory/plugin/PRIVACY.md).

## Credits

Built by Nishkarsh Shah with Claude.

## Licence

MIT. See [LICENSE](LICENSE). The bundled symbol font is a subset of DejaVu Sans under its own free licence ([`tutor/LICENSE-fonts.txt`](tutor/LICENSE-fonts.txt)).
