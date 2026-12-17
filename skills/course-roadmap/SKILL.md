---
name: course-roadmap
description: Build the program-level roadmap of a course workspace — phases, units ("courses"), dependencies, outcomes, gates, capstone arc and electives — for any subject (software, languages, music, photography, math, exam prep…). Mode `create` designs it from the goal; mode `audit` consolidates existing messy or overlapping notes/roadmaps (dedupe, gap analysis, migration map). Use when the user says "make a roadmap", "plan the whole course", "restructure / merge / audit my learning notes", or after course-init.
argument-hint: "[workspace] [create|audit] [source paths…]"
---

# Course Roadmap

Turn a goal (and optionally existing material) into `roadmap.json` + `ROADMAP.md`: an ordered, gap-checked set of units the learner can trust.

## Inputs

- Workspace (folder with `course.json`). Discovery: path given → CWD → `courses/*/course.json`; several → ask; none → tell the user to run `course-init` first.
- Mode: `create` (default when there is no material) or `audit` (when the user points to existing notes, or `_sources/` is non-empty).
- References:
  - `../course-init/references/data-model.md` — §4 `roadmap.json` shape, §2 IDs. Do not deviate.
  - `references/audit-method.md` — inventory → dedupe → gap analysis → migration map.
  - `references/roadmap-md-structure.md` — required sections of `ROADMAP.md`, Mermaid rules, unit sizing.
  - Script: `../course-progress/scripts/course_state.py`.

## Workflow

1. **Load context.** Read `course.json` fully: `goal`, `audience`, `level_scale`, `target_level`, `stack`, `capstone`, `language`, `language_notes`, `quality_rules`. Read `roadmap.json` / `ROADMAP.md` if present.
2. **Guard against silent curriculum changes.** If `progress/progress.json` has any item with status other than `not_started`, the learner has started: do **not** restructure. Hand over to `course-adapt` with a summary of what you would change. If a roadmap exists but nothing is started, show the planned diff and get a "yes" before overwriting; bump `version`.
3. **Build the competency frame** (both modes): list what a person at `target_level` must be able to *do*, grouped by the dimensions in `references/audit-method.md` §3. 15–40 competencies, each an observable verb phrase. This is the yardstick for coverage — show it to the learner in the reply (short form).
4. **Mode `audit` only** — follow `references/audit-method.md`:
   1. Copy the source material into `<ws>/_sources/` (keep the original folder names; never edit afterwards).
   2. Inventory every heading/topic with its source location (`file §n`).
   3. Normalise and cluster; mark duplicates, overlaps, depth conflicts, ordering problems, outdated claims.
   4. Map each cluster to a unit/module, an elective, or *dropped* (with reason).
   5. Gap analysis against the competency frame → `GAPS.md`.
   6. Write `MIGRATION-MAP.md` (every inventoried item appears exactly once).
5. **Design units** (both modes):
   - Group competencies (and, in audit mode, clusters) into units of one coherent capability. Sizing and count rules: `references/roadmap-md-structure.md` §2.
   - IDs: core `C01…C99` in learning order, cross-cutting practice `CP` (habits that run alongside every unit, e.g. version control hygiene, daily speaking, weekly photo walk), electives `E01…`.
   - `CP` is a normal unit object in `units[]`: put it in its own phase `{"id": "X", "title": "<cross-cutting>"}`; each of its modules names in its title which phase it runs alongside; it has outcomes, a gate (evidence accumulated over the program) and may have a capstone increment `CAP-CP`. `depends_on` is usually `[]`. Slugs: ASCII lowercase kebab.
   - Per unit fill every field of data-model §4: `phase`, `level` (from `level_scale`), `status: "planned"`, `depends_on` (only real prerequisites — keep the graph a DAG, minimal edges), `summary`, 3–8 `outcomes` (observable, learner-facing, course language), `modules` (2–8, each with `topics`; a draft that `course-syllabus` may refine), `concept_areas` (1–4 short lowercase ID prefixes this unit owns, e.g. `http`, `grammar`, `exposure`; avoid synonyms across units), `gate` (`description` + concrete `evidence` list), `capstone_increment` (one sentence, or `""` when the course has no capstone), `est_hours`, `sources` (audit mode: `_sources/...` paths with §), `notes`.
   - Group units into 3–6 `phases` with a one-line `goal` each; phase `units` lists them in study order.
   - Push depth beyond `target_level` into electives (`status: "backlog"`, `depends_on`, `summary`, `topics`).
6. **Design the capstone arc** (skip if `course.json → capstone.title` is empty): one increment per core unit where it makes sense (`CAP-<UNIT>`), each adding a visible capability; later increments never require knowledge from later units. Fill `roadmap.json → capstone`.
7. **Check sequencing:** every topic is taught before it is used; walk units in phase order and list any forward reference — fix by moving topics or adding a `depends_on`. Check total `est_hours` against `audience.constraints` and state the implied duration honestly (as an estimate).
8. **Write `roadmap.json`** (schema `course-forge/1`, `version` 1 or bumped). All learner-facing strings in the course language; IDs/slugs ASCII.
9. **Write `ROADMAP.md`** following `references/roadmap-md-structure.md`, headings in the course language. Link to `units/<ID>-<slug>/syllabus.md` **only if that file exists** (otherwise plain text) — `validate` fails on broken links.
10. **Run** `python -I <this-skill-dir>/../course-progress/scripts/course_state.py validate <ws>` (or `python3`). Fix every error you caused (unknown `depends_on`, cycles, bad IDs, broken links).
11. **Reply** (see Output) and propose the next step: `course-syllabus` for the first unit (and `course-capstone create` if there is a capstone).

## Output

- `roadmap.json`, `ROADMAP.md`.
- Audit mode also: `_sources/…` (copied material), `MIGRATION-MAP.md`, `GAPS.md` (both in the workspace root, course language).
- Reply (course language, ≤ ~40 lines): the competency frame in short form; phase → units list with est. hours; capstone arc in one line per increment; in audit mode the top duplicates merged, top gaps filled (with severity) and anything dropped; the assumptions you made; the next command.

## Quality checklist

- [ ] Every competency in the frame is covered by at least one core unit outcome, or explicitly deferred to an elective with a reason.
- [ ] Unit outcomes are observable ("Build…", "Hold…", "Diagnose…", "Shoot…"), not "Understand X".
- [ ] `depends_on` graph is acyclic and minimal; phase order respects it.
- [ ] Each gate names concrete evidence (artifact, recorded performance, passed check), not "feels confident".
- [ ] Nothing beyond `target_level` sits in core units without a reason in `notes`.
- [ ] Audit mode: every inventoried source item appears once in `MIGRATION-MAP.md`; nothing silently dropped.
- [ ] No invented statistics (job-market numbers, "80% of interviews ask…"). Version-dependent items marked per `quality_rules`.
- [ ] `validate` passes; ROADMAP.md links only to existing files.

## Examples

**Create — conversational Japanese (en, A0 → A2).** Frame: greet/introduce, order food, ask directions, shop, small talk about hobbies, handle "I didn't understand", read kana signs… Units: C01 Kana & sounds, C02 Self-introduction & politeness, C03 Food & shopping, C04 Directions & transport, C05 Past/plans small talk, C06 Trip survival scenarios; CP Daily 15-min review & shadowing; E01 Kanji N4 set. Capstone "trip conversation set", one scene per unit.

**Audit — messy backend notes (vi, Fresher → Junior).** 16 legacy files copied into `_sources/legacy-roadmaps/`; inventory 300+ headings; HTTP basics appeared in 4 files → merged into one unit; gaps found (e.g. structured logging, migration strategy) flagged *critical*; advanced performance tuning moved to an elective; `MIGRATION-MAP.md` maps every `file §n` to `Cxx-My` or *elective* or *dropped (duplicate of …)*.

**Create — landscape photography (vi, beginner → portfolio).** Units: C01 Camera & exposure, C02 Light & timing, C03 Composition, C04 Field workflow & safety, C05 Editing, C06 Sequencing a portfolio; gates are photo sets meeting a rubric; capstone "12-image portfolio" grows by 2 images per unit.
