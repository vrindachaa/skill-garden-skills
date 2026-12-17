---
name: batch-harness-design
description: "Build long-running batch and fan-out jobs with checkpoints."
version: 0.1.0
license: MIT
metadata:
  published: true
  hermes:
    tags: [batch, fan-out, orchestration, reliability, checkpoints]
    related_skills: [cost-gated-fanout]
tags: [skill-library, course-design]
---

# Batch Harness Design

Use when partial failure is normal and completed work must survive a restart. Before launch, design four pieces: a frozen manifest, a one-unit producer, an outer supervisor, and a reconciler. These can be files and processes, queue workers and a database, or local functions. No particular scheduler is required.

## Optional project configuration

Both orchestration skills use this same optional project-root `config.md` contract. Read it only when present. Apply its values as project defaults; explicit user instructions for this run take precedence, and skill safety requirements remain mandatory. Missing entries use the defaults stated in the skill. Do not infer private preferences or require local tools. Malformed values, conflicting directives, unknown billing routes, or unresolved precedence mean stop before launching and ask for clarification; never guess or silently choose. Configuration cannot itself authorize spend or access.

```md
# Project orchestration defaults
## orchestration
max_concurrency: 2
max_attempts_per_unit: 2
unit_timeout: 10m
job_deadline: 60m
retry_policy: transient-only
## billing
provider: <approved provider or none>
route: <approved model/route or none>
budget_ceiling: <amount and currency, or none>
## authorization
paid_work: approval-required
route_substitution: approval-required
scale_up: approval-required
```

Treat concurrency, attempts and deadlines as defaults, not runtime-enforced guarantees. Confirm the launcher can enforce applicable limits, include retries and in-flight work in budget bounds, and obtain explicit user authorization for paid work, route substitution or scaling. If limits cannot be enforced or billing is uncertain, do not launch under a claimed hard cap.

## Define the unit and evidence

- Choose the smallest output worth delivering independently. Freeze one manifest row per unit: `key, input_revision, parameters, acceptance_check`. Reject duplicate keys after normalization. Use the same key and revision rules on write, read and resume. For shared interfaces, record the signature, lifecycle and teardown before dividing implementation work.
- Make acceptance decidable: “all required columns present and row count matches the source” is a check; “finished export” is a label. If a human must inspect the result, name the observation and distinguish awaiting review from accepted.
- A producer takes exactly one manifest row, emits a heartbeat, and returns an artifact or a typed error. No internal retries or invented substitute output. Capture stdout and stderr separately; keep per-attempt diagnostics in access-controlled storage and remove secrets from distributed reports.
- Validate the artifact before marking it accepted. Commit artifact and checkpoint together where possible; otherwise publish the durable artifact first, then its checkpoint, and verify the pair on restart. Use an atomic rename or transaction and an idempotent output key. Avoid concurrent appends to an unprotected shared file.

## Supervise recovery

| Failure or limit | Supervisor action |
|---|---|
| Invalid input, no eligible data, explicit refusal | Record reason and revision; do not retry unchanged. |
| Timeout, temporary service or quota failure | Bounded retries with backoff and jitter; honor retry-after. |
| Unknown error | Retain diagnostics; at most one exploratory retry, then park for inspection. |
| Stale heartbeat | Check worker or lease before replacement; prevent two active writers accepting the same key. |
| Same residue on consecutive passes | Pause automatic relaunch; investigate a common cause. Repetition alone does not prove permanence. |
| Deadline or retry budget reached | Stop admitting units, settle or cancel in-flight attempts, ship a reconciled partial report. |

Set count, per-attempt timeout, retry limit, polling cadence and overall deadline before launch. Use a small pilot to estimate duration; when enough samples exist, a multiple of observed p95 is a starting timeout, not a guarantee. Put limits in the supervisor, not in worker instructions.

## Reconcile from delivered outputs

```text
expected = keys(frozen_manifest)
accepted = keys(durable_outputs passing revision and acceptance checks)
unexpected = accepted - expected
missing = expected - accepted
pending = missing - permanently_skipped_at_this_revision
runnable = pending & eligible_at_current_revision & admitted_by_supervisor
```

Reject unexpected, duplicate, stale and corrupt results rather than counting them. Resume only eligible pending keys. Report every missing key in exactly one category with a reason, evidence and an owner action; distinguish retry exhaustion from invalid input. Never call an exit code or heartbeat proof of coverage.

For every exclusion record `key | revision | reason | evidence locator | owner → next action`. If the locator is missing, flag the gap rather than inventing it. Immediately before dispatch recheck eligibility and admission against the current manifest; an input change invalidates old output but does not authorize a retry.

**Offline rehearsal:** Restart a document conversion with one valid result, a partial write and an unsupported format. Inject a duplicate receipt. Check that only the eligible unfinished conversion runs, the accepted total is unique, and the unsupported file has a validation record and a correction request. Then revoke eligibility during backoff and verify no dispatch. For paid workers, pair this design with a preflight budget and admission gate (see `cost-gated-fanout`).
