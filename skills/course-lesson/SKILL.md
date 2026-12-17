---
name: course-lesson
description: Write one lesson (or a range of lessons) of a course-forge course from its syllabus entry, using the workspace lesson template — first-principles explanation, Mermaid diagram, worked example, self-check questions with answers, practice, and hidden teacher-notes for the AI tutor. Verifies code when the course enables verification and marks the lesson drafted. Use when the learner or author says "write lesson C05-L03", "draft the lessons of module M2", "generate the next lesson", "rewrite this lesson", for any subject (programming, human languages, music, photography, math, cooking, exam prep…).
argument-hint: "[workspace] <lesson-id | lesson-id..lesson-id | module-id>"
---

# Course lesson

Turn a syllabus lesson entry into a complete, self-study-ready lesson file that a human can read alone and `course-teach` can tutor from.

## Inputs

- **Workspace**: folder containing `course.json`. If not given: CWD, then `courses/*/course.json`; ask if several; if none, point to `course-init`.
- **Target**: a lesson ID (`C05-L03`), a range (`C05-L03..C05-L06`), or a module ID (`C05-M2` = all its lessons). If none given, take the first lesson with `status: planned` in the current unit (`progress.json → current.unit`).
- Optional: author notes ("more examples", "shorter", "focus on X"), a rewrite request for an existing lesson.

## Workflow

1. **Load context.** Read `course.json` (language, `language_notes`, `level_scale`, `verify`, `lesson.sections`, `quality_rules`, `stack`), the unit's `syllabus.json`, and `roadmap.json` (unit summary, outcomes, capstone increment). Read data rules in `../course-init/references/data-model.md` if unsure of any field.
2. **Check preconditions.** The lesson must exist in `syllabus.json`. If the unit has no syllabus, stop and point to `course-syllabus`. If the lesson file already exists and is `reviewed`, do not overwrite: ask, or write a rewrite proposal. Rewriting a lesson the learner has already started (`progress.json` status ≠ `not_started`) that changes objectives/concepts is a curriculum change → route to `course-adapt`; wording/clarity fixes are fine (bump front-matter `version`).
3. **Gather neighbours.** Read the previous lesson (continuity, no repetition) and the syllabus entries of the next lesson (do not pre-teach it). For each prerequisite concept, find the lesson that teaches it (search all `units/*/syllabus.json`) so the entry check can link to it. Read `_sources/` material listed in the roadmap unit `sources`, if any, as raw input — rewrite, never copy blindly.
4. **Pick the template.** `<workspace>/_system/templates/lesson.md` if present, else `../course-init/assets/templates/lesson.md`. Keep core sections; include optional sections only where `course.json → lesson.sections.<key>` is true; drop the template's instruction comment.
5. **Plan before writing** (internally): the one big idea; 2–4 chunks that build it; the single most useful diagram (see diagram guide); the worked example's steps; the 2–3 misconceptions you will design distractors from; what counts as mastery evidence 2/3/4 per concept.
6. **Write the lesson** in the course language, following `references/lesson-writing-guide.md`:
   - Translate every heading; keep technical terms per `language_notes`.
   - Objectives = the syllabus objectives (Bloom verbs, measurable). Every objective must be exercised by at least one check question or the mini-task.
   - Every question's answer goes in `<details>`; tag each check item with `` `[concept-id]` `` from the lesson's `concepts`.
   - Mermaid by default. If an interactive visual would add real value (state changes over time, parameter play, spatial intuition), set front-matter `visual: recommended`, keep a Mermaid/ASCII version in section 2, and suggest `course-visual` in your reply. Do not write HTML here.
   - Fill the `teacher-notes` HTML comment completely (misconceptions → surface → correct, Socratic questions, hint ladder, mastery evidence per concept). `course-teach` depends on it.
   - Link the exercise file `../exercises/<LESSON-ID>.md` even if it does not exist yet; mention `course-exercise` in the reply if missing. Link capstone increment `../../../capstone/increments/<UNIT>.md` only if that section is enabled.
   - Apply every rule in `course.json → quality_rules` (e.g. version-check markers, "when not to use", no invented numbers).
7. **Verify** (only if `course.json → verify.enabled` is true): follow the verification procedure in `references/lesson-writing-guide.md` §7. Fix failures and re-run. If verification is disabled or impossible in this environment, do not claim the content was verified; say what was not checked.
8. **Save** to the path in the syllabus `file` field (`units/<UNIT>-<slug>/lessons/<LESSON-ID>-<slug>.md`). Front-matter: `status: drafted`, `version` (1 or bumped), `visual` as decided.
9. **Update syllabus.json**: set the lesson's `status` to `drafted` (never `reviewed` — that needs a human or `course-adapt` review) and `visual` to `recommended` if flagged. If the unit status in `roadmap.json` is still `planned`, leave it; this skill does not change unit status. Then refresh `syllabus.md` the way `course-syllabus` mode `render` does (regenerate it from `syllabus.json`) so its table shows the new status and link.
10. **Validate**: `python -I ../course-progress/scripts/course_state.py validate <workspace>` (resolve the path relative to this skill folder). Fix errors you caused (broken links are expected only for not-yet-written exercise/visual files — report them, do not create placeholder files).
11. For a range: repeat 3–10 per lesson, in order, keeping continuity; stop and report if a lesson cannot be written (missing syllabus data).

## Output

- Files: `units/<unit>/lessons/<LESSON-ID>-<slug>.md` per lesson; `syllabus.json` status updates.
- Reply (in the course language, short): lessons written with paths; verification result (passed / failed-and-fixed / not run and why); `visual: recommended` flags; missing follow-ups (exercise file → `course-exercise`, visual → `course-visual`); remaining validate warnings; suggest `course-teach <LESSON-ID>` to study it.

## Quality checklist

- [ ] All learner-facing text in `course.json → language`; headings translated; terms per `language_notes`.
- [ ] Objectives measurable and each one checked by a question or the mini-task.
- [ ] Section 1 is a concrete real situation, not a definition.
- [ ] Section 2 explains from first principles; analogy (if any) states where it breaks; one Mermaid diagram that earns its place and renders (valid syntax, quoted labels with special characters).
- [ ] Worked example is runnable/practicable, built in steps with "what to observe".
- [ ] 4–6 check items, mixed types, distractors from real misconceptions, every answer explains why wrong options are wrong.
- [ ] No content from the next lesson; no repetition of the previous one beyond a one-line recall.
- [ ] `quality_rules` applied; no invented statistics; version-dependent claims marked.
- [ ] Teacher-notes complete; mastery evidence defined for every concept in front-matter.
- [ ] Verified per `verify`, or honestly reported as not verified.
- [ ] `validate` passes except known pending links.

## Examples

- *Software (vi course):* "write C05-L03" → reads syllabus entry "Middleware pipeline", writes Vietnamese lesson with a `sequenceDiagram` of a request through middleware, a runnable example (verified with the course's verify command), check questions with an ordering distractor, flags `visual: recommended` for an animated pipeline.
- *Human language (en course teaching Spanish, `verify.enabled: false`):* "draft module ES-M2" → writes lessons on ser vs. estar with a decision flowchart, dialogue-based worked examples, spot-the-mistake sentences; reply states nothing was machine-verified.
- *Photography:* "write the next lesson" → picks the first planned lesson "Exposure triangle", uses a flowchart of trade-offs, a step-by-step shooting exercise with what to observe in the photo, flags an interactive aperture/shutter/ISO simulator as `recommended`.
