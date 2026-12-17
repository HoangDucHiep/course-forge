---
name: course-syllabus
description: Write the detailed syllabus of one unit ("course") in a course workspace — modules, lessons with measurable Bloom-verb objectives, concept IDs, prerequisites, time estimates, visual flags, exercise slots, entry check, gate and capstone link — for any subject (software, languages, music, photography, math…). Use when the user says "write the syllabus for C03", "plan the lessons of unit X", "break this course into lessons", or when course-progress reports a unit without a syllabus. Also re-renders syllabus.md from syllabus.json.
argument-hint: "[workspace] <unit-id> [render]"
---

# Course Syllabus

Turn one roadmap unit into `units/<ID>-<slug>/syllabus.json` + `syllabus.md`: a lesson-by-lesson plan that the lesson, exercise, teach and progress skills can execute and track.

## Inputs

- Workspace (folder with `course.json`). Discovery: path given → CWD → `courses/*/course.json`; several → ask; none → `course-init`.
- Unit ID (`C03`, `CP`, `E01`). If omitted: the first unit in phase order whose syllabus does not exist (`course_state.py next` prints it).
- Optional mode `render`: regenerate `syllabus.md` from the existing `syllabus.json` without changing the plan (other skills call this after status changes).
- References:
  - `../course-init/references/data-model.md` — §5 `syllabus.json` shape, §2 IDs, §4 unit statuses.
  - `references/objectives-and-concepts.md` — Bloom verbs, concept granularity and naming, sequencing, effort estimation, visual flags, entry checks and gates.
  - Template: `<ws>/_system/templates/syllabus.md` if present, else `../course-init/assets/templates/syllabus.md`.
  - Script: `../course-progress/scripts/course_state.py`.

## Workflow

1. **Load context.** Read `course.json` (language, `language_notes`, `level_scale`, `audience`, `lesson.default_minutes`, `lesson.sections`, `capstone`, `quality_rules`), `roadmap.json` (the unit, its phase, `depends_on`, outcomes, modules, gate, capstone increment, `sources`, `notes`), and `GAPS.md` rows placed in this unit. Read the syllabi of every unit in `depends_on` (transitively) and collect their concept IDs — these are the prerequisites you may reference.
2. **Guard.**
   - Unit not in `roadmap.json` → stop; suggest `course-roadmap` (or `course-adapt` if the learner has started).
   - Syllabus already exists: if any of its items in `progress.json` is not `not_started`, do not restructure — hand the proposed change to `course-adapt`. Otherwise show the diff, get a "yes", bump `version`.
   - Mode `render` → skip to step 8.
3. **Gather material.** Roadmap topics + outcomes; each `sources` entry (read the cited `_sources/…` sections); gap items. Note topics that the roadmap assigned here but that clearly need a concept from a unit not in `depends_on` — report them instead of silently teaching them.
4. **Refine outcomes** (3–8, observable; follow the roadmap count unless it is clearly too many) from the roadmap unit; every outcome must be assessed by the gate and supported by at least one lesson objective.
5. **Design modules and lessons** (see `references/objectives-and-concepts.md`):
   - 2–8 modules, each a coherent step toward the outcomes, ending in something the learner can do; 2–7 lessons per module.
   - **Module IDs:** start from the roadmap's modules and keep their IDs. You may merge, split or reorder to make a better sequence; when you do, (a) never reuse an ID for different content, (b) record `"roadmap_module_map": {"<old-id>": "<new-id>"}` in `syllabus.json`, (c) in step 9 copy the final module list (id, title, topics) back into the roadmap unit, and (d) rewrite old module IDs in `MIGRATION-MAP.md` if that file exists. This is allowed only while no item of the unit has started; afterwards it is a `course-adapt` change.
   - Lesson IDs numbered across the unit (`C03-L01`, `C03-L02`, …), never per module. Slugs ASCII lowercase kebab (≤ 5 words; transliterate/translate non-Latin titles).
   - Per lesson: `title` (course language), 2–4 `objectives` (Bloom verb + object + condition), 1–4 new `concepts`, `prerequisites` (concept IDs only from this unit's earlier lessons or from dependency units), `est_minutes`, `visual` (`none` | `recommended`), `exercises`, `status: "planned"`, `file: "lessons/<ID>-<slug>.md"`.
   - `exercises`: `"exercises/<LESSON-ID>.md"` when the lesson deserves its own exercise set; otherwise omit the key (the module set covers it). Every module gets `"exercises": "exercises/<MODULE-ID>.md"` unless it is purely conceptual.
   - Order lessons so no lesson uses a concept taught later (topological order); prefer an early end-to-end lesson, then deepen.
6. **Define concepts.** Add every concept taught in this unit to the `concepts` map (`title`, one-line `summary`, course language). IDs: `<area>.<topic>[.<subtopic>]`, lowercase kebab, globally unique — grep other syllabi before creating; reuse an existing ID as a prerequisite instead of redefining it. Use the unit's `concept_areas` from `roadmap.json` as the first segment (an area may be shared by several units; do not invent a synonym area such as `http-api` next to `http`).
   - **Forward references:** run `validate` first and read the warnings `prerequisite <id> not defined` / `concept <id> is not defined` that fall in this unit's `concept_areas` (other syllabi, increments, exercises referenced them before this syllabus existed). Define concepts with **exactly those IDs** when they fit; if one does not fit, list it in your reply so the referencing file can be fixed.
   - **Prerequisites into units without a syllabus yet:** use the target unit's `concept_areas` and the most obvious name (`<area>.<topic>`); they will show as warnings until that unit's syllabus adopts them (see above). Define only concepts some lesson here actually teaches. Background the learner should bring from outside the course — or from a dependency unit that defines no concepts (e.g. an orientation unit) — goes in `entry_check`, not in `prerequisites`; leaving a first lesson's `prerequisites` empty is fine.
7. **Entry check, gate, capstone.**
   - `entry_check`: 2–5 diagnostic questions/tasks covering the prerequisites *and* the unit's easiest lessons, each mapped (in the Markdown) to the lessons it could let the learner skip. Skipping still requires evidence via `course-teach` diagnostic.
   - `gate`: `{ "id": "GATE-<UNIT>", "description", "evidence": [...] }` — refine the roadmap gate; each evidence item names the artifact/performance and the pass criterion; together they cover every outcome.
   - `capstone_increment`: `"capstone/increments/<UNIT>.md"` (workspace-relative) when the course has a capstone and the roadmap gives this unit an increment; otherwise omit the key. Link each lesson that contributes to it in `syllabus.md`. If `capstone/increments/<UNIT>.md` already exists with `status: provisional` or empty `concepts`, fill its front-matter `concepts` with this unit's real concept IDs, turn plain-text lesson IDs in its steps into links, and remove `status: provisional` (no scope change — anything else goes to `course-adapt`).
8. **Write files.**
   - `units/<ID>-<slug>/syllabus.json` exactly per data-model §5 (`schema`, `unit`, `title`, `version`, `outcomes`, `entry_check`, `concepts`, `modules`, `gate`, `capstone_increment`). The folder slug equals the roadmap unit `slug`. Lesson `file`/`exercises` paths are relative to the unit folder.
   - `units/<ID>-<slug>/syllabus.md` from the template: translate headings into the course language, remove the template comment, fill the Mermaid module map (`flowchart LR`, ASCII node IDs, quoted labels), one table per module, concepts table, sources.
   - **Links:** link lessons, exercise sets and the capstone increment declared in this `syllabus.json` even before they exist — `validate` only *warns* about declared-but-unwritten files. Any other link (dependency syllabi, sources) must point to an existing file, otherwise write the plain ID/path in backticks.
9. **Update roadmap state.** In `roadmap.json` set this unit's `status` to `"syllabus"` if it was `"planned"` (leave `in_progress`/`done` alone), and sync the unit's `modules` if you changed them (step 5). In `ROADMAP.md` update the unit's status cell and link its title to the new `syllabus.md`.
10. **Register and validate.** Run `python -I <this-skill-dir>/../course-progress/scripts/course_state.py init-progress <ws>` then `… validate <ws>` (`python3` if needed). Fix every error you caused; explain remaining warnings (e.g. a prerequisite from a unit whose syllabus does not exist yet).

## Output

- `units/<ID>-<slug>/syllabus.json`, `units/<ID>-<slug>/syllabus.md`; updated `roadmap.json` + `ROADMAP.md` status; new items in `progress/progress.json` (lessons, `-EX` sets, `CAP-<UNIT>`, `GATE-<UNIT>`).
- Reply (course language, ≤ ~30 lines): module → lesson list with minutes; total estimated hours vs the roadmap estimate (explain a big difference); new concepts count; lessons flagged `visual: recommended`; out-of-unit dependencies or open questions; next step (`course-lesson <first lesson>`, or `course-teach` diagnostic using the entry check; `course-capstone increment <UNIT>` if applicable).

## Quality checklist

- [ ] Every outcome ← ≥ 1 lesson objective, and → assessed by a gate evidence item.
- [ ] Objectives use observable Bloom verbs (no "understand", "know", "learn about"); higher-order verbs appear by the end of each module.
- [ ] Each lesson introduces 1–4 concepts; every listed concept is defined in some syllabus; IDs unique across the workspace.
- [ ] Prerequisites point only backwards (earlier lesson or dependency unit); none points to outside-the-course knowledge.
- [ ] `est_minutes` fits the session length in `course.json` (split lessons > 1.5× default); total hours within ~±30 % of the roadmap estimate or explained.
- [ ] Exercise slots, entry check, gate and capstone link present (capstone only if the course has one).
- [ ] Markdown links only to existing files; `validate` passes with no errors.

## Examples

**Software — C05 "HTTP APIs" (vi).** M1 First endpoint (L01 request/response cycle, L02 routing & status codes), M2 Validation & errors (L03, L04), M3 Persistence (L05–L07), M4 Hardening (L08–L09). Concepts `http.status-codes`, `api.validation.problem-details`, … L01 flagged `visual: recommended` (request lifecycle animation). Gate: CRUD API with tests + a reviewed error-handling decision record.

**Human language — C03 "Food & shopping" (en, A1).** M1 Ordering (L01 counters & numbers, L02 polite requests with ください), M2 At the shop (L03 asking prices, L04 sizes/colours), M3 Handling surprises (L05 "sorry, again please"). Concepts `ja.counters.general`, `ja.request.kudasai`, `ja.vocab.food-ordering`. Gate: typed role-play at a restaurant scored by rubric + 30 s self-recorded order checked against a checklist.

**Creative — C01 "Camera & exposure" (vi, beginner).** M1 Light meter & modes, M2 Exposure triangle (L03 flagged `visual: recommended`: interactive triangle simulator), M3 Field drill. Concepts `photo.exposure.triangle`, `photo.metering.modes`, `photo.histogram.reading`. Gate: 6-photo set across three lighting conditions, no clipped highlights in at least 5, with settings explained.
