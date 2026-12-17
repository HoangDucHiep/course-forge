---
name: course-exercise
description: Create tiered practice exercise sets (warm-up, core, debug/spot-the-mistake, review/critique, challenge) with a rubric and a separate spoiler-free solutions file for a course-forge lesson or module, and grade learner submissions (file, commit, or pasted text) against the rubric with specific feedback, recording mastery evidence and misconceptions. Use when the learner or author says "create exercises for C05-L03", "make practice for module M2", "grade C05-L03-EX #C1", "check my answer", "review my submission", for any subject (programming, languages, music, photography, math, cooking, exam prep…).
argument-hint: "[workspace] create <lesson-id|module-id> | grade <exercise-set-id> [#item] <submission>"
---

# Course exercise

Two modes: **create** an exercise set + solutions for a lesson or module; **grade** a learner's attempt and turn it into evidence.

## Inputs

- **Workspace** (folder with `course.json`; discover: CWD → `courses/*/course.json`; ask if several; none → `course-init`).
- **create**: a lesson ID (`C05-L03` → set `C05-L03-EX`) or module ID (`C05-M2` → set `C05-M2-EX`, mixes all lessons of the module). Optional focus (e.g. "more debug tasks").
- **grade**: the set ID (or lesson ID), optional item (`#C1`), and the submission: file path(s), a git commit/tag/branch, or text in the chat. If the item is missing, ask which one (or grade all submitted items).

Script: `../course-progress/scripts/course_state.py` (relative to this skill folder), run `python -I <script> <cmd> <workspace> …`.

## Workflow — create

1. **Load** `course.json` (language, `language_notes`, `verify`, `quality_rules`), the unit `syllabus.json`, the lesson file(s) (objectives, examples, §6 checks, teacher-notes misconceptions) and `knowledge.json` (known learner misconceptions on these concepts — target them).
2. **Template**: `<workspace>/_system/templates/exercise.md` and `solution.md` if present, else `../course-init/assets/templates/exercise.md` and `solution.md`. Translate headings; drop template comments.
3. **Design the tiers** (see `references/grading-guide.md` §1): warm-up (recall, ~5 min) → core (apply, 15–45 min, realistic context) → debug/spot-the-mistake → review/critique → challenge (transfer). Drop a tier only if it makes no sense for the subject; say which and why. Lesson set: ~1–2 items per tier. Module set: integrates lessons, fewer but larger items.
   - **Intentionally flawed artifacts** (spot-the-mistake, critique): when they are code and `verify.enabled`, put them in a fence marked with `verify.fragment_marker` (or the course's fragment convention) so verification skips them, and state the symptom (error message, wrong output, bad photo, awkward sentence) as it really appears — reproduce it in the scratch area when possible. The *fixed* version in the solutions file must verify.
4. **Each item**: ID (`W1`, `C1`, `D1`, `R1`, `X1`), title, `` `[concept-id]` `` tags (only concepts defined in syllabi), task, constraints, **observable** expected outcome / acceptance criteria, 1–2 hints in `<details>`. Use only skills taught up to this lesson (check prerequisites); never require the next lesson. No answers in the exercise file.
5. **Rubric**: start from the template rubric; add domain criteria (readability, safety, intonation, composition…) and per-item acceptance checks. Keep the mastery mapping line.
6. **Solutions** file: per item the answer/reference solution, why it works, alternatives and trade-offs, common wrong answers → misconception → lesson section to revisit, what a full-score answer includes. If `verify.enabled`, verify reference code per `../course-lesson/references/lesson-writing-guide.md` §7; otherwise do not claim verification.
7. **Save** `units/<unit>/exercises/<ID>.md` and `units/<unit>/solutions/<ID>.md` where `<ID>` is the lesson or module ID (matching the syllabus `exercises` path). If the syllabus lacks the path, add it (lesson `exercises` or module `exercises`) — that is filling a slot, not a curriculum change.
8. **Register & validate**: `init-progress <ws>` (registers `<ID>-EX` if the syllabus lists it), then `validate <ws>`; fix errors you caused.

## Workflow — grade

1. **Load** the exercise item, its rubric, the solutions file (for the grader only — never paste the reference solution unless the learner asks after grading), the lesson teacher-notes, and the concept's current state in `knowledge.json`.
2. **Read the submission.** File/folder: read it. Commit/tag: `git show`/`git diff` in the repo the learner names (read-only). Text: as given. If `verify.enabled` and the item is code, run `verify.command` on a scratch copy (never modify the learner's files); include results.
3. **Grade** per `references/grading-guide.md` §2–§3: check acceptance criteria one by one; score each rubric criterion 0/1/2; note hints the learner used; identify misconceptions (match wording to existing ones in knowledge.json so counts accumulate).
4. **Feedback** in the course language (format in grading guide §4): verdict, what works, issues by severity with *why* and a pointer to the lesson section, one concrete next step. For a failed item, offer a retry before revealing the solution; reveal only on request or after the retry.
5. **Record evidence** — one `record` per concept tagged on the item, mastery per the mapping in grading guide §3 (never lower mastery here; a clear failure on a concept already ≥ 2 uses `--failed-review`). Source `exercise`, ref `<SET-ID>#<item>`, concrete `--result`, `--misconception` if found.
6. **Update item status**: `set-status --item <SET-ID>` → `in_progress` while items remain, `done` when all core items (and the learner's chosen others) pass; `--score` = average rubric fraction across graded items; `--evidence` = commit/file/"chat YYYY-MM-DD".
7. **Journal** entry (Mode: exercise-grade) in `progress/journal/YYYY-MM-DD.md` per data-model §8; then `dashboard <ws>`.
8. If the same misconception now has count ≥ 2, or the learner fails core items repeatedly, suggest `course-adapt` (targeted exercise / remediation). Do not edit the curriculum yourself.

## Output

- create: `exercises/<ID>.md`, `solutions/<ID>.md`, syllabus `exercises` slot if it was empty; reply lists items per tier, concepts covered, verification status, validate result.
- grade: feedback message; `knowledge.json`, `progress.json`, journal, `DASHBOARD.md` updated; reply ends with the next step (retry, next item, review date, next lesson).

## Quality checklist

- [ ] Every objective of the lesson/module is exercised; every item tagged with defined concepts.
- [ ] Tiers progress in difficulty; core items have realistic context and observable acceptance criteria.
- [ ] Debug items contain one realistic, findable fault with a clear symptom.
- [ ] No solution leaks in the exercise file; hints are graded nudges, not answers.
- [ ] Solutions explain why and list common wrong answers with misconceptions.
- [ ] Grading is rubric-based, evidence-quoted, kind but direct; mastery mapping applied, never inflated.
- [ ] Learner files never modified; scratch copies only.
- [ ] Course language; `quality_rules` respected; validate passes.

## Examples

- *Software:* `create C05-L03` → W1 order the middleware list; C1 add request-timing middleware with acceptance checks; D1 auth placed after endpoints → 401 never returned; R1 review a teammate's pipeline; X1 design per-tenant rate limiting. Reference code verified.
- *Human language:* `grade ES-L07-EX #C1` with a pasted email in Spanish → criteria: task achieved, ser/estar accuracy, register; 1/2 on accuracy; misconception "uses ser for temporary states" (count → 2) recorded; suggests `course-adapt`.
- *Photography:* `grade PH-M2-EX` with a folder of 5 photos + settings notes → checks exposure choices against the brief, records mastery 3 for `photo.exposure.triangle`, set `done` with score 0.8.
