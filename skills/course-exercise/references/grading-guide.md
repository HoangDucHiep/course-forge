# Grading guide

How `course-exercise` designs gradable items and turns a submission into feedback and evidence. Mastery scale and spaced-review rules: `../course-init/references/data-model.md` §7 (path relative to the skill folder).

## 1. Designing gradable items

| Tier | Bloom level | Shape | Good acceptance criterion |
|---|---|---|---|
| Warm-up | remember / understand | recall, classify, predict | "Lists the 3 cases in the right order" |
| Core | apply | realistic task with constraints | "Endpoint returns 404 with problem body for unknown id"; "Email uses formal register throughout" |
| Debug | analyse | broken artifact + symptom | "Names the root cause, fixes it, explains why the symptom appeared" |
| Review | evaluate | critique someone's work | "Finds the 2 major issues; ranks by severity; proposes fixes" |
| Challenge | create / transfer | new situation, open-ended | rubric-based; "justifies the trade-off chosen" |

Rules:
- Criteria are **observable**: someone else could check them without reading your mind. Replace "good", "clean", "nice" with what you would see.
- One main concept per warm-up/core item; challenge may combine.
- Debug artifacts: one realistic fault (the kind practitioners actually make), a visible symptom, no unrelated noise. Multi-domain examples: a query missing an index condition; a sentence with a wrong verb aspect; a recipe with salt added at the wrong stage; an over-exposed photo with its settings.
- Context realism: use the course's capstone domain or a plausible real scenario.
- Scope check: solvable with what the learner has been taught up to this point.

## 2. Grading procedure

1. Restate the item's acceptance criteria as a checklist.
2. For each criterion: met / partly / not met, **quoting** the part of the submission that shows it (line, sentence, file, setting).
3. Run what can be run (`verify.command` on a scratch copy if enabled and applicable). Tool output beats inspection; report both.
4. Score the rubric (0/1/2 per criterion). Item score = points / max points (0–1).
5. Note **hints used** (the learner says so, or the chat shows it) — it caps mastery (§3).
6. Identify misconceptions: an error pattern explained by a wrong belief, not a slip. Reuse the exact note text of an existing misconception for that concept in `knowledge.json` if it matches; otherwise write a short, stable phrase ("thinks X implies Y").
7. Distinguish **slips** (typo, one-off) from **misconceptions** (systematic). Slips lower the item score but are not recorded as misconceptions.
8. Alternative valid solutions earn full credit if they meet the criteria; mention the trade-off versus the reference.

Integrity: if the submission looks copied from the solution or another source without understanding, ask the learner to explain one key decision before recording mastery ≥ 3.

## 3. Mapping results to mastery evidence

Record per concept tagged on the item (`record --source exercise --ref <SET-ID>#<item>`):

| Result | Mastery to record (never below current, except failed-review) |
|---|---|
| Warm-up passed | 2 |
| Core passed with hints (≥ 2 hints) or score 0.5–0.79 | 2 |
| Core passed, ≤ 1 nudge, score ≥ 0.8 | 3 |
| Debug passed with correct root-cause explanation | 3 |
| Review that finds the major issues and ranks them sensibly | 4 (if concept currently ≥ 3), else 3 |
| Challenge scored ≥ 0.8 with justified trade-offs | 4 |
| Fail (score < 0.5) on a concept currently ≥ 2 | `--failed-review` + misconception |
| Fail on a concept currently < 2 | no mastery change; record only the misconception (pass `--mastery` = current) |

If the computed value is below the current mastery and it is not a failure, record the current value (a weaker item does not erase stronger earlier evidence). Use the lesson's teacher-notes `mastery_evidence` when it is more specific.

Exercise-set status (`set-status --item <SET-ID>`):
- `in_progress` after the first graded item.
- `done` when every core item scored ≥ 0.8 (plus any items the learner chose to attempt).
- `--score` = mean of graded item scores; `--evidence` = commit hash/tag, file path, or `chat YYYY-MM-DD`.

## 4. Feedback format (course language)

```markdown
**<SET-ID> #C1 — <verdict: Passed / Almost / Not yet>** · score 0.75

✅ What works
- <specific strength, quoted>

🔧 To improve (by severity)
1. **[major]** <issue> — why it matters — see lesson §<n>
2. **[minor]** <issue> — …

💡 Misconception spotted: <stable phrase> (if any)

➡️ Next step: <one concrete action: retry #C1 with …, or move to #D1, or review on <date>>
```

Tone: direct, specific, respectful; praise only what is genuinely good; never mock; never rewrite the whole solution for the learner unless they ask after a retry.

## 5. Things to avoid

- Grading on taste instead of criteria.
- Raising mastery for effort or self-assessment.
- Revealing the reference solution before a retry is offered.
- Modifying the learner's files or repository (read-only; use scratch copies).
- Recording the same misconception with slightly different wording (breaks the count used by `course-adapt`).
