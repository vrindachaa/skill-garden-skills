# Project orchestration defaults

Shared by `batch-harness-design` and `cost-gated-fanout`. These are conservative planning defaults, not authorization to launch, spend or substitute providers. Both skills can be installed independently. Copy this file into a project root to customize it. Keep credentials out of this file.

## orchestration
max_concurrency: 2
max_attempts_per_unit: 2
unit_timeout: 10m
job_deadline: 60m
retry_policy: transient-only

## billing
provider: none
route: none
budget_ceiling: none

## authorization
paid_work: approval-required
route_substitution: approval-required
scale_up: approval-required
