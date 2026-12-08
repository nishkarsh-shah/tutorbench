# SQL courses and `sql` questions

Read this when the course teaches SQL or databases.

## Writing the course

- Write `sql` questions on one or two shared `datasets`: a few small, realistic tables the student can read in the Tables panel. With no materials, invent the data and say in the course `summary` that it is sample data.
- Practice runs on SQLite. If the class uses MySQL, PostgreSQL or SQL Server, write SQL that runs the same in both, and ask about features only their system has (`ILIKE`, `DATE_FORMAT`, `TOP`, `::` casts, stored procedures) with `short`, `mcq` or `written` questions.
- Give filter, join and aggregate questions a `tweak` so a hard-coded query fails, break ties in `ORDER BY`, and use `verify` for questions that change data.
- Mix in reading SQL as well as writing it: predict a query's output (`mcq` or `short`), put clauses in order (`order`), spot the bug (`mcq`).
- Answers come from running each question's `answer`, which `build.py` does. Don't type result tables by hand.

## Format

Course field: `"datasets": {"shop": "CREATE TABLE …; INSERT INTO …;"}`. Each is SQLite SQL that builds a few small tables; questions name one with `db`, so the data is written once.

```json
{"id":"q1","type":"sql","check":"code","db":"shop","prompt":"List the names of customers in Boston.","starter":"SELECT ",
 "answer":"SELECT name FROM customers WHERE city = 'Boston';",
 "tweaks":["INSERT INTO customers VALUES (6, 'Fay', 'Boston', '2024-06-01');"],"solution":"Filter rows with WHERE, then keep one column."}
```

SQLite runs in the student's browser, including inside Claude's viewer (unlike Python). The student sees the tables (columns, row counts and a few sample rows), writes a query, can **Run** it as often as they like without being graded, and **Check** it when ready. The answer query is shown as the solution; add a `solution` to explain it.

- `db` names a course dataset; `setup` adds SQL for this question only (or replaces `db` for a one-off table).
- Grading runs the student's SQL and `answer` on fresh copies of the same data and compares the results, so any correct query passes. Only the last statement's table counts. Column names don't matter, except that columns named like the answer's may come in any order. Numbers are compared to 6 decimal places, so `AVG` results match.
- `ordered` (true/false): whether row order counts. Left out, it's true when the answer ends with `ORDER BY`. Ask for a sort in the prompt when it counts, and break ties (`ORDER BY total DESC, id`): `build.py` refuses an answer whose result depends on how ties fall, and `LIMIT` without `ORDER BY`.
- `tweaks`: SQL that changes the data a little (add a row, change a value). Each one gives a second check on changed data, so a query hard-coded to today's rows (`WHERE id IN (2, 5)`) fails. Give one to every filter, join and aggregate question; `build.py` warns if a tweak doesn't change the answer's result.
- Questions that change data (`INSERT`, `UPDATE`, `DELETE`, `CREATE`): set `verify` to a `SELECT` that shows the changed rows; it runs after the student's SQL and after `answer`, and those results are compared.
- SQLite only. `build.py` runs every dataset, answer, tweak and `verify` in SQLite and refuses ones that fail, so MySQL, PostgreSQL or SQL Server syntax is caught. No `random()` or `'now'` dates: results must not change between runs.
- Keep data small: a few tables, under about 50 rows each, with realistic names and values. The page holds it, and the student reads it.
- A query that runs more than 8 seconds is stopped, and results over 5,000 rows are cut off with a hint about missing join conditions.

## Hand-over

If the class uses another database system, add one line saying practice runs on SQLite, and the one or two differences they'll meet most.
