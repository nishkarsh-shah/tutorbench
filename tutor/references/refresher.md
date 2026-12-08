# Refresher check-in

Read this when the course has `"refresher": true`.

The Plan page opens with a check-in card: the student answers each topic's check-in questions from memory, and topics they still get right are marked "Still know it" and left out of the plan. Lessons open on the Rule instead of the Bridge. Write the full course as usual, every layer included.

Mark check-in questions with `"checkin": true`:

- At least two in every lesson topic. Topics that are only an instructor review or mock problem (a `brief` and no `rule`) are exempt and always stay in the plan. `build.py` refuses a refresher course without them.
- Pick questions that show whether the core skill is still there, not the trickiest ones.
- At least one per topic should be something other than multiple choice, so a lucky guess can't skip a topic.
- Never `written` or `card`: the player has to grade them on the spot.

The check-in hides hints and the solution until the student answers, and a topic ends after its first miss or "I don't remember".
