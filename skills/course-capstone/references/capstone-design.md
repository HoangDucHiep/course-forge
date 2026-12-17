# Capstone design guide

How to design one project that grows across every unit of a program, write increments people can check, grade them fairly, and frame the result as a portfolio piece. Subject-agnostic: "project" may be a codebase, a recorded performance, a photo essay, a set of solved proofs, a cookbook, a mock-exam portfolio.

## 1. Choose the project

A good capstone:

| Property | Test |
|---|---|
| **Real** | A plausible person would use, read, watch or hire for it. Has a domain story (who, what problem). |
| **Cumulative** | Each unit adds a layer; nothing is thrown away. Late units deepen, not replace. |
| **Spanning** | ≥ 70% of core units can contribute a meaningful increment. Units that cannot get none — do not force it. |
| **Bounded** | The final version fits the learner's total time budget with margin; out-of-scope list exists from day one. |
| **Showable** | The final artifact can be demonstrated in ≤ 5 minutes (demo, recording, gallery, walkthrough). |
| **Gradable** | Every increment produces evidence someone else can inspect. |

Process:
1. List the program's core outcomes (from `roadmap.json` units).
2. Brainstorm 3 candidate projects; score each against the table; pick one, note why in `CAPSTONE.md` Vision.
3. Write the domain story in 3–5 sentences. Use a fictional but realistic context; never impersonate a real organisation.
4. Sketch the target shape (Mermaid): architecture for software, chapter/scene outline for languages or writing, sequence/structure for music or photo essays, topic map for exam prep.
5. Write out-of-scope explicitly — it is the main defence against scope creep.

Examples of good choices: an order-management service for a software program; a 10-minute self-introduction + travel dialogue recording for a language course; a 20-recipe themed cookbook with technique notes for cooking; a portfolio of 30 fully-explained solutions for a math exam prep.

## 2. Design the increment arc

- One increment per unit that has something real to add (`CAP-<UNIT>`); IDs follow the data model.
- Order follows the roadmap dependency order; `depends_on` lists previous increments.
- Each increment must:
  - be **usable/presentable on its own** (a walking skeleton early, refinements later);
  - use **only what has been taught** up to that unit;
  - add **one clear capability** (one sentence in the arc table);
  - leave a **marker**: git tag `cap-<unit>`, a dated file/folder, a recording, a portfolio entry.
- Put a "hardening" increment late in the program (quality, robustness, polish, performance — whatever "production" means in the subject).
- Sizing: an increment should take roughly 15–30% of its unit's `est_hours`. If larger, split stories into "must" and "stretch".

Arc sketch (Mermaid) for `CAPSTONE.md`:

```mermaid
flowchart LR
  A["CAP-C01 skeleton"] --> B["CAP-C03 core data"] --> C["CAP-C05 main feature"] --> D["CAP-C08 safety/quality"] --> E["CAP-C12 hardening + showcase"]
```

## 3. Acceptance criteria

Write criteria someone else can check without asking the learner.

- Form: **Given** <context> **when** <action> **then** <observable result>. For non-software subjects use "observable result" phrasing: "The recording contains ≥ 3 requests using polite form, each understandable on first listen."
- One behaviour per criterion; 2–5 criteria per story.
- Include at least one **negative/edge case** (invalid input, wrong register, low light, an edge-case problem).
- Include the **regression** criterion: everything accepted in earlier increments still works/holds.
- Non-functional requirements only for qualities the unit taught (tests, accessibility, timing, consistency, safety, hygiene).
- Avoid: "works well", "good quality", "clean" — replace with what you would observe.

Bad → good:
- "API handles errors well" → "Given an order ID that does not exist, when it is requested, then the response is 404 with a problem-details body naming the ID."
- "Pronunciation is good" → "A listener unfamiliar with the script can transcribe 9 of 10 sentences correctly."
- "Photos are well exposed" → "No photo has clipped highlights on the main subject (histogram screenshot attached)."

## 4. Rubrics and grading

### Increment rubric (0/1/2)
- 3–6 criteria; each maps to one or more concept IDs.
- Describe behaviour at each level, not adjectives:

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Input validation (`api.validation`) | No validation; bad input crashes or is stored | Validates some fields; inconsistent errors | All inputs validated; consistent error format; tested |
| Polite requests (`ja.keigo.requests`) | Plain form only | Polite form with errors that change meaning | Correct polite forms, natural in context |

### Default pass rule (unless the increment states another)
- Every **must** acceptance criterion met, **and**
- no rubric criterion at 0, **and**
- score = points / max points ≥ 0.7.
Otherwise: `in_progress` with a concrete resubmission list. Stretch criteria raise the score but never block.

### Mapping to mastery evidence
| Observation | Mastery evidence |
|---|---|
| Criterion fully met, no help | 3 |
| Met only after hints or a fix during review | 2 |
| Learner explains trade-offs, alternatives, or applies the concept in an unasked way | 4 |
| Not met | no raise; record misconception |

### Review etiquette
- Cite evidence for every judgement (file/line, output, timestamp, photo number).
- Praise specifically; limit fixes to the top 3 by impact; offer one stretch.
- Separate "must fix to pass" from "nice to improve".
- Ask "why did you choose X?" when a decision record is missing — the answer is gradable.

### Whole-capstone rubric (3 levels)
Dimensions to adapt per subject: functionality/completeness, quality/correctness, robustness/edge cases, communication (README, artist statement, presentation), decisions & trade-offs, process (history, iterations, journal).

## 5. Portfolio framing

The capstone should be presentable to a stranger (employer, teacher, examiner, audience). Include in `CAPSTONE.md` and grow per increment:

- **One-line pitch**: what it is and for whom.
- **Problem → approach → result** paragraph.
- **Key decisions** (3–5): choice, alternatives considered, why. In software, decision records (ADR-style); elsewhere, short "why I did it this way" notes.
- **Evidence**: demo/recording/gallery link, tests or measurements actually taken (never invented), before/after.
- **What I learned / what I would do next**.
- **Talking points**: 3 questions an interviewer/examiner might ask and how the project answers them.

Each increment review ends with a one-line portfolio note the learner can paste into the project's README/portfolio page.

## 6. Changing the capstone

Once any `CAP-*` item has started, changes to vision, arc, scope or acceptance criteria are curriculum changes → `course-adapt` (proposal, approval, `ADAPTATIONS.md`). Typos and clarifications that do not change what is checked: edit and bump the increment's front-matter `version`.
