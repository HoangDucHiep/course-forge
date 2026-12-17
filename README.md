# course-forge

Course-forge is a set of Claude Code skills for **designing, teaching and adapting complete courses on any subject**. It works for programming, human languages, music, photography, mathematics, exam prep or anything else you want to learn with an AI tutor.

It turns "I want to learn X" into a working study program:
- a roadmap of units
- detailed syllabi
- lessons written as Markdown with Mermaid diagrams, plus optional interactive HTML visuals
- tiered exercises with separate solution files
- a capstone project that grows across units
- **evidence-based progress tracking** with spaced review, so the course can adapt to what you actually know

## The skills

| Skill | What it does |
|---|---|
| `course-init` | Interviews you and creates a course workspace (`course.json`, folders, templates, empty progress state) |
| `course-roadmap` | Builds the program roadmap: phases, units, dependencies, outcomes, gates, capstone arc, electives. `audit` mode consolidates existing messy notes (dedupes them, finds gaps, writes a migration map) |
| `course-syllabus` | Writes one unit's syllabus: modules, lessons, measurable objectives, concept IDs, prerequisites, an entry check and a gate |
| `course-lesson` | Writes lessons from the syllabus: first-principles explanation, diagram, worked example, self-checks and hidden teacher notes. Verifies code when the course has a verify command |
| `course-visual` | Builds a self-contained, offline, accessible interactive HTML visual for a hard concept |
| `course-teach` | Runs interactive tutoring sessions (lesson, spaced review or placement diagnostic) and records mastery evidence |
| `course-exercise` | Creates tiered exercise sets (warm-up → core → debug → review → challenge) and grades your submissions against a rubric |
| `course-capstone` | Designs the capstone, writes the brief for each unit's increment, and reviews your submissions |
| `course-progress` | Shows the dashboard, the next lesson, the concepts due for review and gate checks |
| `course-adapt` | Reads the learning signals and proposes curriculum changes. Applies them only with your approval and logs each one |

## Install

```bash
# as a plugin marketplace
claude plugin marketplace add <your-git-url-or-local-path>/course-forge
claude plugin install course-forge@course-forge
```

Or copy `skills/course-*` into `~/.claude/skills/` (personal) or `<project>/.claude/skills/` (per project).

Requirements: Claude Code. Python 3 is recommended for the bundled `course_state.py`, which uses the standard library only. Without Python the skills edit the JSON state by hand.

## Quick start

```text
/course-init      I want to learn conversational Japanese, 4h/week, teach me in English
/course-roadmap
/course-syllabus  C01
/course-lesson    C01-L01
/course-teach     C01-L01
/course-exercise  grade C01-L01-EX #2 <your answer>
/course-progress  status
/course-adapt     check
```

## How it works

```mermaid
flowchart LR
  I[course-init] --> R[course-roadmap] --> S[course-syllabus] --> L[course-lesson]
  L --> T[course-teach] --> X[course-exercise] --> C[course-capstone] --> G{gate}
  G -- passed --> S
  G -- not yet --> A[course-adapt] --> L
  P[course-progress] -.-> T
```

- **Workspace.** One folder per course: `course.json`, `roadmap.json`, `units/<id>/syllabus.json` and lessons, `capstone/`, `progress/`. All machine state is JSON that diffs cleanly in git. The full schema is in `skills/course-init/references/data-model.md`.
- **Language.** Skill instructions are in English. The course content is written in whatever language `course.json → language` specifies.
- **Mastery levels.** Each concept has a mastery level from 0 to 4, and it only moves with evidence from teaching sessions, exercises, the capstone or diagnostics:

  | Level | Meaning |
  |---|---|
  | 0 | not met |
  | 1 | exposed |
  | 2 | can do with help |
  | 3 | can do independently |
  | 4 | can explain and transfer |

  Your own confidence rating is stored separately.
- **Spaced review.** Review intervals are 1, 3, 7 and 21 days depending on mastery, double after each successful review, and reset after a failed one.
- **Adaptation.** The system flags weak prerequisites, repeated misconceptions, over-confidence, failed gates and review debt. `course-adapt` turns these signals into a proposal you approve or decline, and every decision is logged in `ADAPTATIONS.md`.

## State tool

```bash
python -I skills/course-progress/scripts/course_state.py validate      <workspace>
python -I skills/course-progress/scripts/course_state.py dashboard     <workspace>
python -I skills/course-progress/scripts/course_state.py next          <workspace>
python -I skills/course-progress/scripts/course_state.py review-queue  <workspace>
python -I skills/course-progress/scripts/course_state.py record        <workspace> --concept a.b --mastery 2 --source teach --ref C01-L01
python -I skills/course-progress/scripts/course_state.py set-status    <workspace> --item C01-L01 --status done
python -I skills/course-progress/scripts/course_state.py init-progress <workspace>
```

## License

MIT
