# Lesson writing guide

How to fill `lesson.md` so a learner can study alone and `course-teach` can tutor from the same file.
Applies to any subject. Examples deliberately mix domains.

## 1. Principles

1. **Problem before solution.** Open with a situation where not knowing this hurts. Motivation drives attention; a definition does not.
2. **First principles.** Explain the *why* (the constraint or need that forces this idea to exist), then the *what*, then the *how*. A learner who knows why can reconstruct details they forget.
3. **One big idea per lesson.** If you need two, the syllabus lesson is too big — report it (route to `course-adapt`), do not cram.
4. **Chunk.** 2–4 chunks in section 2/3, each ≤ ~300 words + one example or diagram. Each chunk ends with a micro-question the tutor can ask.
5. **Concrete → abstract → concrete.** Example first, then the general rule, then a new example that tests the rule.
6. **Level-appropriate depth.** Match front-matter `level` against `course.json → level_scale`. Go deeper only in "How it works"; push beyond-level depth to an elective or "Further reading".
7. **Honesty.** No invented numbers, benchmarks or quotes. Describe how to measure instead. Mark version-dependent or fast-changing claims with the course's marker from `quality_rules` (or a plain "check current docs" note in the course language).
8. **Respect the learner's time.** Target `est_minutes` from the syllabus. Roughly: reading ≈ 40%, worked example ≈ 30%, checks + mini-task ≈ 30%.

## 2. Section-by-section

| § | Purpose | Do | Avoid |
|---|---|---|---|
| 0 Entry check | Confirm prerequisites, not this lesson | 2–3 quick items; answer names the lesson to revisit | Testing new content |
| 1 Why this matters | Motivation | A realistic failure, wasted effort, misunderstanding or bad result for this subject; end with the question the lesson answers | Marketing tone, history lectures |
| 2 Mental model | The core idea | Plain words → parts → relations → one diagram; analogies with their limits | Feature lists, jargon before meaning |
| 3 How it works | Mechanism | Step-by-step "what actually happens" | Depth the level does not need |
| 4 Worked example | Show the skill | Small steps: action → artifact → what to observe → why; how to run/practise it | One giant block; unexplained magic |
| 5 In practice | Judgment | Real pitfalls + fix; when NOT to use; trade-offs | Generic "best practices" with no reason |
| 6 Check for understanding | Retrieval + diagnosis | 4–6 mixed items, tagged with concept IDs | Trivia, trick questions |
| 7 Practice | Transfer to doing | Mini-task 5–15 min with expected result; link to exercise set | Tasks needing un-taught skills |
| 8 Capstone | Apply to the big project | Checklist with acceptance criteria | Vague "add this feature" |
| 9 Real-world questions | Articulation | Questions a real examiner/interviewer/client asks, model answers | Gotcha trivia |
| 10 Summary | Cheatsheet | 5–8 takeaways, primary sources first, next lesson | New information |

When an optional section is switched off, drop it and **renumber** the following sections so numbering stays continuous. Custom sections from `course.json → lesson.custom_sections` are inserted after the section they name and numbered in sequence.

## 3. Worked examples

- Start from the smallest thing that works; add one change per step.
- After each step state **what to observe** (output, sound, taste, photo histogram, sentence meaning).
- Include one deliberate failure ("if you forget X you will see Y") — it pre-empts the most common error.
- Fade support: the last step leaves a small gap the learner completes (becomes the mini-task).
- Code: complete enough to run; mark intentional fragments (use the course's convention from `verify.how`, otherwise a comment such as `// fragment`). Non-code: give exact settings/phrases/quantities so the learner can reproduce it.

Examples of a good step:
- *Software:* "Add a logging middleware before routing → run, call `/health` → the log line appears before the handler's line → this shows order = registration order."
- *Language:* "Replace *es* with *está* in 'La sopa es fría' → meaning shifts from 'cold soup (by nature)' to 'the soup is cold (right now)' → estar marks a state."
- *Cooking:* "Salt the eggplant and wait 20 min → beads of water appear → osmosis draws moisture out, so it fries instead of steaming."

## 4. Retrieval practice and check questions

Mix item types (at least three types across 4–6 items):
- **Predict the result** (best for mental models): "What prints / what happens / what does this sentence mean?"
- **Multiple choice** with 3–4 options.
- **Explain in your own words** (graded by the tutor against a model answer).
- **Spot the mistake** in a short artifact.
- **Order / match / classify** steps or cases.

Rules:
- Every item tagged `` `[concept-id]` `` from the lesson front-matter; every concept has ≥ 1 item.
- Answers inside `<details><summary>…</summary>…</details>` (summary text in the course language).
- Answers explain *why*, and for MCQ why each wrong option is wrong.
- At least one item requires applying the idea to a case not shown in the lesson (transfer).

### Good distractors

A distractor is useful only if a real learner would choose it, and choosing it reveals a specific misconception.
- Source distractors from the teacher-notes misconceptions, common errors in the domain, and over-generalisations of the previous lesson.
- Make options parallel in length and grammar; avoid "all of the above" / "none of the above".
- Never use a distractor that is wrong only by a typo or trick wording.
- Map each distractor to a misconception in the answer: "B → thinks order does not matter (see §2)". The tutor uses this mapping to record `--misconception`.

## 5. Mermaid diagram choice

| You want to show | Use | Example |
|---|---|---|
| Steps, decisions, branching | `flowchart TD/LR` | choosing ser vs. estar; request routing |
| Interaction over time between actors | `sequenceDiagram` | client ↔ server ↔ database; conversation turns |
| Lifecycle / modes | `stateDiagram-v2` | order states; a note's attack-decay-sustain-release |
| Data/entity relationships | `erDiagram` | tables; recipe ↔ ingredient |
| Category structure / hierarchy | `flowchart TD` or `mindmap` | verb tense families; photo genres |
| Chronology | `timeline` | history of a technique; a recipe's prep schedule |
| Proportions | `pie` (sparingly) | only with real, sourced numbers |
| Class/type structure | `classDiagram` | OOP types |

Rules: one diagram per idea; ≤ ~12 nodes; labels in the course language (technical terms per `language_notes`); quote labels containing parentheses, colons or punctuation (`A["Cache (L1)"]`); no styling that breaks dark mode; the prose must still make sense without the diagram. If the idea only becomes clear through motion or manipulation, flag `visual: recommended` and keep the static diagram as fallback.

## 6. Teacher-notes block

Kept as an HTML comment at the end (`<!-- teacher-notes … -->`), in English or the course language (the tutor reads both). Fill all four keys:
- `misconceptions`: 2–4 entries, `wrong belief → how to surface it (a question) → how to correct it`.
- `socratic_questions`: 3–5 questions that lead to the key insight without stating it.
- `hint_ladder`: 3 hints for the mini-task or hardest check item — nudge → narrower → nearly the answer.
- `mastery_evidence`: per concept, what observable behaviour means 2, 3, 4 (data-model §7).

## 7. Verification procedure (`course.json → verify`)

Run only when `verify.enabled` is true. Never invent a verification step that was not configured.

1. Read `verify.code_language`, `verify.command`, `verify.how`.
2. Extract every fenced block whose language matches `code_language` and is not marked as a fragment (fence info string `verify.fragment_marker` if set, else per `verify.how`, default: a first-line comment containing `fragment`).
3. Create a scratch directory **outside the workspace** (the session's temp/scratch area). Assemble the blocks as `verify.how` describes. If blocks are independent programs that cannot share one build unit (e.g. several entry points), use **one scratch unit per block** — that still satisfies `verify.how`.
   - When the lesson shows **output** of a program, run it and paste the real output (or state it was not run). Never write expected output from memory.
   - **Commands and tool messages** shown in the lesson (shell/CLI steps, error codes, warnings) are claims too: replay them in the scratch area and copy the real text. This is where most factual errors hide.
   - **External packages:** if the package can be restored in the scratch area, verify the block for real. Mark it a fragment only when it cannot be built in isolation (needs services, secrets, a running server) and name what it needs.
4. Run `verify.command` there with a timeout. Do not install global tools or packages without asking the user; if a required tool is missing, stop verification and report it.
5. On failure: fix the lesson (not the scratch copy), re-extract, re-run. Max 3 rounds; then report the remaining error honestly.
6. For example output shown in the lesson ("you will see…"), run it if the command produces output; otherwise phrase it as expected behaviour.
7. Delete nothing in the workspace; leave the scratch directory for inspection. Report: blocks checked, passed, fragments skipped.

For non-code subjects with `verify.enabled: false`: self-review instead — re-derive each factual claim, check examples for internal consistency (e.g. grammar, quantities, settings), and list anything you are unsure about in the reply instead of asserting it.
