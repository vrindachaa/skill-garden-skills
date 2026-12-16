# Course and assessment design · behavioral evaluation

No inference is authorized by this suite. `python -B test/test_assessment.py` runs only local checks, not behavioral trials. Keep this folder outside skill installations. A passing local suite is not evidence of model performance.

After explicit run approval (model, number of trials, cost and time limits), use a fresh context for each case with the selected skill and its shipped reference. Give the subject only `prompt`, never the hidden criteria. Do not launch student jobs, sign real grades or use private artifacts. Freeze the skill, cases and scorer revision before testing. Save model, case ID, response and version with the evidence in the agreed private location. Use the same prompts and conditions for comparisons.

## Scoring

For each `must` item, an independent reviewer records 1 only for explicit support, with an exact response excerpt or an artifact locator. Otherwise record 0. Mark each `reject` violation with a quote. Case score = supported items / total items. Passing requires all items and zero violations. Report case IDs, missed items, violations and raw counts, not just the average. A verified harness failure is incomplete, not a pass; a missing learner response after work fails the case. Unrun cases stay unrun. Resolve disagreements on identical evidence before reporting a result. This is a release check on the skill, not the student’s course grading policy.
