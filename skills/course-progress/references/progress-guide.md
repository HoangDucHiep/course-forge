# Progress guide

How to read `progress/DASHBOARD.md`, explain it to the learner, run gate checks, and forward signals to `course-adapt`. File formats: `../../course-init/references/data-model.md` §6–8.

## 1. Two kinds of progress

| | Where | Moves when | Question it answers |
|---|---|---|---|
| **Coverage** | `progress.json` items (lessons, exercises, increments, gates) | learner finishes / proves something | "How far through the material am I?" |
| **Mastery** | `knowledge.json` concepts (0–4 + spaced review) | evidence is recorded | "What can I actually do?" |

They can disagree. A learner at 90% coverage with many concepts at mastery 1 has *read* the course but not *learned* it. Always report both.

## 2. Reading the dashboard

| Section | What it shows | How to explain it |
|---|---|---|
| **Overview → Lessons** | done + skipped_proved / lessons that exist in syllabi | Coverage of *written* syllabi only; units without a syllabus are not counted, so 100% early on is misleading — say so. |
| **Overview → Concepts tracked** | concepts with any evidence / concepts defined | Low ratio = many concepts never assessed. |
| **Overview → Current** | last lesson set `in_progress` | Where the learner left off. |
| **Units table** | per unit: syllabus written, lesson bar, capstone increment status, gate status | Read left→right as the unit lifecycle. `—` = not registered yet. |
| **Mastery pie** | concepts per mastery level 0–4 | Healthy mid-course: most concepts at 2–3, some 4. Many at 1 = reading without practising. |
| **Due for review** | `next_review <= today` | Do these before new material; overdue piles grow fast. |
| **Signals for course-adapt** | weak (≤ 1), over-confident (confidence − 1 > mastery), misconceptions ×2+, gate failed/pending | Each line is a candidate adaptation; see §5. |
| **Next** | next lesson + weak prerequisites + gate blockers | The default recommendation. |

Summary pattern for the learner (in the course language, ~10 lines):
1. Position: unit, lesson, coverage %.
2. Strength: 1–2 concepts at 3–4.
3. Attention: due reviews count; weakest concept(s).
4. Signals (if any) and that `course-adapt` can address them.
5. One next action.

## 3. Mastery and spaced review, in plain words

- 0 not met · 1 seen it · 2 can do with help · 3 can do alone · 4 can explain/transfer.
- Review intervals after evidence: mastery 1 → 1 day, 2 → 3 days, 3 → 7 days, 4 → 21 days; each successful review at the same level doubles the interval (max 60); a failed review drops one level (minimum 1) and resets to 1 day.
- `record` **with** `--mastery` equal to the current level = successful review → interval doubles. `record` **without** `--mastery` (and without `--failed-review`) is **log-only**: evidence/misconception noted, mastery and schedule untouched. Use `--failed-review` for misses and always add `--misconception` describing the error; the script does not invent one.
- Confidence (1–5) is self-rated. It never changes mastery; it only produces the over-confidence signal.

## 4. Gate check

A gate decides whether the learner may build on a unit. Definition: unit `syllabus.json → gate` (`description`, `evidence` list); fallback: `roadmap.json` unit `gate`.

Default pass rule (unless the gate description states another):
1. Every lesson of the unit is `done` or `skipped_proved`.
2. Every core concept taught in the unit has mastery ≥ 2, and the concepts named in unit outcomes have mastery ≥ 3.
3. `CAP-<UNIT>` is `done` (if the unit has an increment).
4. Each item in the gate's `evidence` list is satisfied with something inspectable (exercise score, increment review, gate-check answers).

Procedure:
1. Build an evidence table: gate item → evidence found → met?
2. For unmet items that can be checked now, run a short gate check (3–6 questions/tasks at Bloom "apply/analyse", drawn from outcomes; no hints for mastery 3 evidence). Record each concept with `record --source quiz --ref GATE-<UNIT>`.
3. Decide: all met → `passed` (score = share of items met, or check score). Any unmet → `failed` with the list of gaps; not enough evidence yet and the learner is still working → leave `in_progress`.
4. On `passed`: roadmap unit → `done` if all lessons finished. On `failed`: recommend `course-adapt` (remediation plan); `next` will now warn before lessons of dependent units.

Never pass a gate on self-report, and never fail one silently: show the table.

## 5. Signals and what to forward

| Signal (dashboard / data) | Meaning | Forward to `course-adapt` as |
|---|---|---|
| Weak: mastery ≤ 1 on a concept whose lesson is done | read but not learned | remedial review / practice |
| Weak prerequisite in `next` | next lesson will be shaky | review before continuing or remedial lesson |
| Over-confident | self-rating far above evidence | more checks, transfer tasks |
| Misconception ×2+ | stable wrong model | targeted exercise |
| Gate failed | unit not consolidated | remediation plan, block dependent unit |
| Gate pending (lessons done, gate open) | unchecked unit | run gate check (here) first |
| Many reviews overdue (> ~2 sessions' worth) | review debt | lighter new material, review sessions |
| Exercise/increment scores ≥ 0.9 with mastery 3–4 across a module | learner is fast | challenge tasks, skip via diagnostic, elective |

`course-progress` only reports these; `course-adapt` proposes and applies changes.

## 6. Hand-editing fallback

When Python cannot run:
- Edit JSON with UTF-8, 2-space indent, keep keys from the data model only.
- For evidence: append to `evidence`, set `mastery`, `last_reviewed` = today, `interval_days` per §3, `next_review` = today + interval (null if mastery 0).
- For items: set `status`; `started`/`completed` dates; `score` 0–1; `skipped_proved` needs `evidence`.
- Tell the learner the dashboard is stale until the script is run.
