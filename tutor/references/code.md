# Python `code` questions

Read this when the course has Python topics.

## Writing them

Use `code` questions with real small tasks. Add `"packages": ["numpy"]` or `pandas` where needed. The tests are your expectations, so compute them in your script like any other answer.

## Format

Runs Python in the student's browser (loaded only when they press Run).

```json
{"id":"c1","type":"code","check":"code","prompt":"Write `total_positive(nums)`.","starter":"def total_positive(nums):\n    return 0\n",
 "tests":[{"call":"total_positive([1, -2, 3])","expect":"4"},{"call":"total_positive([])","expect":"0"}],"solution":"..."}
```

`call` and `expect` are Python expressions compared with `==`. Add `"packages": ["numpy"]` to load numpy, pandas, scipy, scikit-learn, sympy or statsmodels in the student's browser (the first run is slower). With arrays and tables, compare plain values: `round(float(f(x)), 3)` or `.tolist()`. Put any data the task needs inside the starter code.

## Hand-over

Python can't run inside Claude's viewer. Add one line saying so, and that they should practise in their browser from the start. Share `tutor.html` as a file they can download and open (if you can't share files, tell them: Share → Export → HTML). Progress stays in the browser they use, so starting there keeps it in one place.
