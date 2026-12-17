# Syllabus — <subject> for <student>

Adaptive document: include the sections needed for this course; no fixed section count. Preserve every contract below and add subject-specific sections as needed.

## 1. Identity
| | |
|---|---|
| Student | `<profile>` — <model> |
| Placed at | <date>, coverage map from placement below |
| Tools | <binary/path — verified by running: `<command>`, exit <n>> |

## 2. Description
<the capability, observable, one sentence>

## 3. Prerequisites (verified, not assumed)
| Need | Check run | Result |
|---|---|---|
| <tool/credential> | `<command>` | ok / missing |

## 4. Materials
- <exact paths, binaries, versions>

## 5. Outcomes
**Course goal:** by the end, the student can <capability> — evidenced by <artifact>.

| Unit | Objective (verb-first, observable) |
|---|---|
| 1 | By the end of unit 1, given <brief>, the student <verb> … verified by <check> |
| 2 | By the end of unit 2, … |

*No "understand" or "know" — those cannot be graded.*

## 6. Units
### Unit 1 — <name>
- **Lesson:** `lessons/01-<name>.md`
- **Formative dry run:** `formative/01-<name>.md` — ungraded, mechanical only, ~$<x>
- **Demonstration:** `demo/<file>` — <different subject>, same method
- **Exam:** `exams/01-<name>.md` → artifact at `<absolute path>`
- **Rubric:** `rubrics/01-<name>.md` — <n> criteria, <m> must-pass
- **Optional transfer case (instructor only):** <unseen instance of a taught capability>
- **Entrustment at pass:** level <n>

## 7. Assessment
- Policy: `assessment-policy.json` · <digest> · <all approved bands and thresholds>
- Weights: <criterion overrides and must-pass multiplier>. Below-bar must-pass forces bottom band.
- Bar: <pass_band>. All required exams and the mean of their accepted grades must meet it.

## 8. Formative work
Ungraded, mechanically checked, **not** counted as attempts. Runs before each exam so feedback lands before the student pays for a graded attempt.

## 9. Demonstration
Worked example of a **different subject** using the same technique. Contains no coordinates or answers from the exams.

## 10. Critique and calibration
The student self-grades disclosed criteria using the approved bands. Professor grades blind.
Report calibration in policy points, not as proof of learning or a scored penalty.

## 11. Schedule / budget
| Unit | Formative | Exam attempts | Est. tokens | Est. cost |
|---|---|---|---|---|
| 1 | $<x> | <max_attempts> | ~<n>k | $<x> |

## 12. Policies
- Evidence contract: <required artifacts, formats, absolute paths, provenance and submission point; separate student-visible requirements from instructor-only material>
- Disclosed must-pass conditions/confusers: <list explicitly>. Hidden traps, if used, are taught diagnostics only and never must-pass.
- Stop at <max_attempts> per exam or <repeat_limit> matching failures. Practice does not count.
- Only verified failure before model work is `I`; timeout/empty output alone is unresolved, not a free retry.
- Rubrics and policy are byte-hashed and signed before attempt 1; revalidate both before every launch and grade. Drift/missing/malformed signatures block action; preserve history and obtain fresh approval/version.
- Installation is not learning: graduation requires passing evidence under the approved policy and owner certification.
- Baseline/resume: locate and continue existing records; disclose comparability, model/profile state, provenance and cost uncertainty. Reassess/invalidate conclusions after relevant policy, rubric, evaluator, harness or environment changes.

## 13. Feedback
Coaching after an attempt names failed criteria by id and quotes what was produced. It **never** contains the answer — no target coordinates, no completed artifact, no exact commands that bypass the judgment.

## 14. Entrustment target
Passing this course should license **level <n>**: <what the course owner stops checking at that level>.

## 15. Cost and gaps
- Estimated total: $<x> (formative + attempts + vision). **Estimate, not a measurement.**
- Authorized ceiling: $<x> (from SIGNOFF.md).
- No student attempts, installs or paid vision calls during design.
