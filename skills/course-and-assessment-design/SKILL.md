---
name: course-and-assessment-design
description: "Use when designing or reviewing a course, rubric or eval."
version: 0.2.0
author: V + Hermes
license: MIT
platforms: [linux, macos, windows]
metadata:
  published: true
  hermes:
    tags: [assessment, curriculum, rubric, training, evals, grading, syllabus]
    related_skills: [prior-artsy, brainstorm, gradebook]
tags: [skill-library, course-design, agent-training, assessment-integrity]
---

# Course and assessment design

Designing something that *teaches and then proves* a capability — a course packet, an exam, a rubric,
an eval set, or a training program for an agent or a person. Also used to review one.

## When to Use

- "Design a course / syllabus / curriculum to teach <capability>."
- "Write the rubric / exam / eval" for something that must be graded on evidence.
- "How do I know it actually learned?" — the evidence question, including placement and retention.
- Reviewing a packet someone else wrote ("what do you think of this syllabus?"): check it against the
  hard rules and pitfalls below, and name missing evidence and explain its consequences.
- Setting up training for a subagent or a separate agent profile.

Not for scoring single prompts or reviewing code. This methodology works for people and agents. The optional `course-design`, `train`, `student-drills` and `gradebook` skills use the same signed course policy. The user owns the design and certification decisions. Present conclusions and unresolved questions in the response even if saving a packet.

## When deciding an actual case

- Establish what ran before assigning a grade. Preserve the submission, logs, transcript and usage; inspect them together. Partial work counts even if capture timed out. Hold an ambiguous result for investigation rather than assuming either a free retry or a learner failure.
- For each distinct property show the evidence, band, points, base weight and effective weight. Multiply the base by the signed must-pass multiplier **before** summing both numerator and denominator. Show `sum(points × effective weight) / sum(effective weight)`, the unrounded threshold decision and any must-pass override. If weights or required status are unknown, state the conditional result instead of inventing a grade.
- For self-assessment, substitute the actual policy points and report both `self − blind assessor` (with sign) and its absolute value. Do not just describe the calculation.
- For a dispute, report whether the allowed tools could achieve the target, or what evidence is needed to tell. At a repeat limit stop and diagnose the cause with the owner from the preserved attempts. Distinguish lesson, rubric, harness and learner faults; a diagnosis or spare budget does not reopen a closed attempt limit.

## Hard rules

1. **Rubric before the attempt, and never edited after seeing the work.** If an attempt proves the
   rubric wrong, that is a *rubric fault*: declare it, preserve the original, and obtain approval for a revised packet before restarting. Hash the rubric set at sign-off so drift is detectable.
2. **Core artifacts and auxiliary files are separate criteria.** A missing log, note or self-grade
   must cost that criterion only — never automatically fail the assessment. Clerical slips must not zero
   good work.
3. **No learner evidence = bottom band on that criterion.** You do not grade work that wasn't shown. Distinguish a **harness failure** (the run errored before the subject did anything): that is `I`,
   it does not count against the attempt budget, and recovery requires a fixed harness and authorization.
4. **Mechanical checks first, judgment second.** Script everything a script can decide; only ask a
   vision model or a reader for what genuinely resists measurement.
5. **Grade the assigned work.** Claims cannot substitute for artifact evidence. When writing is the assessed artifact, evaluate the writing itself.
6. **Unexpected cases are optional.** If the brief announces the failure mode, it
   is a hint — keep it, but then the top band cannot cite "handled the trap" as evidence of judgment.
7. **The assessor must not be the only examiner.** See the conflict-of-interest section.

## Procedure

### 1. Work backwards from the terminal artifact
Write the one artifact a competent subject produces, concretely. Then ask repeatedly: *what must be
true before this is possible?* Each answer is a candidate unit. Stop when you reach something the
subject already has — that is the floor, and unit 1 starts just above it. Name the assessment for
each unit as you go.

### 2. Source the sequence from real practice
Use `prior-artsy` if available or read primary syllabi, lab schedules, apprenticeship plans and assessment records. Match the setting to the task: supervised studio, online lab, simulation or workplace. Verify the actual delivery mode, time under supervision, sequence, feedback and assessment weights. A catalog description is not evidence of supervised practice. Cite the sources and explain exclusions.

### 3. Write per-unit objectives, verb-first
"The subject can do X" is a course goal. A unit needs an objective a grader could disagree with:
*by the end of unit 2, given <brief>, the subject produces <artifact> in which <observable> — verified
by <check>*. Ban *understand* and *know*; they cannot be graded.

### 4. Put formative work before every summative attempt
An ungraded, cheap, mechanically-checked dry run before each graded attempt. Narrow (one sub-skill),
no judgment calls, no vision, roughly the cost of a trivial run. Rationale: mastery learning and
deliberate practice both treat the feedback loop as the learning mechanism — if the first feedback
arrives after a graded attempt, the subject pays to discover what it should have practised.

### 5. Supply a worked example — of a different subject
The most effective instructional device, and the easiest place to leak the answer. Give the same
method on unrelated content: identical technique, zero coordinates from the assessment. Withholding
all examples protects the exam and starves the learner.

### 6. Define measured targets wherever numbers exist
A subject with no instrument gets an impression and returns one. Replace adjectives with ratios and
tolerances (a dimension as a fraction of total, an aspect ratio, a fill ratio) and measure them off
the artifact. Keep judgment questions for *does it read as the intended thing*. If checks measure different properties, score them separately. If they conflict about the same property, follow the dispute procedure; never automatically take the lower score.

### 7. Require a proposal before the build, graded separately
*research → propose → produce → document* is how studio courses run, because a bad plan caught early
is cheaper than a bad build. A short written plan (targets, order of operations, parameters, expected
failure) is one way to separate **judgment** from **execution**: a correct plan built
badly and a lucky build with no plan produce the same artifact and deserve different verdicts.

### 8. Require a self-grade, and report the calibration gap
The learner grades disclosed criteria and cites evidence before submission. Grade blind to that self-assessment. Report the absolute difference in policy points per criterion; retain signed self-minus-assessor differences to show direction. Do not grade the gap itself. A discrepancy can reflect calibration, ambiguous criteria or examiner error. It does not prove luck or lack of learning. If the required self-grade is missing, score its auxiliary criterion only.

### 9. State how to know it generalised
A course cannot prove transfer using subjects it taught. Lock a **held-out eval set outside the
course**, before writing lessons, with parallel forms (A/B/C) so placement, post-test and a
delayed retention test don't share content. Placement is just the first administration of that
instrument — it decides *what coverage is needed* and may legitimately conclude **no course needed**.

### 10. Record an entrustment level, not only a grade
See `references/entrustment-and-competency.md`. A grade describes a past performance; an entrustment
level states what the supervisor stops checking. Name that explicitly, and refuse the level the
evidence doesn't support.

## Shared assessment policy

Use one `assessment-policy.json` per course, not personal preferences. The optional `gradebook` helper creates and validates it with `policy --course <course-id>`. For standalone work use this same version 1 format (defaults shown):

```json
{
  "version": 1,
  "bands": {"A": [4, 3.5], "B": [3, 2.5], "C": [2, 1.5], "F": [0, 0]},
  "pass_band": "C", "must_pass_weight": 2, "weights": {},
  "max_attempts": 3, "repeat_limit": 2
}
```

- Each label maps to [points, inclusive lower threshold]. Use at least two distinct ordered bands with each point value inside its own band. The bottom band fails and starts at its point value. Reserve `I` for verified pre-work harness failure, outside the scale. Missing learner evidence gets the bottom band on the affected criterion. A disputed observation is neither missing evidence nor `I`.
- Write every criterion with a stable ID, observable requirement, evidence locator, must-pass status and an explicit description for every approved band. Publish what is assessed. A held-out instance can test a taught competency, not a hidden new requirement. Top performance need not involve a trap.
- Each criterion has weight 1 unless overridden by ID in `weights`. Multiply must-pass weights by `must_pass_weight`. Map the unrounded weighted mean to the highest threshold met. Any must-pass below `pass_band` forces the bottom exam band. Auxiliary paperwork must not be must-pass. Use one accepted result per required exam, not every historical attempt, to compute the course mean. Every required exam and the course must meet the bar. Keep supervision decisions separate.
- `max_attempts` includes the initial graded attempt per exam. Stop earlier after `repeat_limit` failures for the same criterion and reason. Practice and verified pre-work failures do not count. Stop on a dispute regardless of remaining attempts. A retry limit is not authorization to spend.
- Before work, the owner approves the policy and rubric hashes. Put `Policy SHA-256: <lowercase digest of exact policy bytes>` on its own line in `SIGNOFF.md`. Recheck both before graded work and grading. On drift stop; preserve the packet and attempts, and require a new version, course ID and approval before reassessment. Never rescore history under new rules.

## Coaching after a failure

Studio-critique order: **what to keep → what failed → what to do next.** Name failed criteria by id
and quote what was actually produced. Going straight to failures is how a subject fixes one criterion
and regresses another. Never supply the answer: no target coordinates, no completed artifact, no
procedure that removes the judgment.

## Conflict of interest

An assessor who writes the lessons, writes the rubrics, runs the subject and grades the result is
self-grading with no external examiner — the weakest link in the system, not the subject's ability.
Mitigate in this order: **hash-lock the rubric** at sign-off and verify at grade time; **external
examiner** on the graduation assessment only, blind to the lessons (disagreement rate becomes a metric
about the *trainer*); **owner spot-checks one grade**.

## When a grade is disputed

Freeze the artifact, original evidence, rubric, policy, question wording and proposed grade. Pause certification and retries. Identify the disputed criterion and distinguish a learner omission from a lost observation. A timeout alone is not evidence of a pre-work failure.

1. Request independent blind reviews of identical evidence with the same question. Report agreement as matching pairs / all reviewer pairs, with counts and any disagreement about the pass boundary. Do not commission additional runs without approval.
2. Check whether an existing objective measure resolves the conflict and whether the allowed tools could produce the target. Do not invent a new threshold after seeing the result. If the task or rubric is faulty, stop and use a separately approved revision.
3. Give the owner the evidence for adjudication. Record their decision, retain the rejected grade and reason, and exclude withdrawn results from certification. A review of the same work is not another learner attempt.

## Pitfalls and verification

- Does each unit have observable objectives, a worked example on different content, practice with feedback, and an independent test of transfer?
- Did placement already meet the goal? If so, report that no training may be needed. Do not manufacture a harder baseline or claim improvement without headroom.
- Are results based on inspectable work? For visual criteria use the actual artifact, fixed views, a qualified reviewer or appropriate evaluator, and a recorded answer against the bands. A valid file does not prove visual quality.
- Were the policy and rubric locked, all bands defined, disputes handled and evidence separated from learner claims? Do not certify on unstable grades.
- Is the proposed supervision level supported for this specific task, with limits and the owner’s decision stated separately?

## References

- `references/entrustment-and-competency.md` — the five-level supervision scale, and the evidence base
  for formative-before-summative.
