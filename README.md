<div align="center">

<img src="docs/logo.svg" alt="Tutorbench logo" width="160">

# Tutorbench

**Turn your own course materials into a personal tutor.**

[![Claude skill](https://img.shields.io/badge/Claude-skill-d97757)](#install)
[![Free skill, no extra cost](https://img.shields.io/badge/skill-free-2ea44f)](#good-to-know)
[![Latest release](https://img.shields.io/github/v/release/nishkarsh-shah/tutorbench?label=release&color=3a8cff)](https://github.com/nishkarsh-shah/tutorbench/releases/latest)
[![MIT licence](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

[The Bridge](#the-bridge-built-for-people-new-to-the-subject) · [Install](#install) · [Ways to start](#ways-to-start) · [Two modes](#two-modes) · [How it works](docs/how-it-works.md) · [Good to know](#good-to-know)

</div>

https://github.com/user-attachments/assets/b8d5f894-6cc3-493e-ab6b-127e57375924

<p align="center"><sub>The demo and screenshots use a small test course.</sub></p>

## What you get

Type `/tutor` in Claude, share what you have for a course (review sheet, slides, notes, a Canvas course, or just its name), and get a private study page with:

- a **day-by-day study plan** up to your test that skips your busy days
- **lessons** for every topic: Bridge → Rule → Example → Practice
- **graded practice** in your test's own format, with hints and fresh numbers
- **sources you can check**: when you share materials, every answer shows the slide, page or question it's based on, or says when it goes beyond them
- a **Weak spots** round built from your own mistakes
- a **quick check-in** if you've studied it before, so the plan skips what you still know
- a **cheat sheet** you can download as a real A4 PDF, in one page or two

No server, no accounts, no cost beyond your Claude plan.

## The Bridge: built for people new to the subject

<table>
<tr>
<td width="46%">

Most study tools assume you already speak the subject's language. Tutorbench starts from yours. Every topic opens with a **Bridge**: a short paragraph that ties the new idea to something you already know, before the Rule, Example and Practice.

<sub>**Engineer taking accounting** → conservation and balance<br>**Cook taking statistics** → recipes and ratios<br>**Nursing student weak at chemistry** → plain everyday language</sub>

</td>
<td width="54%"><img src="docs/bridge.png" alt="A Tutorbench lesson open on its Bridge: a calculus limit explained as reading a gauge"></td>
</tr>
</table>

You describe your background in your own words in the first popup. If there is no honest connection, the Bridge falls back to plain language instead of forcing an analogy.

<p align="center"><img src="docs/divider.svg" alt="" width="760"></p>

## Install

<p align="center"><img src="docs/install-steps.png" alt="Install in three steps: download, add to Claude, type /tutor" width="520"></p>

<a href="https://github.com/nishkarsh-shah/tutorbench/releases/latest/download/tutor.zip"><img src="docs/download.svg" alt="Tutorbench skill: download zip" width="100%"></a>

1. **Download** `tutor.zip` above. Don't unzip it.
2. **Add it to Claude:** in **Settings → Capabilities**, turn on **Create and edit files**. Then go to **Settings → Plugins → Browse plugins**, click **Add**, choose **Upload plugin** and pick the zip.
3. **Start a new chat** and type `/tutor`. Claude asks for your materials and a few quick questions, then sends you a link to your tutor.

> [!NOTE]
> **Using Claude Code?** Run this once in a terminal (not inside a Claude session). It needs Claude Code 2.1.292 or later: check with `claude --version`, and run `claude update` if it's older.

```bash
claude plugin install tutor --marketplace nishkarsh-shah/tutorbench
```

Start a new Claude Code session and type `/tutor:tutor`. Claude Code puts the plugin's name in front, so plain `/tutor` won't appear. You can also start a message with `tutor:`.

<details>
<summary>Other ways to install in Claude Code</summary>

**Inside a Claude Code session** (2.1.275 or later), paste this exactly as written, with no space after the `/`:

```text
/plugin install tutor --marketplace nishkarsh-shah/tutorbench
```

This doesn't install straight away. Claude Code asks you to confirm the marketplace, then opens the plugin's panel. Choose **Install for you** there. If the summary says a reload is needed, run `/reload-plugins`.

**If the one-line command isn't available**, run these two lines in a terminal instead:

```bash
claude plugin marketplace add nishkarsh-shah/tutorbench
claude plugin install tutor@tutorbench
```

</details>

Stuck? See the fixes under [Good to know](#good-to-know).

## Ways to start

> [!TIP]
> **The more you share, the better your tutor.** A review sheet, the syllabus, slides or an old quiz turn generic questions into ones from your own course, and you get fewer follow-up questions.

Typing `/tutor` on its own works (`/tutor:tutor` if you installed the Claude Code plugin): Claude asks for the rest. Or say it all in one message:

<p align="center"><img src="docs/prompt-card.png" width="720" alt="An example prompt with each part labelled: course and test, date, topics, format, weak spots, time and busy days, materials"></p>

```text
tutor: Calc 1 midterm next Friday, chapters 2-4. Free response plus a few multiple choice. Weak on limits and implicit differentiation. 45 minutes a day, busy Wednesday. Review sheet and two old quizzes attached.
```

No test? Just say what you want to learn:

```text
tutor: Learn AI and data basics from scratch. No test. I know a little Python. About three weeks.
```

Mention it if you've studied the subject before. [Why each part matters](docs/how-it-works.md#what-to-tell-it)

Later, `tutor add: <new files or notes>` extends the same course, and `tutor help` lists the options.

<p align="center"><img src="docs/divider.svg" alt="" width="760"></p>

## Two modes

| | `exam` | `learn` |
|---|---|---|
| For | A test, certification or interview | Learning a subject, no test |
| Topic tags | certain / likely / nice | none |
| Plan | Countdown, skips busy days, saves a weak-spots round | Order of topics, continue button |
| Last two tabs | Weak spots, Cheat sheet | Review, Quick reference |
| Wording | "Check with your instructor" flags | "Worth knowing" notes |

> [!NOTE]
> **Studied it before?** Say so and either mode starts with a short check-in on the Plan page. Topics you still know drop out of your plan. Skip it and nothing changes. [More on the check-in](docs/how-it-works.md#the-refresher-check-in)

## Screens

<img src="docs/screens.png" alt="Learn and Practice tabs on a phone, and the downloaded A4 cheat sheet" width="100%">

The page works on phones too, and the cheat sheet downloads as a real A4 PDF with proper symbols.

## Why not just prompt Claude?

| A plain prompt | Tutorbench |
|---|---|
| ✗ Fresh page each time, uneven quality | ✓ One fixed player, same behaviour every time |
| ✗ Answers come from memory | ✓ Numeric answers are **computed by script** and checked against any answer key |
| ✗ No way to check where an answer came from | ✓ Each answer shows **the slide or page** it uses, and the build refuses one that cites a page your file doesn't have |
| ✗ Cheat sheet may run over the page | ✓ `build.py` lays the sheet out like the PDF and **refuses** one that won't fit |
| ✗ Reads whatever it finds | ✓ Read-only course-site rules; never touches open graded work |

Curious how it's built? See [How Tutorbench works](docs/how-it-works.md): the checks behind every course, the ten question types and how the PDF fit is verified.

<p align="center"><img src="docs/divider.svg" alt="" width="760"></p>

## Good to know

> [!IMPORTANT]
> **Built for studying, not for graded work.** It won't solve open assignments or copy textbook passages.

- **Needs the right Claude setup.** You need a Claude plan with skills and artifacts. Reading Canvas or a textbook site also needs the Claude in Chrome extension; without it, attach your files or paste the text.
- **Progress stays in one browser.** It is saved locally. To move it to another device, download it from About & settings and restore it there.
- **Teaching quality varies.** Claude writes the lessons, so they depend on the model and on how complete your materials are. The build checks cover answers and layout, not how well something is explained.

<details>
<summary><b>Something not working?</b></summary>

| Problem | Fix |
|---|---|
| `/tutor` isn't recognised | Start a **new** chat. Skills load when a chat begins. |
| No upload option under Plugins | Turn on **Create and edit files** in Settings → Capabilities first. On Team and Enterprise plans an admin may need to allow plugins first. |
| Upload says the file is invalid | Upload the zip itself, not a folder or an unzipped copy. |
| The page can't read my Canvas or textbook site | That needs the Claude in Chrome extension. Without it, attach your files or paste the text instead; both work. |
| The PDF download does nothing | Open the tutor link in a normal browser tab and try again. |
| In a Claude Code session, `/plugin install …` opens the plugin panel | That's expected: choose **Install for you** in the panel. If the panel doesn't show tutor, close it and run the terminal command at the top of [Install](#install) instead. |
| In Claude Code, `/tutor` isn't recognised after a plugin install | Type `/tutor:tutor`, or start your message with `tutor:`. If neither works, start a new session or run `/reload-plugins`. |
| The Claude Code plugin install fails | Use the zip instead: `unzip -o ~/Downloads/tutor.zip -d ~/.claude/skills` (Windows: `Expand-Archive "$HOME\Downloads\tutor.zip" "$HOME\.claude\skills" -Force`). Installed this way, the command is `/tutor`. |

</details>

## Privacy

Your materials are used only to build your tutor, inside your own Claude chat. The tutor is published as a Claude artifact that stays private to you unless you share it. Your answers and progress are saved only in your browser. The page loads fonts and two open-source libraries from public CDNs, and nothing you type is sent to them. Details: [privacy policy](https://github.com/nishkarsh-shah/tutorbench/blob/directory/plugin/PRIVACY.md).

## Credits

Built by Nishkarsh Shah with Claude.

## Licence

MIT. See [LICENSE](LICENSE). The bundled symbol font is a subset of DejaVu Sans under its own free licence ([`tutor/LICENSE-fonts.txt`](tutor/LICENSE-fonts.txt)).
