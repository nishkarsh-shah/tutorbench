# If something is missing

Never stall and never fail silently. Say what's missing in one line, say what you'll do instead, and carry on.

| Situation | Do this |
|---|---|
| No Claude in Chrome (or no browser tool at all) | Say so in one line. Ask for what you need by name: the review sheet and slides as attachments, or the page text copied and pasted (on Canvas: open the page, select all, copy). Don't ask them to install anything unless they want course-site reading. |
| A browser tool exists but isn't the student's own (built-in or fetch tool) | Use it only for public pages. For anything behind a sign-in, ask for files or pasted text. |
| Sign-in page appears | Ask them to sign in there, then continue. Never type credentials. |
| Site is slow, empty or only images | Wait and read again, then screenshots one page at a time. If still stuck, ask for the chapter summary or notes. |
| A file can't be read (scan, protected PDF) | Try it as an image. If still unreadable, say which file and ask for a typed or pasted version. |
| Too much material | Find the test's scope first (step 3) and read only that. Never read a whole course. |
| Student has no materials | Build from the course name and topics: follow `references/minimal.md`. Say what you assumed. |
| Test date missing or already passed | Build without a plan. If it passed, ask whether they mean the next test. |
| More than one course or test named | One tutor per course and test. Ask which first. |
| Student writes in another language | Write the tutor in their language. Keep symbols and terms standard. |
| No Python | Follow "Building without Python" at the end of this file. Check every number twice by hand and say that nothing was computed by script. |
| `tutor sheet:` but you can't run Python or share files | Say so in one line and offer the full tutor, whose page downloads the PDF. |
| No publishing tool or can't write files | Give them the course JSON and the build steps, or paste the content and say plainly that no page could be made. |
| The artifact can't save downloads | The PDF button explains this. Tell them to open the tutor in a browser to download. |
| The job is too long for one go | Save the course file and the script that writes it first, so `tutor add` can continue from them. Say what's left. |
| Open graded work (a quiz or homework still due) | Don't solve or copy it. Teach the same skill with different numbers. |


## Building without Python

Open `assets/player.html` (only in this case), replace `/*COURSE_TITLE*/` with the title and `/*COURSE_JSON*/` with the course JSON with every `<` written as `\u003c`, and check the file by hand against `references/course-format.md`. Check every number twice and say nothing was computed by script. For `sql` questions, nothing checks the answers or datasets either: keep queries simple, break every `ORDER BY` tie, and say so; the player still grades by running `answer`, so a broken one shows "Could not check" instead of a wrong verdict.
