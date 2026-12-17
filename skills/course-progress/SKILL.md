---
name: course-progress
description: Show and maintain learner progress in a course-forge workspace — regenerate the dashboard, explain where the learner stands, suggest the next lesson, list concepts due for spaced review, run a unit gate check, and record progress/mastery evidence through the bundled course_state.py script. Flags signals (weak concepts, over-confidence, repeated misconceptions, failed gates) and suggests course-adapt. Use when the learner asks "where am I", "what's next", "show my progress", "what should I review today", "can I move to the next unit", "mark C03-L02 done", "validate the course", for any subject (software, languages, music, photography, math, cooking, exam prep…).
argument-hint: "[workspace] <status | next | review | gate <UNIT-ID> | record … | validate>"
---

# Course progress

The single place that reads and writes progress state and explains it to the learner. Owns `scripts/course_state.py`.

## Inputs

- **Workspace**: folder containing `course.json`. If not given: CWD, then `courses/*/course.json`; ask if several; if none, point to `course-init`.
- **Mode** (infer from the request; default `status`):
  - `status` — dashboard + plain-language summary.
  - `next` — what to study now.
  - `review` — concepts due for spaced review.
  - `gate <UNIT-ID>` — decide whether the learner passes a unit gate.
  - `record` — log evidence or a status change the learner reports or another skill produced.
  - `validate` — integrity check of the whole workspace.

## The script

`scripts/course_state.py` (Python 3 standard library). Run as `python -I <this-skill>/scripts/course_state.py <command> <workspace> [--date YYYY-MM-DD]`; from sibling skills the path is `../course-progress/scripts/course_state.py`.

| Command | Use |
|---|---|
| `validate <ws>` | Schemas, IDs, concepts, missing files, broken links. Exit 1 on errors. |
| `dashboard <ws>` | Regenerates `progress/DASHBOARD.md` (never edit it by hand). |
| `review-queue <ws>` | Concepts with `next_review <= today`. |
| `next <ws>` | Next lesson not done/skipped, weak prerequisites, failed/pending gates, due count. |
| `record <ws> --concept ID --mastery N --source S --ref R [--result T] [--misconception T] [--confidence 1-5] [--failed-review]` | Append evidence, reschedule review. `S` ∈ teach, exercise, quiz, capstone, diagnostic, review, self. |
| `set-status <ws> --item ID --status S [--score 0-1] [--evidence E]` | Update `progress.json`. Gates: not_started/in_progress/passed/failed; others: not_started/in_progress/done/skipped_proved/blocked. |
| `init-progress <ws>` | Create progress files; register items from all syllabi (idempotent). |

If Python is unavailable, edit `progress/progress.json` / `progress/knowledge.json` by hand exactly as `../course-init/references/data-model.md` §6–7 specifies (including the spaced-review arithmetic), and say the dashboard could not be regenerated.

## Workflow

1. **Load.** Read `course.json` (language, `language_notes`, `level_scale`, `target_level`). Run `init-progress <ws>` if `progress/` is missing. Read `references/progress-guide.md` the first time in a session.
2. **Run the mode:**
   - **status**: `validate` (mention errors briefly, do not fix other skills' files unless trivial and asked) → `dashboard` → read `progress/DASHBOARD.md` → explain per `references/progress-guide.md` §2: overall position, current unit, mastery picture, due reviews, signals, next step. Keep it to ~10 lines.
   - **next**: `next <ws>`. Translate the output into one clear recommendation, in priority order: (1) failed gate → remediation via `course-adapt`; (2) due reviews → `course-teach` review session; (3) weak prerequisites → review the named lessons first; (4) lesson file missing → `course-lesson`; (5) unit without syllabus → `course-syllabus`; (6) otherwise `course-teach <LESSON-ID>`. If the lesson is the first of a unit, also check that unit's `CAP-<UNIT>` brief exists (else `course-capstone increment`).
   - **review**: `review-queue <ws>`; group due concepts by lesson; propose a session size (≤ 8 concepts, lowest mastery and most overdue first) and hand off to `course-teach` (review mode). Do not run the review quiz yourself unless the learner asks for a quick one; if you do, record each answer with `--source review` (success: same `--mastery`; failure: `--failed-review --misconception "<what went wrong>"`).
   - **gate**: follow `references/progress-guide.md` §4. Collect evidence (lesson/exercise/increment statuses, concept mastery, the gate's `evidence` list from the unit syllabus). If evidence is missing, run or delegate a short gate check (questions/tasks drawn from the unit outcomes) and record results with `--source quiz --ref GATE-<UNIT>`. Then `set-status --item GATE-<UNIT> --status passed|failed --score <0–1> --evidence "<summary>"`. On `failed`: list the specific gaps and recommend `course-adapt`. Never pass a gate on self-report alone.
   - **record**: map what happened to commands. Evidence → `record` with the mastery level justified per the data-model scale (state the evidence in `--result`). Lesson finished → `set-status --status done`. Skip a lesson → only `skipped_proved` with `--evidence "<diagnostic result>"`. Self-assessed confidence → `record --confidence N --source self` without `--mastery` (mastery stays).
   - **validate**: run it; report errors grouped by owning skill (roadmap → `course-roadmap`, syllabus → `course-syllabus`, lessons → `course-lesson`, progress → here).
3. **Unit status housekeeping** (state, not curriculum, so allowed here): when the first lesson of a unit becomes `in_progress`, set that unit's `status` in `roadmap.json` to `in_progress` if it is `syllabus`; when its gate is `passed` and all lessons are `done`/`skipped_proved`, set it to `done`. Do not bump the roadmap `version` for status changes.
4. **Signals → adapt.** If the dashboard lists any signal (weak, over-confident, repeated misconception ×2+, gate failed/pending, a run of high scores), name the signal and the concept/unit, and suggest `course-adapt`. Never change lessons, syllabi or the roadmap from here.
5. After any write, run `dashboard <ws>` so `DASHBOARD.md` stays current, and `validate` if you touched JSON by hand.

## Output

- Files: `progress/DASHBOARD.md` (regenerated); `progress/progress.json`, `progress/knowledge.json` (via script); `roadmap.json` unit `status` only.
- Reply in the course language: short status summary or recommendation, exact next action (skill + ID), and signals for `course-adapt` if any. Show script output only when the learner asks.

## Quality checklist

- [ ] Script used for every state change (or data-model followed exactly when it cannot run).
- [ ] Mastery changed only with stated evidence; `skipped_proved` always has evidence.
- [ ] Gate decisions cite the evidence per gate item.
- [ ] Recommendation is one concrete action, not a menu.
- [ ] Signals forwarded to `course-adapt`; no curriculum edits here.
- [ ] Learner-facing text in the course language; IDs and commands left as-is.
- [ ] Dashboard regenerated after writes; validate passes or remaining errors are attributed.

## Examples

- *Software:* "where am I?" → dashboard shows C03 at 6/9 lessons, 4 concepts due, `sql.joins` over-confident (5 vs 1) → reply: finish due reviews first, then C03-L07; suggest `course-adapt` for the over-confidence signal.
- *Human language (French A2):* "can I start unit C04?" → gate check for `GATE-C03`: 2 of 3 evidence items present, past-tense concepts at mastery 3; runs a 5-sentence passé composé vs imparfait check, 4/5 correct → `passed` score 0.8, roadmap C03 → `done`.
- *Music (guitar):* "I practised barre chords all week, mark it" → records `self` confidence 4 without changing mastery, explains that a short play-along check in `course-teach` is needed to raise mastery.
