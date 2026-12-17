# ROADMAP.md structure, unit sizing, Mermaid rules

`roadmap.json` is the source of truth; `ROADMAP.md` is its human-readable view plus prose. When the JSON changes, re-render the affected parts of the Markdown. All headings and prose in the course language (`course.json → language`); IDs stay ASCII.

## 1. Required sections (in order)

1. **Title + one-line promise** — `# <course title> — Roadmap`, then the goal in one sentence.
2. **Who this is for / Where it ends** — start level, constraints, target level with its description from `level_scale`, and what is explicitly *not* covered.
3. **Overview diagram** — Mermaid `flowchart LR` with one `subgraph` per phase and an edge for every `depends_on` (see §3). Electives drawn dashed (`-.->`) in a separate subgraph.
4. **Phases** — for each phase: `## Phase <id> · <title>` + goal line + units table:

   | Unit | Title | Level | ~Hours | Depends on | Status |
   |---|---|---|---|---|---|
   | C01 | … | L1 | 25 | — | planned |

   Link the unit title to `units/<ID>-<slug>/syllabus.md` only when that file exists.
5. **Unit cards** — one `### <ID> · <title>` per core unit: summary, outcomes (numbered), modules (one line each with topics), gate (description + evidence checklist), capstone increment (one line). Keep each card ≤ ~20 lines.
6. **Cross-cutting practice (CP)** — if present: what habit, how often, how it is evidenced.
7. **Capstone arc** — title + summary, then a table `| Increment | Unit | Adds | Evidence |` and optionally a Mermaid `timeline` or `flowchart` of increments. Omit the section when the course has no capstone.
8. **Electives** — table `| ID | Title | After | Why/when to take it |`.
9. **Progression & gates** — how levels are reached: which gates prove which level; what happens on a failed gate (remediation via course-adapt, not "just continue").
10. **How to study (the loop)** — the per-lesson loop and which skill does what, e.g.:
    ```mermaid
    flowchart LR
      N[next] --> T[teach: entry check → lesson → checks] --> P[practice: exercises] --> G[grade + record evidence]
      G --> R[review queue due concepts] --> N
      G -. signals .-> A[adapt]
    ```
    Plus 3–5 lines: daily/weekly rhythm matching `audience.constraints`, where progress is shown (`progress/DASHBOARD.md`), and that curriculum changes go through course-adapt and are logged in `ADAPTATIONS.md`.
11. **Estimated effort** — total core hours, implied duration at the learner's weekly time ("≈ N months at H h/week — an estimate, recalibrated from real pace"). No invented averages about "most learners".
12. **Sources** (audit mode or when built from references) — links to `MIGRATION-MAP.md`, `GAPS.md`, and primary references.

## 2. Unit sizing and shape

| Item | Guideline (starting assumptions, not rules) |
|---|---|
| Core units | 6–16 for a fresher→junior career path; 4–8 for a hobby or single-exam goal |
| Unit size | ~10–60 h of learner time including practice; one coherent capability; 2–8 modules. Above ~60 h, split unless the unit is genuinely indivisible (say why in `notes`) |
| Phase | 2–5 units sharing a goal ("Foundations", "Build", "Production", "Polish & portfolio") |
| Outcomes per unit | 3–6, observable, testable by the gate |
| Gate evidence | 1–4 items: an artifact or a performance plus how it is judged |
| Electives | depth beyond target level, alternative tools, specialisations |

A unit is too big if its outcomes span two different capabilities or its gate would need more than ~4 evidence items — split it. Too small if it cannot have a meaningful gate — merge it.

Ordering heuristics: start with the smallest end-to-end experience (learner produces something real early), then deepen; put tools/environment just before their first real use; spiral hard topics (intro early, deep later) instead of front-loading theory; interleave a practice-heavy unit after two theory-heavy ones.

## 3. Mermaid rules (render reliably on GitHub/VS Code)

- Node IDs: ASCII letters/digits only (`C01`, `E02`, `PA`); put human text in labels: `C01["C01 · Kana & sounds"]`.
- Quote any label containing spaces with punctuation, parentheses, colons, `#`, or non-ASCII characters.
- Never use bare `end` as a node ID; avoid `o`/`x` as first letter after `--` (creates circle/cross edges) — use IDs like `U1`.
- One edge per `depends_on`, pointing prerequisite → dependent (`C01 --> C03`).
- Subgraphs: `subgraph PA["Phase A · Foundations"] … end`.
- Keep a diagram under ~40 nodes; if bigger, draw the phase-level graph and put unit-level graphs in syllabi.
- Prefer `flowchart LR` for dependencies, `timeline` for capstone arc, `pie`/tables only for data.

## 4. Template skeleton

~~~markdown
# <Title> — Roadmap

> <goal sentence>

## <Who this is for / Where it ends>
…

## <Overview>
```mermaid
flowchart LR
  subgraph PA["Phase A · …"]
    C01["C01 · …"] --> C02["C02 · …"]
  end
  subgraph PB["Phase B · …"]
    C03["C03 · …"]
  end
  C02 --> C03
  subgraph EL["Electives"]
    E01["E01 · …"]
  end
  C03 -.-> E01
```

## Phase A · …
> <phase goal>

| Unit | Title | Level | ~Hours | Depends on | Status |
|---|---|---|---|---|---|

### C01 · …
…
~~~
