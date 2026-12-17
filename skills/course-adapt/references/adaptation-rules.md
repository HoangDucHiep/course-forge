# Adaptation rules

Detection thresholds, signal → action mapping, proposal format, how to apply, logging and versioning. File formats: `../../course-init/references/data-model.md`.

## 1. Detecting signals

All thresholds are defaults; a course may override them in its own notes, but say which values you used.

| Signal | Detect from | Default rule |
|---|---|---|
| **Weak prerequisite** | `next` output; `knowledge.json` | A prerequisite of the next (or an in-progress) lesson has mastery < 2 and its teaching lesson is done. |
| **Weak concept** | `knowledge.json` | Mastery ≤ 1 and its lesson `done` for > 3 days, or 2+ failed reviews in a row. |
| **Strong by diagnostic** | entry check / placement / diagnostic evidence | All concepts of a lesson have diagnostic evidence ≥ 3. |
| **Repeated misconception** | `misconceptions[].count` | count ≥ 2 on the same note. |
| **Over-confidence** | confidence vs mastery | confidence − 1 > mastery (dashboard rule). |
| **Under-confidence** | confidence vs mastery | mastery ≥ 3 and confidence ≤ 2 (reassure, add transfer task; never lower content). |
| **Gate failed** | `progress.json` gate item | status `failed`. |
| **Fast and strong** | scores + mastery | Last 2 modules: exercise/increment scores ≥ 0.9, concepts at 3–4, no hints in journal. |
| **Struggling lesson** | journal, scores | Same lesson needed ≥ 2 teach sessions, or its exercise score < 0.5 twice. |
| **Review debt** | `review-queue` | Due concepts > what fits in ~2 sessions (≈ 16), or items overdue > 7 days. |
| **Time budget change** | request, journal dates | Learner states new hours, or actual pace < 50% of `est_hours` plan for 2+ weeks. |
| **Goal / scope change** | request | New target level, job, exam, deadline, interest; topic to skip or add. |
| **Content defect** | learner report, failed verify, journal | Factual error, outdated version-dependent claim, broken example. |

## 2. Signal → action

Prefer the first action that fits; escalate only if it was tried and the signal persists.

| Signal | Actions (smallest first) | Files / skills |
|---|---|---|
| Weak prerequisite (< 2) | 1) review session on the concept before the next lesson · 2) remedial lesson `<LESSON>a` inserted after the teaching lesson | `course-teach` review; syllabus insert + `course-lesson` |
| Weak concept | 1) extra spaced reviews (record and reschedule) · 2) targeted exercise · 3) rewrite the lesson's explanation chunk (front-matter `version` +1) | `course-teach`, `course-exercise create`, `course-lesson` |
| Strong by diagnostic (≥ 3) | mark lesson `skipped_proved` with the diagnostic as evidence; keep its exercises optional | `set-status --status skipped_proved --evidence "<diagnostic ref>"` |
| Repeated misconception (≥ 2) | targeted exercise built around the misconception (contrasting cases, spot-the-error); add the misconception to the lesson teacher-notes | `course-exercise create`, `course-lesson` (notes only) |
| Over-confidence | add check-for-understanding / transfer tasks before marking done; require independent evidence for mastery 3; gate check before next unit | `course-teach`, `course-progress gate` |
| Under-confidence | show the evidence; one transfer task to prove it to themselves | `course-teach` |
| Gate failed | block dependent unit's lessons (`blocked`, evidence `GATE-<UNIT> failed`); remediation plan: reviews + targeted exercises + capstone fixes; schedule gate re-check; unblock (`not_started`) when passed | script `set-status`; `course-exercise`; `course-capstone review`; `course-progress gate` |
| Fast and strong | challenge exercises; offer diagnostic to skip upcoming lessons; promote an elective (`backlog` → added to a phase) or stretch capstone criteria | `course-exercise create` (challenge tier), roadmap edit, `course-capstone` |
| Struggling lesson | split into two lessons (`<ID>` + `<ID>a`) or add a worked-example lesson; add a visual if the difficulty is spatial/temporal | syllabus edit, `course-lesson`, `course-visual` |
| Review debt | pause new lessons for N sessions; cap new concepts per session; merge reviews by lesson | plan only + `course-teach` review |
| Time budget change | re-estimate remaining `est_hours`; move non-essential units/modules to electives; trim capstone stretch goals; keep gates | roadmap/syllabus edit, `course-capstone` |
| Goal / scope change | add/remove/reorder units; change `target_level`; adjust capstone arc | roadmap edit, then `course-syllabus` / `course-capstone` |
| Content defect | fix the lesson/exercise (front-matter `version` +1); if mastery evidence was based on wrong content, flag affected concepts for re-check (do not lower mastery without new evidence) | `course-lesson`, `course-exercise` |

Hard rules:
- Never delete evidence, journal entries or progress items. A lesson removed from a syllabus keeps its progress item; mention it in the log.
- Never lower mastery as an adaptation; only new evidence (e.g. a failed review) moves it.
- Never renumber existing IDs. Inserted lessons use a letter suffix (`C05-L07a`, `C05-L07b`); a moved lesson keeps its ID even if its module changes.
- A concept is defined in exactly one syllabus `concepts` map; a remedial lesson usually lists the *existing* concept IDs it reinforces.
- `skipped_proved` always needs diagnostic evidence; self-report is not enough.

## 3. Proposal format

Write in the course language. Keep IDs, file paths and JSON keys in English.

~~~~markdown
## <"Adaptation proposal" in the course language> — <date>

Signals considered: <one line per signal with data>. Not acting on: <signal> (reason).

| ID | Trigger (data) | Change | Files | Effect on learner | Reversible |
|---|---|---|---|---|---|
| ADP-007 | `sql.joins` mastery 1; misconception "LEFT JOIN filters rows" ×3 | Targeted exercise on outer joins | `units/C03-…/exercises/C03-L04.md` | +40 min before C05-L02 | yes |
| ADP-008 | `sql.joins` < 2 is prerequisite of C05-L02 | Insert remedial lesson `C03-L04a` | `units/C03-…/syllabus.json` (v2→v3) | +60 min; C05-L02 waits | yes |

### ADP-008 diff
```diff
  { "id": "C03-L04", … },
+ { "id": "C03-L04a", "slug": "outer-joins-revisited", "title": "…",
+   "objectives": ["…"], "concepts": ["sql.joins"], "prerequisites": [],
+   "est_minutes": 45, "file": "lessons/C03-L04a-outer-joins-revisited.md",
+   "visual": "none", "status": "planned" },
  { "id": "C03-L05", … }
```

Unchanged: all progress, evidence and completed lessons.
Approve: all / some (list IDs) / modify / decline?
~~~~

Rules:
- ID: `ADP-` + 3 digits, continuing from the last ID in `ADAPTATIONS.md` (start at `ADP-001`).
- Effect on learner: time added/saved, what waits, what becomes optional.
- Diffs: only the changed JSON objects/lines with one line of context; for text files, list sections changed.
- For a `request`, the first row restates the request as the trigger.

## 4. Anti-thrash

- Do not re-propose an item declined for the same trigger data within 14 days unless the signal worsened (lower mastery, higher misconception count, another failed gate).
- Do not adapt the same unit twice in one week unless a gate failed.
- One structural change per unit per run is the default; batch the rest for the next run.
- If an applied adaptation did not move its signal after it was completed, escalate one step in §2 instead of repeating it.

## 5. Applying

Order: structure → tracking → status → content → verify.

1. **Structure**: edit `roadmap.json` / `syllabus.json` exactly per the diff; keep key order and 2-space JSON indent; set new lessons `status: planned`; new units `status: planned`, new electives `backlog`.
2. **Tracking**: `python -I ../course-progress/scripts/course_state.py init-progress <ws>`.
3. **Status** via script only:
   - skip: `set-status <ws> --item <LESSON> --status skipped_proved --evidence "diagnostic <date>: <result>"`
   - block: `set-status <ws> --item <LESSON> --status blocked --evidence "GATE-<UNIT> failed <date>"`
   - unblock: `set-status <ws> --item <LESSON> --status not_started`
4. **Content**: run or queue `course-lesson` / `course-exercise` / `course-capstone` / `course-syllabus` / `course-visual` for the new or changed items. Those skills see the approved row in `ADAPTATIONS.md` and may proceed without re-asking.
5. **Verify**: `validate`, `dashboard`, `next`.

## 6. Logging (`ADAPTATIONS.md`)

Create if missing:

```markdown
# Adaptations

Append-only log of curriculum changes (course-adapt). Newest at the bottom.

| ID | Date | Trigger (data) | Change | Files touched | Decision |
|---|---|---|---|---|---|
```

One row per proposal item:
- **ID**: `ADP-NNN`, sequential across the workspace.
- **Date**: ISO date applied (or declined).
- **Trigger (data)**: the signal with its numbers.
- **Change**: e.g. `inserted remedial lesson C03-L04a`. Reverts: `revert ADP-008: …`.
- **Files touched**: relative paths, with version bumps (`units/C03-sql/syllabus.json v2→v3`).
- **Decision**: `approved`, `approved (modified: …)`, `declined` (not applied), or `deferred`.

Never edit or delete earlier rows; corrections are new rows.

## 7. Versioning

| File | Bump `version` when | Not when |
|---|---|---|
| `roadmap.json` | phases, units, `depends_on`, outcomes, gates, electives, capstone arc change | unit `status` changes |
| `units/*/syllabus.json` | modules, lessons, concepts, objectives, order, gate, entry check change | lesson `status` changes |
| lesson / exercise / increment front-matter | scope, objectives or acceptance criteria change; content defect fixed | typo fixes (optional) |

Record every bump in the log's "Files touched" cell (`vN→vN+1`). Version numbers let `course-teach` and the learner see that material changed since they last studied it.
