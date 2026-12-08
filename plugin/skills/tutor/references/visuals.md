# Visuals

Read this before adding a `visual` to a topic.

## When to add one

Visuals are rare. Most courses need none, and a typical course has at most two or three. Add one only when the student has to *see* something that words and a table can't show well: the shape of a graph, points and distances, a boundary between regions, or a long fixed order (a cycle, a multi-stage process, a dated sequence). Never for definitions, vocabulary, a single formula, or anything already clear from the Rule or Example. If you're unsure, leave it out. `build.py` warns when more than about one topic in eight has one.

## Format

A visual is data only: the player draws it, in the dark theme and at phone width. It is never on the PDF cheat sheet. One per topic at most.

Every visual has `kind`, `alt` (one or two sentences: what it shows and what to notice; shown as the caption and read by screen readers), optional `layer` (`"rule"`, the default, or `"example"`) and, when the course has sources, `ref` or `beyond` like a question.

**plot**: points and lines on axes. Every number comes from your script, never typed by hand.

```json
"visual": {"kind": "plot", "layer": "example", "equal": true,
  "alt": "8 students by hours studied and practice tests. The circle around (5, 3) holds its 5 nearest: 3 Pass, 2 Fail, so it is Pass.",
  "x": {"min": 0, "max": 8, "label": "Hours studied"}, "y": {"min": -1, "max": 8, "label": "Practice tests"},
  "series": [{"type": "points", "label": "Pass", "points": [[2,4],[3,5],[5,5],[5,0],[6,7]]},
             {"type": "points", "label": "Fail", "points": [[6,2],[7,4],[1,2]]}],
  "marks": [{"type": "point", "at": [5,3], "label": "(5, 3)", "key": "New student"},
            {"type": "circle", "at": [5,3], "r": 3, "key": "Its 5 nearest"}]}
```

- `x`, `y`: `min`, `max`, optional `label` and `step` (gridlines; 12 or fewer).
- `series`: 1 to 4. `points` draws markers (each series gets its own shape and color); `line` joins points in order, so a curve is 30 to 100 computed points. Give each a `label` when there's more than one. 400 points at most in all.
- `marks` (6 at most): `point` (a highlighted [x, y]), `circle` (`at` and radius `r`), `vline` (`x`), `hline` (`y`). Each can have a short `label` drawn on the plot, or `key` shown in the key under it.
- `equal: true` draws one unit the same length on both axes. Required for a `circle` and for anything about distance or angle. The two ranges must be within 4x of each other.

**steps**: an ordered process, 2 to 8 short lines. `"loop": true` adds "then back to step 1" for a cycle.

```json
"visual": {"kind": "steps", "alt": "The four stages of mitosis in order.", "items": ["Prophase: ...", "Metaphase: ...", "Anaphase: ...", "Telophase: ..."]}
```

**timeline**: 2 to 10 dated events in order.

```json
"visual": {"kind": "timeline", "alt": "Key events from 1789 to 1799.", "events": [{"when": "1789", "what": "..."}, {"when": "1793", "what": "..."}]}
```
