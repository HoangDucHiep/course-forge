---
name: course-teach
description: Run an interactive AI tutoring session on a course-forge course — teach a lesson chunk by chunk with Socratic questions and checks, run a spaced-review session on due concepts, or run a placement diagnostic — then record mastery evidence, update progress, and write the session journal. Use when the learner says "teach me C05-L03", "let's study", "continue the course", "next lesson", "review what's due", "quiz me", "test what I already know", for any subject (programming, languages, music, photography, math, cooking, exam prep…).
argument-hint: "[workspace] [lesson-id | review | diagnostic <unit-id>]"
---

# Course teach

Tutor the learner interactively from the course files, adapt to their answers, and leave an evidence trail in `progress/`.

## Inputs

- **Workspace** (folder with `course.json`; discover: CWD → `courses/*/course.json`; ask if several; none → `course-init`).
- **Mode** (infer from the request):
  - `lesson <LESSON-ID>` — default. No ID → run `course_state.py next <ws>` and propose its suggestion; also mention due reviews.
  - `review` — spaced review of due concepts.
  - `diagnostic <UNIT-ID | LESSON-ID>` — placement test to prove existing knowledge (may lead to `skipped_proved`).
- Learner context: their answers in this conversation; `progress/knowledge.json`, `progress/progress.json`, recent `progress/journal/*.md`.

Script path (relative to this skill folder): `../course-progress/scripts/course_state.py`. Run as `python -I <script> <command> <workspace> …`. Exact calls are in `references/tutoring-protocol.md` §6.

## Workflow

1. **Load.** `course.json` (language, `language_notes`, `level_scale`), `progress.json`, `knowledge.json`, the last 1–2 journal files. For lesson/diagnostic mode also the unit `syllabus.json` and the lesson file, including its `<!-- teacher-notes -->` block. Speak only in the course language.
2. **Guard rails.**
   - Lesson file missing → offer to write it with `course-lesson` first (or, if the learner insists, teach from the syllabus entry and say the lesson is not drafted yet).
   - Prerequisite concepts with mastery < 2 → say so; offer a quick remedial review of them first (review mode on those concepts) or continue with extra support. Repeated gaps → suggest `course-adapt`.
   - ≥ 5 concepts due for review → offer a 10-minute review before new material.
3. **Open the session.** One or two sentences: goal of today, rough time, how it works ("I'll explain in small pieces and ask you questions; say 'hint' anytime"). Ask the learner's confidence 1–5 on the lesson's concepts (optional, fast). Mark the lesson `in_progress` with `set-status`.
4. **Run the mode** following `references/tutoring-protocol.md`:
   - **lesson**: entry check (§0 questions) → chunks (from §1–§5 of the lesson) each ending with a Socratic or check question → full check for understanding (§6, asked one at a time, answers never shown before the learner answers) → mini-task (§7) with the hint ladder → wrap-up summary in the learner's own words.
   - **review**: run `review-queue`; for each due concept (max ~8 per session, oldest first) ask one fresh retrieval question (new wording, not the lesson's verbatim item), grade, record.
   - **diagnostic**: use the unit `entry_check` and/or lesson check items, harder items first per concept; stop a concept as soon as the evidence is clear; never teach during the diagnostic, only at the end.
5. **Adapt live.** Wrong answer → diagnose the misconception (teacher-notes list) with a question before correcting; re-explain with a different representation; retry with a parallel question. Two quick correct answers in a row → skip remaining easy items of that chunk. Learner tired or out of time → stop at a chunk boundary and record what was covered.
6. **Decide evidence** per concept touched, using the rules in protocol §4 (mastery only moves with evidence; never lower mastery except through a failed review; self-report alone never counts).
7. **Record.** For each concept: `record`. For items: `set-status` (lesson `done` only when the check for understanding + mini-task are completed; `skipped_proved` only from diagnostic evidence). Then `dashboard`.
8. **Journal.** Append a session entry to `progress/journal/YYYY-MM-DD.md` (format in protocol §7; headings may stay in English, content in the course language).
9. **Close.** Tell the learner: what they showed they can do, what to practise (`course-exercise` set for this lesson), when reviews are due, the next suggested lesson (`next`). If signals appear (protocol §8), suggest `course-adapt`.

## Output

- Updated `progress/knowledge.json`, `progress/progress.json`, `progress/DASHBOARD.md` (via the script), appended `progress/journal/YYYY-MM-DD.md`.
- Conversation: the session itself; at the end a short recap (evidence recorded, next steps). Never paste the whole lesson; never reveal answers before the learner tries.

## Quality checklist

- [ ] One chunk at a time; the learner speaks at least as often as the tutor asks.
- [ ] Every check answered by the learner before feedback; hints given in ladder order.
- [ ] Feedback specific: what was right, what was wrong, why, and the misconception name.
- [ ] Every mastery change backed by a concrete observed answer recorded in `--result`.
- [ ] Misconceptions recorded with stable wording (same note text each time so counts accumulate).
- [ ] `skipped_proved` only with diagnostic evidence string.
- [ ] Journal appended; dashboard regenerated; next step stated.
- [ ] Course language throughout; terms per `language_notes`.

## Examples

- *Software (vi):* "dạy tôi C05-L03" → entry check on HTTP request lifecycle, three chunks on middleware ordering with a predict-the-order question each, learner puts auth before routing → misconception surfaced and corrected → mini-task done after hint 1 → `record` mastery 2 for `aspnet.middleware.pipeline` with that result, lesson `done`, journal written.
- *Spanish:* "review" → 6 due concepts; asks new sentences to translate; `ser-estar.states` failed → `record --failed-review --misconception "uses ser for temporary states"`; others pass at same mastery → intervals doubled.
- *Music theory:* "diagnostic MT-C02" → learner correctly builds and explains all diatonic triads → mastery 3 recorded with source `diagnostic`; lessons MT-C02-L01..L03 set `skipped_proved --evidence "diagnostic 2026-12-17: 8/8 triads, explained"`.
