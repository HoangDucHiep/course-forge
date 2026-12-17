# HTML visual guide

Rules and patterns for `course-visual`. Start every visual from `assets/visual-skeleton.html` (path relative to the skill folder).

## 1. When HTML beats Mermaid

| Situation | Mermaid enough? | HTML pattern |
|---|---|---|
| Fixed flow, few branches | yes | — |
| Process where *state changes each step* (queue fills, pointer moves, verb moves) | weak | **Stepper** |
| Outcome depends on continuous parameters (exposure, interest rate, tempo) | no | **Parameter explorer** |
| Two approaches side by side over the same input | partly | **Compare** (two panes, one step control) |
| Learner should sort/classify cases | no | **Classify** (buttons per case, instant feedback) |
| Events along time | partly | **Timeline scrub** (range input) |

If none applies, do not build HTML.

## 2. Design steps

1. Write the **objective** in one sentence: "After using this, the learner can predict …".
2. Write the **script**: for a stepper, an array of states, each with `caption` (1–2 sentences) and the data needed to render; for an explorer, the model function `params → outputs` and its valid ranges.
3. Pick the **misconception** the visual should expose (from teacher-notes) and include one step or parameter setting where the naive prediction fails — announce it in the caption ("Notice: …").
4. Add a short **"Try it"** prompt under the visual: one prediction question whose answer the learner checks by interacting.

## 3. Technical rules

- One file. Inline `<style>` and `<script>`. SVG inline or drawn by script. No `<link>`, `<img src="http…">`, `@import`, web fonts, CDNs, `fetch`, analytics. Use the system font stack.
- No frameworks; plain DOM + SVG. Target < 30 KB; never above ~100 KB.
- Deterministic: same input → same output (no `Math.random` unless seeded and explained).
- Escape learner-facing text you insert with `textContent`, not `innerHTML`.
- `<html lang="…">` = course language tag.

## 4. Accessibility

- All controls are `<button>`/`<input>` with visible labels; tab order logical; visible focus outline.
- Keyboard: ← / → previous/next step, Home/End first/last, Space play/pause (skeleton wires these).
- `aria-live="polite"` region receives each step's caption; the SVG has `role="img"` and an `aria-label` that is updated per state, or a text description beside it.
- Never encode meaning by colour alone — add labels, patterns or shapes.
- Text contrast ≥ 4.5:1 in both themes; test the colours in the skeleton's CSS variables.
- `prefers-reduced-motion: reduce` → no auto-play and no transitions (skeleton handles via CSS and JS check).

## 5. Light/dark

Use only the CSS variables in the skeleton (`--bg`, `--fg`, `--muted`, `--accent`, `--ok`, `--warn`, `--line`, `--panel`). The skeleton follows `prefers-color-scheme` and offers a toggle that sets `data-theme` on `<html>`. SVG uses `currentColor` / `var(--…)`, never hard-coded colours.

## 6. Content rules

- Same names, data and example as the lesson; link back to the lesson in the footer (`../lessons/<file>.md`).
- Captions explain *why*, not just *what moved*.
- No invented numbers. Illustrative values are labelled as illustrative.
- 5–12 steps per stepper sequence; more means the idea is too big — split into two visuals. Up to ~4 **scenarios** of the same idea (a selector switching between variants, e.g. "normal / short-circuit / wrong order") are fine; a side panel for state or a log is fine. Playback only starts when the learner presses Play; with `prefers-reduced-motion` keep transitions off.

## 7. Self-check before saving

- [ ] `grep -E "https?://"` on the file finds only the SVG namespace string `http://www.w3.org/2000/svg` (an identifier, never fetched) — nothing in `src`, `href`, `url(`, `@import` or `fetch`.
- [ ] Every step reachable by keyboard; captions announced.
- [ ] Toggle theme: everything readable.
- [ ] Reduced motion: no animation, still fully usable.
- [ ] Opening the file directly from disk works.
