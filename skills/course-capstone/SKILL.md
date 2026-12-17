---
name: course-capstone
description: Design, extend and review the single capstone project that grows across a whole course-forge program — mode create writes capstone/CAPSTONE.md from the roadmap's capstone arc, mode increment writes the brief for one unit's increment (capstone/increments/<UNIT>.md) with acceptance criteria and rubric, mode review grades a submitted increment against its checklist and rubric, records mastery evidence and sets CAP-<UNIT> status. Use when the learner or author says "design the capstone", "write the capstone increment for C05", "review my capstone submission", "is my project ready", for any subject (software, human languages, music, photography, math, cooking, exam prep…).
argument-hint: "[workspace] <create | increment <UNIT-ID> | review <UNIT-ID> [submission]>"
---

# Course capstone

Own the program's one cumulative project: its vision (`CAPSTONE.md`), one brief per unit increment, and the review that turns a submission into evidence.

## Inputs

- **Workspace**: folder containing `course.json`. If not given: CWD, then `courses/*/course.json`; ask if several; if none, point to `course-init`.
- **Mode** (infer from the request if not stated):
  - `create` — no `capstone/CAPSTONE.md` yet, or the author asks to design the capstone.
  - `increment <UNIT-ID>` — write `capstone/increments/<UNIT-ID>.md`. Default unit: `progress.json → current.unit`.
  - `review <UNIT-ID> [submission]` — submission = repo tag/commit/branch, file path(s), link, pasted text, photos/recordings described by the learner.
- Optional: author notes ("make it smaller", "use a cooking-blog domain", "the learner wants a portfolio for job applications").

## Workflow

### Common first steps
1. **Load context.** Read `course.json` (language, `language_notes`, `goal`, `audience`, `stack`, `level_scale`, `verify`, `capstone`, `quality_rules`), `roadmap.json` (units, `capstone` arc, outcomes), and if present `capstone/CAPSTONE.md` and `progress/progress.json`. Check field meanings in `../course-init/references/data-model.md`.
2. **Pick templates.** `<workspace>/_system/templates/capstone.md` / `increment.md` if present, else `../course-init/assets/templates/capstone.md` / `increment.md`. Translate every heading into the course language; drop the template's instruction comments.
3. Read `references/capstone-design.md` before designing anything (sizing, acceptance criteria, rubrics, portfolio framing).

### Mode `create`
4. If `CAPSTONE.md` exists and any `CAP-*` item in `progress.json` is not `not_started`, do **not** rewrite it: changes to the vision or arc go through `course-adapt`. Otherwise continue.
5. **Derive the project.** Start from `roadmap.json → capstone` (title, summary, increments) and `course.json → capstone`. When a unit's `capstone_increment` text (detailed) disagrees with the arc's one-line `summary`, the **unit text wins**; list the disagreement in your reply so `course-roadmap` can sync the arc. Cross-cutting units (e.g. `CP`) may have an increment row too (`CAP-CP`). If the roadmap has no capstone arc, design one per `references/capstone-design.md` §1–2 and propose it to the author before writing (the roadmap is owned by `course-roadmap`; adding the arc there is a roadmap change — ask, then edit `roadmap.json → capstone` and bump its `version` only with approval).
6. **Write `capstone/CAPSTONE.md`**: vision, domain story, in/out of scope, constraints, target shape (one main Mermaid diagram: architecture, outline, piece structure — whatever fits the subject; an extra increment-arc timeline is optional), increment arc table (one row per unit that has a `capstone_increment`, in roadmap order, with evidence marker e.g. tag `cap-c05`), rules (cumulative, regression), whole-capstone Definition of Done, overall rubric (3 levels per dimension), portfolio framing section per §5.
7. Every increment row must map to a roadmap unit's outcomes. Flag units with no increment and increments with no unit.

### Mode `increment`
8. Require `CAPSTONE.md` (else run `create` first). Prefer the unit's `syllabus.json`. If it does not exist yet you may still write the increment from the roadmap unit (modules, outcomes, `capstone_increment`) **but**: set front-matter `concepts: []` and `status: provisional`, reference modules by ID in plain text (no links to lessons that do not exist), and say in the reply that `course-syllabus` will fill concepts and lesson links. Never invent concept IDs.
9. If the increment file exists and `CAP-<UNIT>` is already `in_progress`/`done`, do not change acceptance criteria silently — route to `course-adapt`. Clarifications that do not change scope are fine (bump front-matter `version`).
10. **Design the increment** per `references/capstone-design.md` §2–4:
    - Goal: what the project can do after this increment that it could not before.
    - 2–5 user stories/tasks, each with Given/When/Then (or observable) acceptance criteria.
    - Non-functional requirements that this unit actually taught (tests, accessibility, pronunciation accuracy, exposure consistency…).
    - Suggested steps, each linked to the lesson that teaches it (`../../units/<UNIT>-<slug>/lessons/<LESSON-ID>-<slug>.md`) — link only to files that exist; otherwise write the lesson ID in plain text.
    - Out of scope (protects later increments).
    - Submission: evidence marker, decision record(s), journal note.
    - Review checklist incl. a regression item for earlier increments.
    - Rubric 0/1/2 per criterion; criteria map to concept IDs listed in front-matter `concepts`.
11. Front-matter: `id: CAP-<UNIT>`, `unit`, `depends_on` (previous increments), `concepts` (must exist in some syllabus `concepts` map — `validate` warns otherwise), `version`, optional `status: provisional`. Evidence tag convention: `cap-<unit-id lowercase>`. One piece of evidence may count for both the unit gate and its increment; say so in the brief when they overlap.
12. Ensure tracking: if `progress.json` has no `CAP-<UNIT>` item, run `python -I ../course-progress/scripts/course_state.py init-progress <ws>` (registers it when the syllabus has `capstone_increment`); if the syllabus lacks that field, tell the author to fix it via `course-syllabus` rather than editing the syllabus here.

### Mode `review`
13. Load `capstone/increments/<UNIT>.md`, the earlier increments it depends on, and the submission. If the submission is code and `verify.enabled` is true, run the configured verify command on it (and its tests if any); otherwise inspect what the learner provides. Never claim something was run or verified when it was not.
14. **Grade** strictly against the increment's acceptance criteria, review checklist and rubric (see `references/capstone-design.md` §4 for the default pass rule). For each criterion: met / partly / not met + the observable evidence (file/line, output, recording timestamp, photo). Run the regression item: earlier increments still work.
15. **Feedback** in the course language: what works (specific), top 1–3 fixes ordered by impact, one stretch suggestion, and portfolio note (how to describe this increment publicly). Ask 1–2 "explain your decision" questions when the decision record is missing or thin — the answers are evidence for mastery 4.
16. **Record evidence** per concept the rubric touched, via `python -I ../course-progress/scripts/course_state.py record <ws> --concept <id> --mastery <n> --source capstone --ref CAP-<UNIT> --result "<short>" [--misconception "<text>"]`. Mapping: criterion fully met without help → 3; met after hints/fixes in this review → 2; explained trade-offs convincingly or applied in a new way → 4; not met → do not raise mastery, record the misconception. Mastery never moves without evidence.
17. **Set status**: pass → `set-status <ws> --item CAP-<UNIT> --status done --score <0–1> --evidence "<tag/commit/file>"`; needs revision → `--status in_progress --score <0–1>` and list what to resubmit.
18. **Journal**: append to `progress/journal/YYYY-MM-DD.md` using the data-model §8 format, `Mode: capstone-review`.
19. If the review reveals a systemic gap (same concept failing across lessons, exercises and capstone), say so and suggest `course-adapt`; do not change the curriculum here.

### Always last
20. Run `python -I ../course-progress/scripts/course_state.py validate <ws>`; fix errors you caused. Regenerate the dashboard with `dashboard <ws>` after a review.

## Output

- `create`: `capstone/CAPSTONE.md` (and, only with approval, `roadmap.json → capstone`).
- `increment`: `capstone/increments/<UNIT>.md`; `progress.json` item registered.
- `review`: knowledge/progress updates through the script, journal entry, refreshed `DASHBOARD.md`.
- Reply (course language, short): file paths; for review — verdict, score, criterion table, top fixes, evidence recorded (concept → mastery a→b), next step (`course-teach`, resubmit, next unit, or `course-adapt`).

## Quality checklist

- [ ] One project across the program; every increment is cumulative and runnable/presentable on its own.
- [ ] Each increment exercises the unit's outcomes and nothing from later units.
- [ ] Acceptance criteria are observable (someone else could check them without asking the learner).
- [ ] Rubric criteria map to concept IDs; levels describe behaviour, not adjectives.
- [ ] Scope fits the unit's time budget (see sizing rules in the reference).
- [ ] Portfolio framing present: problem, decisions, evidence, what was learned.
- [ ] Review cites evidence per criterion; mastery changes only with evidence; honest about what was not run.
- [ ] All learner-facing text in the course language; headings translated.
- [ ] No curriculum change after the learner started without `course-adapt`.

## Examples

- *Software:* `create` for a web-services program → "Orders & Payments Platform": target-shape Mermaid `flowchart` of services; increment arc C03 (data model + SQL schema) → C05 (HTTP API) → C08 (auth) → C12 (messaging); review of `CAP-C05` runs the verify command, finds pagination missing, records `http.pagination` mastery 2 with a misconception, sets `in_progress` score 0.6.
- *Human language (Japanese, verify disabled):* capstone "Travel vlog in Japanese" — each unit adds a scene (ordering food, asking directions); review uses the learner's script + recording notes, criteria like "uses て-form correctly in ≥ 3 sentences"; nothing is machine-verified.
- *Photography:* capstone "12-photo neighbourhood essay" — increments add exposure control, composition, editing workflow, sequencing; review grades submitted photos + EXIF notes against a rubric (exposure, intent, consistency).
