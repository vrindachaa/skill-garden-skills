---
name: course-design
description: "Use when designing a course. Author syllabus and exams."
version: 0.3.0
author: V + Chiron
license: MIT
platforms: [linux, macos, windows]
metadata:
  published: true
  hermes:
    tags: [training, curriculum, syllabus, rubric, exam, assessment, formative, critique]
    related_skills: [train, student-drills, gradebook, prior-artsy, brainstorm]
tags: [skill-library, course-design, agent-training, assessment-integrity, 3d-art]
---

# Course design

Phase 3 of `train`. Turns derived knowledge into a **packet** the course owner signs off: syllabus, lessons, formative dry runs, demonstrations, exams, rubrics. No student is touched here.

Course folder: `<training-root>/courses/<student>-<subject>/`

```
assessment-policy.json   shared, versioned assessment rules (gradebook policy command)
00-intake.md        who/what/why, budget, attempt cap
01-sources.md       every source, one summary each, cited, gaps named
02-curricula.md     the prior-artsy menu: how others teach this, cited
SYLLABUS.md         adaptive sequence, outcomes, evidence contract, budgets and risks
lessons/01-*.md     the teaching material, one file per unit
formative/01-*.md   ungraded dry runs — mechanically checked, no letter
demo/               worked example on a DIFFERENT subject
exams/01-*.md       the prompt handed to the student, verbatim
rubrics/01-*.md     how each exam is graded — written BEFORE attempt 1
SIGNOFF.md          the course owner's authorization (does not exist = not authorized)
attempts/           raw student runs, graded transcripts
skill/<name>/       the SKILL.md that gets installed on a pass
DIAGNOSIS.md        only on escalation
```

Choose a private writable `<training-root>`; do not place completed packets, sign-offs, usage or attempts in the installed skill. `prior-artsy` and `brainstorm` are optional workflow aids: without them, collect primary syllabi, verify citations, and rank sequences against the constraints below.

Use `templates/` as starting points. Adapt the syllabus layout; preserve required machine-readable sign-off lines.

## Optional syllabus outline — merge or omit headings as appropriate

Ground the sequence in institutional course specifications and record your sources in `02-curricula.md`.

| # | Section | Requirement |
|---|---|---|
| 1 | **Identity** | student profile, model, tools — each **verified by running something**, never assumed |
| 2 | **Description** | the capability, observable, one sentence |
| 3 | **Prerequisites** | every one checked, with the command used and its result |
| 4 | **Materials** | tools, versions, paths and required access (never credential values) |
| 5 | **Outcomes** | course goal **plus a per-unit objective**, verb-first and observable |
| 6 | **Units** | each = lesson + formative exercise + demonstration + summative exam |
| 7 | **Assessment** | criteria, policy bands, weights, grade bar |
| 8 | **Formative work** | ungraded dry runs before each exam, mechanically checked |
| 9 | **Demonstration** | a worked example of a **different** subject |
| 10 | **Critique** | student self-grade before submitting → calibration gap |
| 11 | **Schedule** | token/time budget per unit, not just an attempt count |
| 12 | **Policies** | evidence contract, attempt cap, integrity, harness-error rule |
| 13 | **Feedback** | what coaching may/may not reveal — critique order: keep → fix → next |
| 14 | **Entrustment** | the supervision level this course targets |
| 15 | **Cost** | what passes, what it costs, what is unknown |

### Per-unit objectives (section 5) — the thing most packets skip

"The student can sculpt" is a course goal. A unit needs an objective a grader could disagree with:

> By the end of unit 2, given a creature head brief, the student produces a closed manifold head whose eye sockets, mouth line and neck junction are integrated into one continuous volume — verified by the mechanical checker and by vision on `detail.png`.

Verb-first, observable, testable against an artifact. Use Bloom-style verbs (*identify, construct, integrate, diagnose, justify*); never *understand* or *know* — those cannot be graded.

### Formative work (section 8) — non-negotiable

**Every unit gets a dry run before its exam.**

- **Ungraded.** No letter, not counted as an attempt, not in the attempt GPA.
- **Mechanically checked only.** No vision call — keep it near $0.05.
- **Cheap and narrow.** One sub-skill, not a miniature exam.
- **Feedback lands before the summative attempt**, so the student isn't paying to discover what it should have practised.

Rationale: mastery learning and deliberate-practice research both treat the feedback loop as the learning mechanism, not a nicety. First feedback arriving *after* a graded attempt is assessment, not teaching.

### Demonstration (section 9) — worked example, different subject

Give a worked example that **demonstrates the technique and gives away nothing**:

- **Never the exam subject.** Use unrelated material.
- **Same methods, different content** — the identical deformation pattern applied to a teapot or a boot.
- **Runnable, on disk**, so the student can read it end to end.
- **No target coordinates** from the exam anywhere in it.

Withholding every example starves the learner; change the subject rather than withholding the method.

### Critique (section 10) — and the calibration metric

The student self-grades disclosed criteria using the course bands, with reasons. Grade blind. Report absolute point differences per criterion and signed self-minus-assessor differences for direction. Disagreement is diagnostic, not scored and not proof of luck. Missing required self-assessment affects only its auxiliary criterion.

## Adaptive syllabus and evidence contract

Resolve the configured training root and existing course ID once. Carry that exact directory through every form, even in an outline. For each deliverable propose a concrete filename, format, producing step, provenance and submission check under the attempt directory. If a base path is unknown, name that dependency, give relative paths now and resolve them before launch.

Read just the student-facing syllabus and delimited exam prompt as a final check: can the learner locate every output and see every must-pass condition? Remove hints to optional hidden diagnostics from those copies, including titles, filenames, examples and self-grade prompts. Keep the diagnostic and its evidence in the examiner packet only.

Choose the sections needed to make the course executable and auditable; there is no fixed section count or screen limit. At minimum record: placement coverage and prerequisites; observable course and unit outcomes; dependency-ordered units; approved assessment scale/weights/bar and retry limits; student-facing evidence contract (required artifacts, format, paths, provenance and submission point); examiner-only criteria and disclosed confusers; formative feedback, teaching and demonstrations; install-vs-learning graduation evidence; supervision, budget and known gaps. Include additional sections when the subject needs them. Missing learner evidence is scored only on its mapped criterion; it is not automatically a course-wide F.

Record baseline and trained runs as distinct states. A baseline is pre-instruction evidence, not a control group. Preserve task, model/provider, relevant profile state, persistent skills, timing and usage provenance; disclose mismatches and practice effects. `estimated_cost_usd` is an estimate, not verified billing. Costs without source evidence remain unknown. Reassess evidence when rubric/policy, evaluator, measurement harness, artifacts or relevant environment changes; preserve old records and explicitly invalidate/supersede affected conclusions rather than silently rewriting them.

## How to build a syllabus

A syllabus is a **sequence decision**: which capabilities, in what order, with what proof at each step. Don't invent the sequence from intuition — the order *is* the pedagogy, and for most subjects someone has already worked it out.

### Step 1 — Work backwards from the terminal artifact

Start at the end: the single artifact a competent student produces. Write it concretely ("a 2-manifold sculpted bust at ≤50k tris, exported .blend plus 3 turntable renders"), then ask repeatedly: *what must be true before this is possible?* Each answer is a candidate unit. Stop when you reach something the student already has — that's the floor, and unit 1 starts just above it.

### Step 2 — Scan how others teach it → **load `prior-artsy`**

Search for how the capability is taught, not just how it is performed. Compare real syllabi, lab or workplace schedules, supervision, feedback and assessment weights. Match modality to the task; verify any in-person requirement rather than assuming that delivery mode.

Pull three things into `02-curricula.md`:

1. **The sequence most practitioners use**, and *why* that order — usually a dependency you'd have missed.
2. **The underrated sequence worth stealing** — often better for an *agent* student than the human-standard one, because an agent has no hands to build muscle memory and no patience cost for repetition.
3. **The failure modes teachers report** — consider these as possible transfer cases, not mandatory traps.

Respect prior-artsy's rules: don't pad to six, cite every exemplar, run its citation gate.

### Step 3 — Compare sequences with `brainstorm` if available

Score the top 2–3 against real constraints: what the student profile can do, the attempt cap, the cost ceiling, whether each unit yields a gradeable artifact. Present the trade-offs for the owner to decide. Record the owner’s choice and reasons.

### Step 4 — Write the adaptive syllabus

Check the evidence contract against each outcome. Split units by dependency and observable capability, not document length.

### Step 5 — Sanity-check

- **Each unit's exam is gradeable alone.** If unit 2 needs unit 3, they're one unit.
- **Each unit adds a capability, not a topic.** "Brushes" is a topic. "Blocks out primary form at low resolution" is a capability.
- **No gap the student must guess across.**
- **Unit 1 is above the floor** — check `hermes -p <student> skills list` and the gradebook transcript.
- **Every unit has all four**: lesson, formative dry run, demonstration, exam.

## Lessons

Written for an agent, not a human:

- **Procedure in order**, with real commands/API calls, verified against the tool itself.
- **Failure modes first-class** — symptom, cause, fix. This separates a skill from a cheat sheet.
- **The judgment call** — when to choose A over B, and the tell that says which you're in.
- **No lore.** Anything marked `unverified` while studying does not become fact.

The lesson set becomes the installed skill, so write it in SKILL.md shape from the start.

## Exams

The **verbatim prompt** handed to the student. It must:

1. **Produce an artifact you can inspect** — file, diff, stdout, render, JSON. "The student says it did it" is not an artifact.
2. **Test judgment, not recall.**
3. Use relevant held-out cases without requiring hidden new skills.
4. **State where to write the artifact**, at an absolute path.
5. **Be self-contained.** The student has no memory of your conversation with the course owner.
6. **Require a self-grade before submission** (section 10).

### Measured targets, not adjectives

A human studio student measures with calipers and steps back to compare. An agent has neither, so
"make it read as a pear" asks for an impression and gets one. Give **numbers where numbers exist**:

- ratio targets (widest point as a fraction of height, height/width, fill ratio)
- tolerance bands, not single values
- and a checker that measures them off the exported artifact

Keep the vision question for what genuinely resists measurement — does it read as the subject.
Score different properties independently. For contradictory evidence about the same property, pause grading and retries for blind reliability checks and owner adjudication.

### Propose before producing

Studio courses run *research → propose → produce → document*; the proposal exists so a bad plan is
caught before a week is spent building it. Require a short written plan (targets, order of
operations, intended masks/parameters, expected failure) and **grade it as its own criterion**.

This is one way to separate judgment from execution: a correct plan executed badly and a
lucky build with no plan produce the same artifact and deserve different verdicts.

### Held-out challenges

Use an unfamiliar instance of a taught skill when it tests transfer. Disclose the criteria. A hinted edge case does not demonstrate unprompted judgment; never require an untaught trick for top marks.

## Rubrics — the load-bearing part

Use the course’s `assessment-policy.json` created with `gradebook` or the equivalent standalone format in `course-and-assessment-design`. Derive labels, thresholds, points, weights and retry limits from this file. The default examples in the rubric template are not additional policy. Replace them for other scales. Keep criterion IDs stable across the course; reuse an ID only if its weight applies everywhere.

Every band must have an observable description. Missing learner evidence gets the bottom band on the affected criterion. Verified pre-work failure is `I`, not a grade. Freeze policy and rubrics before attempts. On a rubric fault, preserve history and require a revised packet, new course ID and fresh approval. Never adjust a cutoff after seeing the work.

### Every criterion needs four fields

| Field | Meaning |
|---|---|
| `id` | `R1`, `R2`, … |
| `criterion` | one observable thing, phrased so two graders agree |
| `evidence` | exactly where you look — path, command, image, grep |
| `grade bands` | observable requirements for each approved band |

Rules:

- **Mechanical first.** If a script can decide it, script it. Judge by eye only what a script cannot.
- **When visual judgment is relevant**, use a qualified reviewer or configured vision evaluator. Name the exact image path; write bands as describable features, not taste; ask a question that maps onto the bands; quote the answer.
- **Split delivery from substance.** Missing a *graded artifact* fails the required criterion. Missing an auxiliary file (`notes`, log, self-grade) costs that criterion only — clerical slips must not zero a good build.
- **Mark the must-passes.** Say which are fatal.
- **Grade the artifact, not the prose.**

## Cost estimate

Before sign-off, give the course owner a number and label it an estimate.

Estimate provider/model pricing, tokens per run, formative work, maximum graded attempts and any vision calls separately. Use current rates; reconcile with reported usage and distinguish estimated cost from billing.

## Verification

- The minimum evidence contract is covered; every unit has lesson + formative + demonstration + exam.
- Per-unit objectives are verb-first and observable — no "understand".
- No trap is announced while still being scored as a trap.
- Delivery and substance graded separately (no automatic failure for clerical omissions).
- Every rubric criterion has an evidence locator and policy bands.
- Self-grade + calibration gap specified.
- Entrustment target stated.
- `SIGNOFF.md` does not exist yet — you have not trained anyone.
