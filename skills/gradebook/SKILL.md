---
name: gradebook
description: "Use when recording training results. Keep the gradebook."
version: 0.1.0
author: V + Chiron
license: MIT
platforms: [linux, macos, windows]
metadata:
  published: true
  hermes:
    tags: [training, records, gradebook, provenance, agents]
    related_skills: [train, course-design, student-drills]
tags: [skill-library, course-design, agent-training, assessment-integrity]
---

# Gradebook

The durable record of who was taught what, by whom, and whether it stuck. Lives in a private training workspace, outside any profile, so it survives profile deletion:

```
<training-root>/
  gradebook.json        machine-readable record of record
  GRADEBOOK.md          human view, regenerated from the JSON
  courses/<student>-<subject>/
```

Choose a private training root outside the installed skills. The helper needs Python 3.10+ (stdlib only), write access to that root, and no network or credentials. Its default is `training` under the current directory; use the same `--root` before each subcommand. Serialize writes: atomic replacement is not a multi-writer lock.

## Shared assessment policy

The course ID is the course directory name relative to `<training-root>/courses/`. Use `policy --course <id>` before sign-off. It creates `assessment-policy.json` once and otherwise validates it without overwriting it. The default scale is A/B/C/F; `I` always means incomplete, not a grade. In `bands`, labels map to [points, inclusive lower threshold]. Use alphanumeric labels or labels containing dots, underscores or hyphens, starting with a letter or digit. The bottom band fails. Choose `pass_band`, positive per-ID `weights` (default 1), `must_pass_weight` (multiplier), `max_attempts` and `repeat_limit` before approval. For example, an alternative policy may use `{"ready":[1,0.8],"revise":[0,0]}` as its bands with `ready` as the bar.

Rerun `policy` after editing. With owner approval put its exact `Policy SHA-256: <digest>` line in `SIGNOFF.md` alongside the rubric digests, then record sign-off. Policy drift or a revised scale requires a new course ID and sign-off. Historical events without a digest retain their legacy scale. Graded writes require the signed packet. Record pre-approval placement or baseline evidence without grades under separate authorization.

Example commands (illustrative records, not a transcript):

```bash
GB="<skill_dir>/scripts/gradebook.py"
python "$GB" --root training init
python "$GB" --root training record --student learner --course data-checks --event enrolled
python "$GB" --root training policy --course data-checks
# Stop for owner approval and SIGNOFF.md as described above.
python "$GB" --root training record --student learner --course data-checks --event signoff --notes "See signed packet"
python "$GB" --root training record --student learner --course data-checks --event attempt --exam 01-validation --attempt 1 --grade B --self-grade A --evidence attempts/01-validation/attempt-1
python "$GB" --root training record --student learner --course data-checks --event graduated --skill data-checks --grade B --entrustment 2
python "$GB" --root training show --student learner
python "$GB" --root training transcript --student learner
python "$GB" --root training render
```

Events: `placement`, `enrolled`, `signoff`, `baseline`, `formative`, `attempt`, `eval`, `retention`, `graduated`, `escalated`, `rubric-fault`, `withdrawn`. Record costs only when available, labelling estimates in notes. The helper records the signed self-minus-assessor gap; its absolute value is the size of the discrepancy.

## Rules

After a write, read back the event and check `transcript` in event order, including any graduation after withdrawal. Confirm `show` and the regenerated `<training-root>/GRADEBOOK.md` agree for each course and policy digest; never average across scales. Report the actual output path and label the sum as recorded estimates only, not billing. Unknown is not zero. On validation failure capture the error and confirm history did not change.

- **Record as it happens**, not at the end. A course abandoned mid-run must still show what was attempted.
- **One event per real thing.** Every attempt gets a row — borderline and failing results included — because the weak attempts are the interesting data.
- **Invalidate grades in summaries, not just prose.** Preserve a rejected grade and its evidence, but ensure active roll-ups and certification exclude it. An appended correction note does not necessarily remove the original letter from a script's GPA. If the gradebook lacks supported supersession/invalidation, label its aggregate stale and do not cite it as a valid grade; record the dispute without inventing a replacement letter.
- **Policy roll-up.** For computed scores pass `--scores '{"R1":"B","R2":"A"}' --must-pass R1` instead of `--grade`; repeat `--must-pass` for each required ID. Always check completeness against the locked rubric. A missing deliverable needs an explicit bottom-band score. Use `--grade` only for an already adjudicated result or `I`. A must-pass below the bar forces the lowest band; otherwise grade the weighted mean without rounding.
- **Retries.** Use consecutive graded numbers per student and exam. On failure provide `--failure-key R1:missing-output` or equivalent. The helper blocks records after the attempt or matching failure limit. Verify both before launching, not only when recording. `I` consumes no number. Preserve failed harness evidence in a separate archive before reusing that slot.
- **Graduation.** Check every required exam, approved result, unresolved dispute and owner authorization before recording. Enter the mapped mean of one accepted result per exam. The CLI checks the supplied final grade against the signed bar, not rubric completeness or owner identity. Historical graded means are descriptive, not course certification. Never pool different policies.
- **Use recorded estimates.** `--cost` comes from the attempt's `usage.json`. Omit it rather than guess.
- **A skill is only "known" if it graduated.** `transcript` is the answer to "does learner know X?" — and it must never report a capability that didn't pass a signed-off rubric.
- **Escalations are recorded too.** `escalated` with the diagnosis attribution (student / lesson / rubric / subject) is how the trainer gets better at teaching.
- **Point at the evidence.** Notes reference the course folder path; the JSON holds the index, not the transcripts.

## Why this exists

Two reasons beyond bookkeeping. First, before enrolling a student you check the transcript so you don't re-teach what it has. Second, the accumulated `escalated` rows are the only honest signal about whether the *trainer* is any good — repeated `lesson` or `rubric` attributions mean the professor needs work, not the students.
