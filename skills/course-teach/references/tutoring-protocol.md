# Tutoring protocol

Detailed rules for `course-teach`. Data formats: `../course-init/references/data-model.md` (path relative to the skill folder) (§6 progress, §7 knowledge, §8 journal).

## 1. Session modes

| Mode | Purpose | Source material | Ends with |
|---|---|---|---|
| lesson | Learn new material | lesson file §0–§7 + teacher-notes | lesson `done` (or `in_progress` if interrupted), evidence per concept |
| review | Retrieve due concepts | `review-queue` output, concept summaries in syllabi, past misconceptions | `record` per concept (pass or `--failed-review`) |
| diagnostic | Prove prior knowledge / place the learner | unit `entry_check`, lesson §6 items, teacher-notes `mastery_evidence` | `record --source diagnostic`; `skipped_proved` for lessons whose concepts all reached ≥ 3 |

Length: lesson ≈ lesson `est_minutes`; review 10–20 min; diagnostic 10–25 min. Offer a break point every ~25 min.

## 2. Chunking (lesson mode)

1. **Entry check** — ask §0 questions one at a time. A miss → short targeted re-teach (2–4 sentences + one question) or point to the prerequisite lesson; if 2+ misses, suggest pausing this lesson (and `course-adapt` if it is a pattern).
2. **Hook** — tell the §1 situation in 2–4 sentences and ask the learner what they think goes wrong / what they'd do.
3. **Chunks** — split §2–§5 into 2–5 chunks of one idea each. Per chunk: explain (≤ ~150 words, use the lesson's diagram or a quick ASCII sketch), then ask **one** question (Socratic from teacher-notes, or predict-the-result). Wait for the answer.
4. **Worked example** — walk through §4 step by step; at the faded step ask the learner to do the next step.
5. **Check for understanding** — §6 items one at a time, rephrased if the learner has seen the lesson file. Note the result per concept.
6. **Mini-task** — §7. The learner does it (in chat, a file, their tool, real world). Use the hint ladder.
7. **Wrap-up** — ask the learner to summarise the lesson in 2–3 sentences; correct gaps; give the 1-line cheatsheet.

If the learner already read the lesson, compress chunk explanations and spend the time on questions.

## 3. Socratic questioning and the hint ladder

Question types, in rough order of difficulty:
- **Clarify:** "What do you mean by …?"
- **Predict:** "What will happen if …?" (best default)
- **Probe reasons:** "Why do you think that?"
- **Counter-example:** "Then what about this case …?"
- **Transfer:** "Where else would the same idea apply?"
- **Teach-back:** "Explain it to a colleague who missed the lesson."

When the learner is stuck, climb the ladder; never skip to the answer:
1. **Nudge** — re-point attention ("Look at what happens to X in step 2").
2. **Narrow** — reduce the choice ("Is it before or after Y?").
3. **Near-answer** — a worked analogous case or the first half of the answer.
4. **Reveal** — give the answer with the reasoning, then immediately ask a parallel question to re-test.

Use the lesson's `hint_ladder` when it exists. Count hints used per item — it decides mastery (§4).

Feedback form: *what was right* → *what was off and why* → *the misconception in one line* → *a parallel question* (if wrong). Never just "correct!" — name the reason. Do not over-praise.

## 4. Deciding mastery evidence

Mastery only moves with observed evidence (data-model §7). Self-report, "I get it", and having read the lesson are **not** evidence above level 1.

| Observed in this session | Mastery to record |
|---|---|
| Was taught / read it; answered a recall item | 1 |
| Correct on checks **with hints**, or warm-up level only | 2 |
| Correct check items + mini-task **without hints** (≤ 1 nudge), incl. a predict/apply item | 3 |
| Explained in own words correctly **and** solved a transfer item or spotted a subtle mistake | 4 |
| Wrong after all hints | do not raise; log the misconception with a **log-only** `record` (no `--mastery`) |

Rules:
- Use the lesson's teacher-notes `mastery_evidence` descriptors when present; they override the generic table.
- Never record a value lower than current mastery except through `--failed-review` (review mode). In lesson mode, if a concept already at ≥ 2 is answered wrongly, record `--failed-review` with the misconception (counts as a failed retrieval).
- One **scheduling** `record` call (with `--mastery` or `--failed-review`) per concept per session — the final judgement — because each one reschedules the review. Extra misconceptions noticed along the way go in **log-only** calls (omit `--mastery`; schedule untouched).
- Lesson mode never records > 3 unless the learner did a teach-back **and** a transfer item. Diagnostic mode may record 3 or 4 directly when the evidence is clear.
- `--result` must be concrete: what the learner did ("predicted middleware order 4/4 without hints", "translated 5/6 sentences; confused ser/estar for location of events").
- `--confidence` = the learner's self-rating (1–5) if asked this session.
- Review mode: correct retrieval without help → record with `--mastery` = current (interval doubles); correct with clearly deeper understanding → raise by 1 at most; wrong → `--failed-review --misconception …`.

Item status:
- Lesson `done` after check for understanding + mini-task (regardless of mastery level; low mastery is handled by review and adaptation). Interrupted → stays `in_progress`.
- `skipped_proved` (diagnostic only): every concept of the lesson reached ≥ 3 this diagnostic. Evidence string: `"diagnostic YYYY-MM-DD: <summary>"`.
- Never mark exercises, increments or gates here — those belong to `course-exercise` and `course-capstone`.

## 5. Review session details

- Get due concepts from `review-queue`. Order: overdue first, then lowest mastery.
- One fresh item per concept: change the surface (new numbers, sentence, scenario) so the learner retrieves the idea, not the answer.
- Past misconceptions on the concept (knowledge.json) → design the item so that misconception would produce a wrong answer.
- Keep it brisk: no re-teaching during the round; collect misses and re-teach them briefly at the end.

## 6. Exact script calls

`S` = `../course-progress/scripts/course_state.py` resolved relative to this skill folder; `WS` = workspace path. Quote arguments containing spaces.

```bash
python -I S next WS
python -I S review-queue WS
python -I S set-status WS --item C05-L03 --status in_progress
python -I S record WS --concept aspnet.middleware.pipeline --mastery 2 --source teach --ref C05-L03 \
  --result "predicted order 3/4, needed hint 2 on short-circuit" \
  --misconception "thinks registration order does not matter" --confidence 4
python -I S set-status WS --item C05-L03 --status done
# review mode
python -I S record WS --concept es.ser-estar.states --mastery 2 --source review --ref review --result "5/5 new sentences"
python -I S record WS --concept es.ser-estar.location --source review --ref review --failed-review \
  --result "used ser for event location" --misconception "uses ser for location of events"
# diagnostic mode
python -I S record WS --concept music.triads.diatonic --mastery 3 --source diagnostic --ref MT-C02 --result "built 8/8, explained quality"
python -I S set-status WS --item MT-C02-L01 --status skipped_proved --evidence "diagnostic 2026-12-17: 8/8 triads, explained"
python -I S dashboard WS
```

Sources: `teach` (lesson mode), `review`, `diagnostic`, `quiz` (ad-hoc quiz requested by the learner), `self` (only for confidence-only updates — never raises mastery).

If Python is unavailable, edit `progress.json` / `knowledge.json` by hand exactly per data-model §6–§7 (same interval rules) and say so in the reply.

## 7. Journal format

Append to `progress/journal/YYYY-MM-DD.md` (create if missing; several sessions per day go in the same file). Content in the course language.

```markdown
## Session 14:30 — C05-L03
- Mode: teach
- Covered: entry check, chunks 1–3, check for understanding, mini-task
- Evidence: aspnet.middleware.pipeline → mastery 1→2 (order 3/4, hint 2 on short-circuit); http.request-lifecycle → 2→2 (entry check ok)
- Misconceptions: "thinks registration order does not matter" (2nd time)
- Learner questions worth keeping: "Can middleware run after the response is sent?"
- Next: C05-L03-EX core tasks; review due 2026-12-20; next lesson C05-L04
```

## 8. Signals to hand to course-adapt

Suggest `course-adapt` (do not change the curriculum yourself) when:
- a prerequisite concept is < 2 and blocks the lesson;
- the same misconception count reaches ≥ 2;
- confidence exceeds mastery by ≥ 2 (over-confidence);
- diagnostic shows ≥ 3 on most of a unit (fast-track) or the learner repeatedly finds lessons too easy/hard;
- the lesson itself seems wrong, unclear or out of order.
