---
id: {{EXERCISE_SET_ID}}        # <LESSON>-EX or <MODULE>-EX
unit: {{UNIT_ID}}
covers: [{{LESSON_IDS}}]
concepts: [{{CONCEPT_IDS}}]
solutions: ../solutions/{{FILE}}.md
version: 1
---

<!--
EXERCISE TEMPLATE — course-forge/1. Headings are English placeholders: write them in the course language in generated files.
Tiers (keep the order; drop a tier only if it makes no sense for the subject):
  warm-up (recall, 5 min) → core (apply, 15–45 min) → debug/spot-the-mistake → review/critique → challenge (transfer)
Solutions NEVER go in this file — they go in solutions/<same id>.md.
-->

# Exercises — {{TITLE}}

**How to work:** try each task before opening hints. Submit by telling the tutor
"grade {{EXERCISE_SET_ID}} #n" and pointing to your answer (file, commit, or text).

## 🟢 Warm-up

### W1 · {{title}}  `[concept-id]`
**Task:** …
**Expected outcome:** what "done" looks like (observable).
<details><summary>Hint</summary>…</details>

## 🟡 Core

### C1 · {{title}}  `[concept-id]`
**Context:** a realistic scenario.
**Task:** …
**Constraints:** …
**Expected outcome / acceptance criteria:**
- [ ] …
<details><summary>Hint 1</summary>…</details>
<details><summary>Hint 2</summary>…</details>

## Spot the mistake

### D1 · {{title}}  `[concept-id]`
A flawed artifact (code, sentence, photo setting, plan, proof, recipe…) with a symptom. Find the cause, fix it,
explain why.

## Critique

### R1 · {{title}}
Review someone else's work like an experienced practitioner would: list issues by severity and propose changes.

## 🔴 Challenge (transfer)

### X1 · {{title}}  `[concept-id]`
A new situation that needs the concept applied in an unfamiliar way. Open-ended; graded by rubric.

## Rubric

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Correctness | does not work | works on the happy path | handles edge cases |
| Reasoning | none | partial | explains why, names trade-offs |
| Quality | — | — | domain-specific quality bar (clarity, style, safety, craft…) |

Mastery mapping: warm-up passed → 2; core passed without hints → 3; challenge or review done well → 4.
