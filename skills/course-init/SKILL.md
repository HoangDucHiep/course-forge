---
name: course-init
description: Create a new course workspace (course.json, folders, per-workspace templates, empty progress/knowledge state) for any subject — software, a human language, music, photography, math, cooking, exam prep. Use when the user says "start a new course", "set up a course on X", "create a learning program", "init course workspace", or when another course-* skill finds no course.json. Also edits course settings later (language, verification, lesson sections).
argument-hint: "[subject or goal] [--path <workspace-dir>]"
---

# Course Init

Interview the learner, then create a valid `course-forge/1` workspace that every other `course-*` skill can build on.

## Inputs

- Subject / goal in the user's words (may be vague: "I want to learn Japanese").
- Optional: target folder, existing material to import, decisions already made in the conversation.
- Reference files (relative to this skill folder):
  - `references/data-model.md` — the schema. Every file you write must match it exactly.
  - `references/interview.md` — question bank, defaults, and domain presets (software, human language, creative/practical skill, academic/exam).
  - `assets/templates/*.md` — lesson, syllabus, exercise, solution, capstone, increment templates.
  - State script: `../course-progress/scripts/course_state.py` (Python 3 stdlib).

## Workflow

1. **Check for an existing workspace.** A workspace is a folder containing `course.json`. Look at the path the user gave, then CWD, then `courses/*/course.json`.
   - Found and the user wants a *new* course → continue with a new id.
   - Found and the user wants to *change settings* → go to step 11 (Edit mode).
2. **Collect what is already known.** Extract answers from the request and conversation first; never re-ask something already answered.
3. **Interview for the rest** using `references/interview.md`. Ask in one compact batch (max ~8 questions), each with a proposed default the user can accept with "ok". Required answers:
   - goal (outcome in observable terms, e.g. "order food and chat about hobbies for 10 min", "shoot a sellable landscape set", "get hired as a junior X")
   - instruction `language` (the language lessons are written in — for a language course this is usually the learner's native language, *not* the language being learned) and `language_notes` (terminology/script conventions)
   - audience start level + constraints (time per week, budget, equipment, how work can be shown: text, code, files, photos, audio)
   - `level_scale` + `target_level` (use a domain standard if one exists: CEFR/JLPT, grade levels, Fresher/Junior…)
   - tools/materials (`stack`), verification (`verify`), optional lesson sections, capstone idea (or none)
   Pick the closest preset in `references/interview.md` to fill defaults; say which preset you used.
4. **Derive identity.** `id` = ASCII lowercase kebab slug of the subject (≤ 4 words, transliterate non-Latin titles). `title` in the course language. `domain` = short kebab tag (`software-engineering`, `language-learning`, `photography`, `music-performance`, `mathematics`, `culinary`, `exam-prep`, …). `created` = today (ISO).
5. **Decide the workspace path.** Default `courses/<id>/` under the current project root; use the user's path if given. Refuse to overwrite an existing `course.json` — switch to Edit mode instead.
6. **Write `course.json`** exactly per `references/data-model.md` §3:
   - `verify`: `{ "enabled": false }` unless there is a real, runnable check (compiler, test runner, linter, script). Never invent one. If enabled, fill `code_language`, `command`, `how`.
   - `lesson.sections`: the four optional keys `how_it_works`, `in_practice`, `real_world_questions`, `capstone_increment` — set each from the preset/answers. `capstone_increment` must be `false` when there is no capstone.
   - `format`: `{ "default": "markdown+mermaid", "visuals": "html-on-request" }` unless the user asked otherwise.
   - `capstone`: `{ "title": "…", "evidence_location": "" }` — `evidence_location` is where evidence lives (git repo, portfolio folder, recordings folder). Use `{ "title": "", "evidence_location": "" }` and section `capstone_increment: false` if the learner declines a capstone.
   - Put honesty/style rules the learner cares about in `quality_rules` (array of strings, course language) — e.g. version-check marker, "no invented numbers", script conventions.
7. **Create the layout** (data-model §1):
   ```
   <ws>/course.json
   <ws>/ADAPTATIONS.md          # header + empty table, course language headings
   <ws>/_system/templates/      # copy ALL files from assets/templates/
   <ws>/units/                  # empty
   <ws>/capstone/increments/    # only if there is a capstone
   <ws>/progress/journal/
   <ws>/_sources/               # only if importing material: copy it here, never edit it afterwards
   ```
   `ADAPTATIONS.md` body: a title, one line explaining it is append-only, then the table header
   `| ID | Date | Trigger (data) | Change | Files touched | Decision |` with `|---|---|---|---|---|---|` (headings translated).
8. **Customise the workspace templates** (only the copies in `_system/templates/`, never `assets/`):
   - If the preset says so, rename or repurpose optional section headings for the domain (e.g. *Real-world questions* → *Role-play* for a language course; *How it works* → *How the camera sees it* for photography). Keep the `(optional: <key>)` markers so other skills can still toggle them.
   - Add domain-specific *core* sections only when the learner asked or the preset lists them (e.g. vocabulary + pronunciation block for languages; shot list for photography). Insert them between existing sections and keep numbering consistent.
   - Do not translate the templates wholesale — the generating skills translate headings at write time.
9. **Initialise state:** run
   `python -I <this-skill-dir>/../course-progress/scripts/course_state.py init-progress <ws>`
   (use `python3` if `python` is missing). This creates `progress/progress.json` and `progress/knowledge.json`. Without Python, write them by hand: progress `{ "schema": "course-forge/1", "learner": { "name": "", "started": "<today>" }, "current": {}, "items": {} }`, knowledge `{ "schema": "course-forge/1", "concepts": {} }`.
10. **Validate:** run `course_state.py validate <ws>`; fix every error you caused.
11. **Edit mode** (existing workspace): change only the fields the user asked for, then validate. Warn before changes that invalidate content already written — `language` (existing lessons stay in the old language), `verify` (old code is unverified under the new command), turning off `capstone_increment` (existing increments are orphaned). Curriculum changes are not done here: route them to `course-adapt`.

## Output

- Files: `course.json`, `ADAPTATIONS.md`, `_system/templates/*.md`, `progress/progress.json`, `progress/knowledge.json`, empty folders (add a `.gitkeep` only if the project uses git and the folder would otherwise vanish).
- Reply (in the course language): workspace path; a 6–10 line summary of the settings (goal, language, levels, verify, sections, capstone); which preset was used and any assumption you made; the next step:
  - existing material in `_sources/` → "run course-roadmap in audit mode"
  - otherwise → "run course-roadmap to create the roadmap"
  - optional: a placement diagnostic later via course-teach.

## Quality checklist

- [ ] `course.json` has every key from data-model §3 and nothing contradicts it; `schema` = `course-forge/1`.
- [ ] `language` is a BCP-47 tag for the **instruction** language; the language being learned (if any) is in `subject_language`, script/terminology conventions in `language_notes`.
- [ ] `verify.enabled` is `false` unless a real command exists and the learner has the tool.
- [ ] `level_scale` ids are short and stable; `target_level` is one of them; each level has a one-line observable description.
- [ ] Constraints that limit evidence (no microphone, no camera, no paid tools) are written down so later skills design feasible exercises.
- [ ] No curriculum content was written (that is course-roadmap's job).
- [ ] `validate` passes.

## Examples

**Software (Vietnamese instruction).** "Set up a backend course in .NET for me, Vietnamese." → preset *software*; `language: "vi"`, `language_notes` "keep English technical terms"; `level_scale` Fresher/Junior; `verify` `{ enabled: true, code_language: "csharp", command: "dotnet build", how: "…" }`; all four sections on; capstone "Orders & Payments Platform".

**Human language (English instruction).** "I want conversational Japanese for a trip in 6 months, 4 h/week." → preset *human-language*; `language: "en"`, `language_notes` "Japanese in kana/kanji with furigana-style readings in parentheses until JLPT N4 kanji; romaji only in C01"; `level_scale` CEFR A0–A2 (target A2); `verify.enabled: false`; `how_it_works` on (renamed *How the grammar works*), `in_practice` on (*In real life*), `real_world_questions` on (renamed *Role-play*); constraints: "speaking practised as typed dialogue + self-recorded audio, self-assessed with a checklist"; capstone "10-minute trip conversation set".

**Creative/practical (Vietnamese instruction).** "Dạy tôi chụp ảnh phong cảnh, tôi có máy mirrorless." → preset *creative-practical*; `language: "vi"`; `stack` ["Mirrorless camera (manual mode)", "Tripod", "Lightroom or darktable"]; `level_scale` beginner/intermediate/portfolio; `verify.enabled: false`; `real_world_questions` off; evidence = photo files with EXIF + short notes; capstone "12-image landscape portfolio".
