<!--
SYLLABUS TEMPLATE — course-forge/1. Human-readable view of units/<id>-<slug>/syllabus.json.
syllabus.json is the source of truth; regenerate this file when it changes. Translate headings to the
course language. Keep this comment out of generated files.
-->

# {{UNIT_ID}} · {{TITLE}}

> **Phase:** {{PHASE}} · **Level:** {{LEVEL}} · **Effort:** ~{{EST_HOURS}} h · **Depends on:** {{UNIT links}}

{{One-paragraph summary: what this unit is for and who it is for.}}

## Outcomes

By the end of this unit you can:
1. {{measurable outcome}}

## Entry check

{{2–5 diagnostic questions. Passing (mastery ≥ 3 shown) lets the learner mark covered lessons `skipped_proved`.}}

## Map

```mermaid
flowchart LR
  M1[{{UNIT}}-M1 …] --> M2[{{UNIT}}-M2 …]
```

## Modules & lessons

### {{UNIT}}-M1 · {{MODULE TITLE}}

| Lesson | Title | Objectives | Concepts | ~min | Visual |
|---|---|---|---|---|---|
| [{{LESSON_ID}}](lessons/{{FILE}}) | … | … | `concept.id` | 60 | – |

**Module exercises:** [exercises/{{UNIT}}-M1.md](exercises/{{UNIT}}-M1.md)

## Capstone increment

{{What this unit adds to the capstone}} → [capstone/increments/{{UNIT}}.md](../../capstone/increments/{{UNIT}}.md)

## Gate ({{GATE_ID}})

{{Description}}. Evidence required:
- [ ] {{evidence item}}

## Concepts

| ID | Concept | Taught in |
|---|---|---|
| `concept.id` | … | {{LESSON_ID}} |

## Sources

{{legacy material or references this syllabus was built from}}
