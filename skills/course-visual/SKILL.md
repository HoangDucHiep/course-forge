---
name: course-visual
description: Build a self-contained, offline, accessible interactive HTML visual (step-through animation, simulator, explorable diagram) for one concept of a course-forge lesson, save it in the unit's visuals/ folder and link it from the lesson while keeping the Mermaid fallback. Use when a lesson is flagged visual: recommended, or the learner says "make an interactive visual for…", "animate this", "I need to see it step by step", "build a simulator for…", for any subject (algorithms, network flows, grammar transformations, music theory, exposure settings, chemistry…).
argument-hint: "[workspace] <lesson-id> [concept or idea to visualise]"
---

# Course visual

Create one interactive HTML page that makes a single idea visible — something static Markdown + Mermaid cannot do well.

## Inputs

- **Workspace** (folder with `course.json`; discover: CWD → `courses/*/course.json`; ask if several; none → `course-init`).
- **Lesson ID** (required) and optionally the specific idea. Default: the lesson's main concept / section 2 mental model.
- Optional: user preferences (controls, level of detail, a scenario to use).

## Workflow

1. **Load context.** `course.json` (language, `language_notes`, `quality_rules`), the unit `syllabus.json` entry, and the lesson file (sections 2–4 and teacher-notes misconceptions).
2. **Decide if HTML earns its place.** HTML is justified when the idea involves change over time, cause → effect under parameters, spatial/geometric intuition, or many states to compare. If a Mermaid diagram already conveys it, say so and stop (or improve the Mermaid in the lesson only if the user asks). Format default for courses is Markdown + Mermaid; HTML is the exception.
3. **Design the interaction** (see `references/html-visual-guide.md`): pick one pattern (stepper, parameter explorer, compare, sort/classify, timeline scrub); write the step script or parameter model; choose which misconception the visual should make visible.
4. **Build from the skeleton** `assets/visual-skeleton.html`: copy, then fill title, objective, steps/state, render function, and labels in the course language. Hard requirements:
   - Single file; inline CSS/JS/SVG; **no network requests** (no CDN, fonts, images by URL, analytics). Works when opened from disk.
   - Keyboard operable; visible focus; ARIA live region announcing each step; text explanation for every visual state; respects `prefers-reduced-motion`; light/dark via `prefers-color-scheme` plus a toggle.
   - Content is accurate and consistent with the lesson (same names, same example data). No invented statistics.
   - Keep it compact: target < 30 KB, no frameworks.
5. **Assign the ID** `<LESSON-ID>-V<n>` (next free n in `units/<unit>/visuals/`). Save as `units/<unit>/visuals/<LESSON-ID>-V<n>.html`.
6. **Link it from the lesson**: in section 2 (mental model), right after the Mermaid diagram, add `▶ <label in course language>: [visuals/<id>.html](../visuals/<id>.html)`. Keep the Mermaid/ASCII fallback — never replace it. Set lesson front-matter `visual: visuals/<id>.html`.
7. **Update `syllabus.json`**: set the lesson's `visual` to `visuals/<id>.html`. Do not change lesson `status`. Refresh `syllabus.md` (as `course-syllabus` mode `render` does) so the Visual column links the file.
8. **Check** (guide §7): HTML parses; no external URL in `src`/`href`/`url(`/`@import`/`fetch` (the SVG namespace string is fine); every step reachable by keyboard, text alternative present. If a headless browser is available you may render it; otherwise do a careful read-through. Then run `python -I ../course-progress/scripts/course_state.py validate <workspace>` and fix link errors you caused.

## Output

- `units/<unit>/visuals/<LESSON-ID>-V<n>.html`; lesson section 2 link + front-matter `visual`; `syllabus.json` `visual` field.
- Reply (course language): what the visual shows, how to open it (open the file in a browser, offline), controls, which misconception it targets, validate result.

## Quality checklist

- [ ] Shows one idea; justified over Mermaid.
- [ ] Zero external requests; opens from `file://`.
- [ ] Keyboard + screen-reader usable (live region, labels, focus); reduced motion respected.
- [ ] Light and dark both readable (contrast ≥ 4.5:1 for text); not colour-only encoding.
- [ ] Learner-facing text in the course language; terms per `language_notes`.
- [ ] Consistent with the lesson's example and terminology; accurate.
- [ ] Lesson keeps the Mermaid fallback; links and front-matter updated; validate passes.

## Examples

- *Software:* `C05-L03` middleware pipeline → stepper: a request token travels through each middleware box and back; steps narrate short-circuiting; targets "order doesn't matter".
- *Photography:* exposure triangle → parameter explorer: sliders for aperture/shutter/ISO update an SVG scene's brightness, blur and noise indicators, with a text readout of the trade-off.
- *Human language:* German word order → stepper that moves the verb to second position / end in main vs. subordinate clauses, each move announced in text.
