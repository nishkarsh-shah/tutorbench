# Privacy policy

Effective date: 8 December 2026

This policy covers Tutorbench, a skill and plugin for Claude made by Nishkarsh Shah.

## What Tutorbench is

Tutorbench is a set of written instructions (`SKILL.md` and reference files), Python scripts that run in your Claude session, and a fixed web page template. Claude uses them to build a study page from your course materials and publish it as a Claude artifact in your account. Tutorbench has no servers, accounts, hooks, MCP servers or connectors of its own.

## Data the author collects

None. The author of Tutorbench never receives anything you type, upload or answer. There is no analytics, tracking, advertising or telemetry.

## While Claude builds your tutor

- **Your materials.** Claude reads the files, text and links you share in the chat. That happens inside Claude, under Anthropic's privacy policy.
- **Course websites.** Only if you name a site and have the Claude in Chrome extension, Claude reads that site in your own browser using your existing sign-in. It only reads: it never submits forms, starts quizzes, or types passwords, and it asks before downloading files.
- **Scripts.** `build.py` and `sheetfit.py` check the course and build the page, and `sheetpdf.py` makes the cheat sheet PDF for `tutor sheet:`. They run in your Claude session, use only the Python standard library, and make no network requests.
- **Update check.** The version downloaded from GitHub also includes `update_check.py`. After building, and when you type `tutor update`, it makes one request to GitHub's public release feed (github.com) for the latest version number. Nothing about you or your course is sent. GitHub sees a standard web request, as with any website.
- **Publishing.** The finished page is published as an artifact in your Claude account. It starts private to you. Sharing it is your choice, made in Claude.

## While you use the tutor page

- **Progress.** Your answers and progress are stored only in your browser's local storage on your device. You can download a copy, restore it, or reset it from **About & settings** in the page. Clearing your browser data deletes it.
- **Files you download.** The cheat sheet PDF and progress file are created in your browser and saved to your device.
- **Third-party resources.** The page loads some files from public content networks. These requests are standard web requests: the providers see your IP address and browser details, as with any website, under their own privacy policies. No course content or answers are sent with them.
  - `fonts.googleapis.com` and `fonts.gstatic.com`: fonts, when the page opens.
  - `cdnjs.cloudflare.com`: the jsPDF library, the first time you download the cheat sheet, and SQLite (sql.js), the first time you run a SQL question.
  - `cdn.jsdelivr.net`: Python (Pyodide) and packages such as numpy, the first time you run a code question.

## Retention

Tutorbench keeps nothing itself. Your course file, artifact and chat stay in your Claude account until you delete them. Progress stays in your browser until you reset it or clear your browser data.

## Children

Tutorbench is not made for users under 18. Claude's own terms apply.

## Changes

Any change to this policy will be made in this file in the public repository, with an updated effective date.

## Contact

Questions about this policy or about security: open an issue at https://github.com/nishkarsh-shah/tutorbench/issues
