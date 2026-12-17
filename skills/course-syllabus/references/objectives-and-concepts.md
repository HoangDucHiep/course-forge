# Objectives, concepts, sequencing and effort — reference for course-syllabus

## 1. Writing objectives (Bloom, revised)

Format: **verb + object + condition (+ criterion when useful)**. Written from the learner's side, in the course language.

- ✗ "Understand the exposure triangle." ✗ "Learn about indexes."
- ✓ "Choose aperture, shutter speed and ISO for a moving subject in low light, and justify the trade-off."
- ✓ "Add an index that removes a full table scan, and confirm it with the query plan."
- ✓ "Ask for the price of two items using the correct counter, without notes."

| Level | Learner can… | Verbs (pick observable ones) | Typical evidence |
|---|---|---|---|
| Remember | recall facts/terms | list, name, recall, identify, label, recite | quick quiz, flashcard |
| Understand | explain meaning | explain, summarise, classify, compare, paraphrase, predict (simple) | explain in own words, predict-the-result |
| Apply | use in a known situation | use, implement, execute, perform, compute, conjugate, set, shoot | worked task, mini-task |
| Analyse | break down, find causes | debug, diagnose, distinguish, trace, compare structure, critique a draft | spot-the-mistake, root-cause write-up |
| Evaluate | judge with criteria | choose & justify, assess, review, prioritise, defend | review/critique, decision record |
| Create | produce something new | design, compose, build, plan, write, improvise | capstone increment, open challenge |

Rules:
- 2–4 objectives per lesson; at least one at *Apply* or above (except pure orientation lessons).
- Across a module, objectives climb: early lessons Remember/Understand/Apply, last lesson includes Analyse/Evaluate or Create.
- Unit outcomes sit at Apply–Create; the gate assesses them at that level.
- Banned as main verb: understand, know, learn, be aware of, be familiar with, appreciate.
- Each objective must be checkable inside the lesson (section *Check for understanding* or *Practice*). If it can only be checked by the gate, it is an outcome, not an objective.

## 2. Concepts — granularity and naming

A **concept** is the smallest piece of knowledge/skill you would assess on its own and schedule for spaced review. Mastery (0–4) and review intervals are tracked per concept, so granularity decides how useful tracking is.

| Too coarse | Right size | Too fine |
|---|---|---|
| `http` | `http.status-codes`, `http.idempotency` | `http.status-404` |
| `ja.grammar` | `ja.particles.wa-vs-ga`, `ja.verbs.te-form` | `ja.vocab.ramen` (one word) |
| `photo.exposure` | `photo.exposure.triangle`, `photo.histogram.reading` | `photo.iso.100` |

Heuristics:
- One concept ≈ what one check question or one mini-task can measure. If two parts are usually mastered at different times, split them.
- 1–4 **new** concepts per lesson (cognitive load); 15–40 per unit is typical.
- Vocabulary, formulas, shortcuts: group by function/situation (`ja.vocab.ordering-food`, `math.trig.identities-basic`), not one ID per item. Item-level drilling belongs in exercises.
- Skills with a procedure (debugging method, tuning a guitar, exposing to the right) are concepts too — name the skill.

Naming:
- Pattern `<area>.<topic>[.<subtopic>]`, lowercase ASCII kebab, ≥ 2 parts, dot-separated. Regex used by `validate`: `^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+(-[a-z0-9]+)*)+$`.
- `area` = stable domain area (`http`, `sql`, `git`, `ja`, `photo`, `harmony`, `calc`) — reuse the areas already present in the workspace; do not invent synonyms (`db` vs `sql`).
- Globally unique: search every `units/*/syllabus.json` before adding. A concept is **defined** once, in the unit that first teaches it. A later unit that needs it lists it in `prerequisites`; a later unit that deepens it defines a new, more specific concept (`sql.index.composite` after `sql.index.basics`). Within one unit, a later lesson may list an already-taught concept of the same unit in its `concepts` when it genuinely practises it further.
- Keep `title` short (course language) and `summary` to one line saying what mastery looks like.

## 3. Prerequisites

- `prerequisites` lists concept IDs the learner must already have at mastery ≥ 2 to start the lesson. `course_state.py next` flags any prerequisite below 2 as "review first" — so list only what really blocks the lesson (usually 0–3).
- Allowed sources: concepts taught in earlier lessons of this unit, or in units reachable through `depends_on`. Never a concept taught later or in an unrelated unit.
- Knowledge expected from outside the course (start level) → `entry_check`, not `prerequisites` (an undefined prerequisite is always flagged as weak).

## 4. Sequencing patterns

- **Topological first:** sort lessons so every prerequisite is taught earlier.
- **Whole-task early:** within the first module, let the learner produce a small complete result (a working endpoint, a short dialogue, a correctly exposed photo), then deepen the parts.
- **Concrete → abstract:** example and observation before rules and theory; theory right before it is needed.
- **Spiral:** introduce hard ideas shallowly, revisit deeper later (new, more specific concept IDs).
- **Interleave & vary:** alternate practice-heavy lessons with explanation-heavy ones; mix contexts in exercises so skills transfer.
- **Module ending:** each module ends with something the learner can show (module exercise set, mini-project, capstone step).
- **Remedial insert:** never renumber; inserted lessons use a letter suffix (`C05-L07a`) and are added by course-adapt.

## 5. Effort estimation

These are starting assumptions; recalibrate after the learner's real pace appears in the journal/progress dates.

`est_minutes` for a lesson ≈ guided learning (explanation + worked example) + checks + mini-task. Rough sizing:

| Lesson type | Typical share of `course.json → lesson.default_minutes` |
|---|---|
| Orientation / concept-light | 0.5–0.75× |
| Standard (2–3 concepts, one worked example) | 1× |
| Hands-on/field lesson (coding lab, shoot, conversation drill) | 1–1.5× |

Split any lesson estimated above ~1.5× the default.

Unit hours ≈ Σ lesson minutes / 60 + exercise sets (≈ 0.5–1.5 h each, more for challenges) + capstone increment + gate preparation. Compare with the roadmap `est_hours`; if they differ by more than ~30 %, either trim scope or explain the difference in the reply (and in the roadmap via course-roadmap/course-adapt). Never present estimates as measured averages.

## 6. Visual flag

Set `visual: "recommended"` only when an interactive, self-contained HTML would teach noticeably better than Markdown + Mermaid:
- a process unfolding in time with state (request lifecycle, TCP handshake, garbage collection, a chord progression),
- a parameter space to explore (exposure triangle, interest compounding, pitch-accent contour, index selectivity),
- spatial layouts or before/after comparisons (composition grids, plating).
Otherwise `none`. Aim for at most ~1 in 4 lessons; the lesson always keeps a Mermaid/text fallback.

## 7. Entry check

- 2–5 items. First items test outside-the-course start knowledge and dependency-unit concepts; the rest test the unit's easiest lessons.
- In `syllabus.md`, map each item to the lessons it could let the learner skip and what score is needed.
- An entry check is a diagnostic: passing lets course-teach run a proper diagnostic and mark lessons `skipped_proved` with evidence — never skip on self-report.

## 8. Gate design

- Evidence = artifact or performance + pass criterion. Examples: "API repo tagged `gate-c05`: all acceptance tests green; error responses follow the agreed format"; "5-minute typed role-play at a station, ≤ 2 repair requests needed, politeness level consistent"; "6 photos, ≥ 5 without clipped highlights, settings explained in one sentence each".
- Cover every unit outcome; prefer 1–4 items; include at least one transfer task (a situation not drilled in lessons).
- State what happens on failure: course-adapt plans remediation (targeted review/exercises), then retry.
