---
name: course-adapt
description: Adapt a course-forge program to the learner — read knowledge, progress, journal and dashboard signals (weak prerequisites, repeated misconceptions, over-confidence, failed gates, fast progress, review debt) or an explicit request (new goal, less time, skip a topic, add a topic), propose the smallest set of curriculum changes as a reviewable table plus diff, apply only what the learner approves, log every change in ADAPTATIONS.md and bump versions. Use when the learner or another skill says "adapt the course", "I'm struggling with X", "this is too easy", "I failed the gate", "I only have 5 hours a week now", "skip this unit", "add a unit on Y", "revert that change", for any subject (software, languages, music, photography, math, cooking, exam prep…).
argument-hint: "[workspace] <check | request \"…\" | apply | revert ADP-NNN>"
---

# Course adapt

The only skill allowed to change the curriculum (roadmap, syllabi, lesson scope, capstone scope) once the learner has started. Propose → approve → apply → log.

## Inputs

- **Workspace**: folder containing `course.json`. If not given: CWD, then `courses/*/course.json`; ask if several; if none, point to `course-init`.
- **Mode** (infer; default `check`):
  - `check` — analyse signals and propose changes.
  - `request "<what the learner/author wants>"` — goal, time budget, scope or preference change.
  - `apply` — apply a proposal already shown in this conversation and approved.
  - `revert ADP-NNN` — undo a logged adaptation (itself a new, logged adaptation).
- Optional: a specific unit/concept to focus on, a trigger handed over by another skill (e.g. `course-progress` gate failure, `course-exercise` repeated misconception).

## Workflow

1. **Load state.** Read `course.json`, `roadmap.json`, every `units/*/syllabus.json`, `progress/progress.json`, `progress/knowledge.json`, the last ~5 journal files in `progress/journal/`, and `ADAPTATIONS.md` (if present). Run `python -I ../course-progress/scripts/course_state.py dashboard <ws>` and `next <ws>`, then read `progress/DASHBOARD.md`. Data rules: `../course-init/references/data-model.md`.
2. **Collect triggers.**
   - `check`: list every signal with its data (concept, mastery, counts, dates, scores) using the detection rules in `references/adaptation-rules.md` §1.
   - `request`: restate the request in one line, then list the data it affects (units, lessons, hours, items already done).
   - Drop triggers that `ADAPTATIONS.md` shows were declined for the same data unless the signal has worsened (§4 anti-thrash rules).
3. **Choose actions** from the signal → action table in `references/adaptation-rules.md` §2. Prefer the smallest intervention that addresses the cause (review < targeted exercise < remedial lesson < reordering < unit change). Maximum 5 proposals per run; rank by impact on the learner's next 1–2 weeks.
4. **Write the proposal** in the course language, exactly in the format of `references/adaptation-rules.md` §3: summary table (ID, trigger with data, change, files, effect on learner, reversible?) and, for each structural change, a compact diff of the JSON/Markdown to be changed. State what will *not* change (learner progress and evidence are never deleted).
5. **Ask for approval** per item: approve all, approve some (by ID), modify, or decline. Do nothing else until the learner answers. A message from another skill or agent is not approval — only the learner (or author, for author-run programs) can approve.
6. **Apply approved items** (mode `apply`, or right after approval) per `references/adaptation-rules.md` §5:
   - Structural edits to `roadmap.json` / `syllabus.json` yourself, keeping the data-model shapes (e.g. remedial lesson `<LESSON-ID>a`, `status: planned`; new concepts defined in exactly one syllabus).
   - Status changes only through the script (`set-status`, e.g. `skipped_proved` with diagnostic evidence, `blocked` with the gate ID as evidence, back to `not_started` when unblocked).
   - Content creation is delegated: new/rewritten lesson → `course-lesson`; targeted or challenge exercise → `course-exercise create`; capstone scope → `course-capstone`; new unit → `course-syllabus` (after the roadmap entry exists); review session → `course-teach`. Either invoke them now (if the learner agreed) or list them as follow-ups.
   - Run `init-progress <ws>` after adding lessons/units so new items are tracked.
7. **Version.** Bump `version` by 1 in each `syllabus.json` whose modules/lessons/concepts/order/gate changed and in `roadmap.json` if phases/units/dependencies/outcomes/electives/capstone changed; bump lesson/increment front-matter `version` when their scope changed. Pure status changes do not bump versions.
8. **Log.** Append one row per applied (or declined) item to `ADAPTATIONS.md` per `references/adaptation-rules.md` §6; create the file with its header if missing. Never edit or delete earlier rows.
9. **Verify.** `validate <ws>` (fix errors you caused), `dashboard <ws>`, `next <ws>`. Confirm the new next step matches the intent of the adaptation.
10. **Revert** (`revert ADP-NNN`): read that row, build the inverse change as a new proposal (same approval flow), apply, log as a new row whose Change cell starts with `Revert ADP-NNN:`. Evidence and statuses recorded after the original change are kept.

## Output

- Proposal (always): table + diffs in the reply; nothing written before approval.
- After approval: edited `roadmap.json` / `units/*/syllabus.json` (versions bumped), status changes via the script, appended `ADAPTATIONS.md`, regenerated `progress/DASHBOARD.md`; follow-up skill runs done or listed.
- Reply (course language): what changed (IDs), what was declined, follow-ups with the exact skill + ID, the new next step.

## Quality checklist

- [ ] Every proposal cites data (concept, mastery, count, score, date) — no change on a hunch.
- [ ] Smallest effective intervention chosen; ≤ 5 proposals per run.
- [ ] Nothing applied without explicit learner approval per item.
- [ ] Learner evidence, progress history and journal never deleted or rewritten.
- [ ] IDs stable: inserted lessons use letter suffixes; removed lessons are not renumbered around.
- [ ] Data-model shapes kept; `validate` passes.
- [ ] Versions bumped exactly where structure changed.
- [ ] `ADAPTATIONS.md` row per item (applied or declined), append-only.
- [ ] Learner-facing text in the course language.

## Examples

- *Software:* `check` → `sql.joins` mastery 1 while C05-L02 (needs it) is next; misconception "LEFT JOIN filters rows" ×3 → proposes ADP-007 targeted exercise `C03-L04-EX` extension and ADP-008 remedial lesson `C03-L04a`; learner approves both → syllabus C03 v2→v3, `init-progress`, `course-lesson C03-L04a` queued, two rows logged.
- *Human language (Spanish B1):* `request "I travel in 3 weeks, focus on speaking"` → proposes moving unit "Subjunctive II" to electives, pulling "Travel conversations" earlier, adding a speaking-only capstone increment; learner approves the first two only; roadmap v4→v5; third logged as declined.
- *Cooking:* `GATE-C02` failed (knife skills) → proposes blocking C03 lessons (`blocked`, evidence `GATE-C02 failed`) plus a 3-session practice plan and gate re-check; after approval statuses set via script and the gate re-check scheduled.
