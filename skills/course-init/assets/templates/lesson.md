---
id: {{LESSON_ID}}
unit: {{UNIT_ID}}
title: "{{TITLE}}"
concepts: [{{CONCEPT_IDS}}]
prerequisites: [{{PREREQ_CONCEPT_IDS}}]
level: {{LEVEL}}
est_minutes: {{MINUTES}}
visual: none            # none | recommended | visuals/<id>.html
status: drafted          # mirrors syllabus.json (the source of truth)
version: 1
---

<!--
LESSON TEMPLATE — course-forge/1
- Headings here are English placeholders. In generated lessons write every heading and all learner-facing
  text in the course language (course.json → language). Remove this comment and all "(optional: …)" markers.
- Sections marked (optional: <key>) appear only if course.json → lesson.sections.<key> is true.
  Renumber the remaining sections so numbering stays continuous.
- course.json → lesson.custom_sections are inserted after the section they name.
- Diagrams: Mermaid by default. Every HTML visual keeps a Mermaid/ASCII fallback here.
- Answers to every question go inside <details> so the learner can self-test.
-->

# {{TITLE}}

> **Objectives** — after this lesson you can:
> - {{measurable objective 1 (Bloom verb)}}
> - {{objective 2}}
>
> **Time:** ~{{MINUTES}} min · **Prerequisites:** {{human names of prerequisite concepts, linked to their lessons when those files exist}}

## 0. Entry check

2–3 quick questions that test the prerequisites (not this lesson). If the learner struggles, the tutor
re-teaches the prerequisite before continuing.

1. {{question}}
   <details><summary>Answer</summary>{{answer + which lesson to revisit if wrong}}</details>

## 1. Why this matters

A concrete situation where not knowing this hurts: a failure, a wasted effort, a misunderstanding, a missed
opportunity — whatever is realistic for the subject. 1–3 short paragraphs. End with the question this
lesson answers.

## 2. Mental model

Explain from first principles in plain language: the core idea, then the parts, then how they relate.
Use an analogy only if it is accurate, and say where it breaks.

```mermaid
%% the single most useful diagram for this concept (flowchart / sequenceDiagram / stateDiagram / erDiagram / timeline / mindmap)
```

{{If visual != none: "▶ Interactive version: [visuals/{{VISUAL_ID}}.html](../visuals/{{VISUAL_ID}}.html)"}}

## 3. How it works  (optional: how_it_works)

What actually happens, step by step, one level below the surface. Depth matches the lesson's `level`;
point to an elective for deeper study.

## 4. Worked example

A realistic example built in small steps. Each step: what we do → the action (code, command, sentence,
camera setting, chord, calculation…) → what to observe. State how the learner can try or check it.
If `verify.enabled`, every non-fragment code block must pass `verify.command`.

## 5. In practice  (optional: in_practice)

- **Pitfalls:** the mistakes people actually make, with the fix.
- **When not to use it:** limits and alternatives.
- **Trade-offs:** whatever matters in this domain (cost, safety, speed, clarity, style, effort…).

## 6. Check for understanding

Mix of: multiple choice (plausible distractors drawn from real misconceptions), predict-the-result,
"explain in your own words", spot-the-mistake. 4–6 items, each tagged with the concept it measures.

1. `[concept-id]` {{question}}
   <details><summary>Answer</summary>{{answer + why each distractor is wrong}}</details>

## 7. Practice

- **Mini-task (5–15 min):** {{small task done right now, with the expected result}}
- **Full exercise set:** [exercises/{{LESSON_ID}}.md](../exercises/{{LESSON_ID}}.md)

## 8. Capstone  (optional: capstone_increment)

What this lesson contributes to the capstone, as a checklist with acceptance criteria. Link to
`capstone/increments/{{UNIT_ID}}.md`.

## 9. Real-world questions  (optional: real_world_questions)

3–5 questions a real examiner, interviewer, client, conversation partner or audience is likely to ask,
each with a model answer in <details>.

## 10. Summary

- 5–8 bullet takeaways (the cheatsheet for this lesson).
- **Further reading:** primary/official sources first.
- **Next:** {{next lesson id + title}}

<!-- teacher-notes
Only for the AI tutor (course-teach). Not shown as lesson content.
misconceptions:
  - {{common wrong belief}} → {{how to surface it}} → {{how to correct it}}
socratic_questions:
  - {{question that leads the learner to the key insight}}
hint_ladder:            # for the mini-task / hardest check question
  - {{hint 1: nudge}}
  - {{hint 2: narrower}}
  - {{hint 3: almost the answer}}
mastery_evidence:       # what counts as evidence for each concept (data-model §7)
  {{concept-id}}: "2 = …; 3 = …; 4 = …"
-->
