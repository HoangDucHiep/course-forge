# course-init — interview, defaults and domain presets

Use this to fill `course.json` with as few questions as possible. Ask only what is still unknown; always offer a default.

## 1. Question bank

Ask in one batch, numbered, each with `(default: …)`. Skip any already answered.

| # | Question | Fills | Notes |
|---|---|---|---|
| 1 | What should you be able to **do** at the end? Describe a real situation. | `goal` | Push vague goals ("learn X") toward an observable outcome ("hold a 10-min conversation", "pass exam Y", "ship a feature to production"). |
| 2 | Which language should lessons be written in? Any terminology rules? | `language`, `language_notes` | For a language course: instruction language ≠ target language. Ask about script (kana/kanji, romanisation), technical-term policy (keep English terms?), formality. |
| 3 | Where are you starting from? | `audience.start_level` | Concrete: "can read hiragana", "wrote small scripts", "auto mode only". |
| 4 | How much time per week, and any deadline? | `audience.constraints` | Write as text, e.g. "~4 h/week, trip in 6 months". |
| 5 | How can you show your work? (text, code, files, photos, audio/video, in person) and what equipment/budget do you have? | `audience.constraints`, `stack` | Determines what evidence exercises can ask for. If no audio: speaking tasks become typed dialogue + self-check. |
| 6 | Which level scale fits, and which level is the target? | `level_scale`, `target_level` | Offer the domain standard from the preset. |
| 7 | Tools / materials / versions to use? | `stack` | Free list of strings: languages, frameworks, instruments, cameras, textbooks, apps. |
| 8 | Is there something that can automatically check work? | `verify` | Only real, installed commands. Otherwise `enabled: false`. |
| 9 | Which optional lesson sections do you want? | `lesson.sections` | Explain each in one line using the preset's renamed headings. |
| 10 | One project that grows across the whole program? | `capstone` | Propose 1–2 ideas from the preset; "none" is valid. |
| 11 | Existing notes/roadmaps to import? | `_sources/` | If yes, next step is `course-roadmap audit`. |
| 12 | Rules for content quality? | `quality_rules` | Offer the preset's defaults. |

Lesson length default: 60 min for focused study; 30–45 min for daily-habit subjects (languages, instruments); 90 min when lessons include field/studio work.

## 2. Level-scale options

| Domain | Suggested scale | Example `target_level` |
|---|---|---|
| Software / engineering careers | `L1 Fresher`, `L2 Junior`, `L3 Mid` | `L2` |
| Human language | CEFR `A0`(pre-A1) `A1` `A2` `B1` `B2` `C1` `C2`, or a national scale (JLPT N5–N1, HSK 1–6, TOPIK) | `A2` |
| Creative / practical skill | `beginner`, `intermediate`, `advanced`, `portfolio` | `portfolio` |
| Academic subject | course/grade levels (e.g. `intro`, `core`, `advanced`) or exam bands | `core` |
| Exam prep | score bands (e.g. `band-5`, `band-6.5`, `band-7.5`) | `band-7` |

Each level object: `{ "id": "A2", "name": "Elementary", "description": "one observable sentence" }`.

## 3. Presets

Each preset gives defaults. Combine presets for hybrid subjects (e.g. "Japanese for software engineers" = human-language + some software).

### software
- `verify`: enabled when the stack has a compiler/test runner the learner has installed (e.g. `dotnet build`, `npm test`, `pytest -q`, `cargo check`). `how` explains how code blocks are extracted and what marks a fragment.
- Sections: all on. `how_it_works` = internals; `in_practice` = pitfalls, when-not-to-use, trade-offs; `real_world_questions` = job interview questions.
- Capstone: one repo grown per unit, evidence = git tags `cap-<unit>`.
- `quality_rules`: no invented benchmarks (explain how to measure); mark version-dependent claims (e.g. `[check docs]`); every pattern has a "when not to use it".

### human-language
- `language` = learner's instruction language; describe the target language in `language_notes` (script, romanisation policy, politeness level taught first, dialect).
- `verify`: disabled.
- Sections: `how_it_works` on → rename *How the grammar works*; `in_practice` on → *In real life* (register, cultural notes, common learner errors); `real_world_questions` on → *Role-play* (dialogue with model answers) or off for pure reading courses; `capstone_increment` on.
- Workspace-template additions (core, only if accepted): *Vocabulary & phrases* table (term · reading · meaning · example) after the mental model; *Pronunciation / listening* notes. Concept IDs group vocabulary by function (`ja.vocab.ordering-food`), never one ID per word.
- Evidence: typed dialogues, short written texts, self-recorded audio judged with a checklist (the AI cannot hear unless a transcript is provided).
- Capstone: a scenario set (trip, job interview, exam speaking part) that grows each unit.
- `quality_rules`: native-like example sentences only; mark uncertain readings/usages for checking; state politeness level of every example.

### creative-practical (photography, music, drawing, cooking, crafts, sport technique)
- `verify`: disabled (no automatic check). Evidence = files the learner produces (photos with settings/EXIF, recordings, sketches, dish photos + notes) judged by rubric.
- Sections: `how_it_works` on → *How it works* (physics, theory, technique mechanics); `in_practice` on → *In the field* (conditions, safety, gear limits); `real_world_questions` usually off (on → *Critique corner* for portfolio/client questions); `capstone_increment` on.
- Workspace-template additions (optional): *Shot list / practice plan* in Practice; *Gear & setup* box in the worked example.
- Exercises: field assignments with constraints (time of day, settings, tempo), critique of others' work, "recreate this result".
- Capstone: portfolio, recital, menu, finished piece.
- `quality_rules`: no gear upselling; give settings as starting points, not rules; safety notes for physical activities.

### academic / exam-prep
- `verify`: disabled, or enabled when a checker exists (e.g. a CAS or script for math answers).
- Sections: `how_it_works` → *Why it is true* (derivation/proof); `in_practice` → *Applying it* (problem types, traps); `real_world_questions` → *Exam corner* (past-paper style questions); capstone optional (a mock exam series fits as increments).
- `quality_rules`: cite the syllabus/exam spec version; worked solutions show every step.

## 4. Mental test cases (keep the skill honest)

- **Conversational Japanese, English instruction, A0 → A2, no microphone.** → `language: "en"`, `verify.enabled: false`, speaking evidence = typed role-play; vocabulary grouped by situation; capstone = trip conversation set. Nothing in the workflow requires code, repos or verification.
- **Landscape photography, Vietnamese instruction, beginner → portfolio.** → `language: "vi"`, `stack` lists camera + editor, evidence = photos with EXIF; `capstone.evidence_location` = portfolio folder; lessons ~90 min because they include a shoot.
- **Backend engineering, Vietnamese instruction, Fresher → Junior.** → software preset, verify with the build command, all sections on.
