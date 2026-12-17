# Coverage map — <topic> · <date>

**Problem:** <who needs what outcome, in which setting and at what scale?>
**Sample:** <inclusion criteria, time window, sources and exclusions>
**Observed scale:** <operators, workloads, evidence and unknowns>

## Dimensions

Use 4–7 rows. Replace the following illustrative skill-evaluation example, including its fictional results, with observed evidence.

| Dimension | Plain question | Concrete failure |
|---|---|---|
| Discovery | Can the agent load the skill? | One host silently ignores its metadata. |
| Selection | Does it run on the intended tasks? | It triggers on unrelated requests. |
| Reliability | Does it handle missing inputs? | It invents a result when a source is unavailable. |
| Effect | Does it improve outcomes? | The same tasks score no better with the skill than without it. |

## Implementation card — <name, version and date>

Repeat for each implementation. Link claims to ledger entries.

- Trigger, steps and owner: <who does what, in order>
- Architecture and scale: <inputs, outputs, dependencies, deployment, observed load>
- Evidence by dimension: <dimension → evidence ID, qualification or reason unknown>
- Design insight and boundary: <what the design explains and where it stops>
- Adoption: <price at load, effort, maintenance, lock-in and prerequisites>

## Coverage

| Dimension | Example A | Example B | Example C |
|---|---|---|---|
| Discovery | full | full | full |
| Selection | full | partial | demo |
| Reliability | partial | full | unknown |
| Effect | claimed | none | unknown |

**Reading (illustrative):** All three check discovery. Only A covers selection fully, while only B handles all tested input failures. No outcome improvement is verified in the sample: A asserts it, B explicitly excludes outcome testing, and C provides too little evidence. That does not establish that all three lack the capability.

`full` = requirement met in context; `partial` = narrower coverage; `demo` = prototype only; `claimed` = asserted only; `none` = confirmed noncoverage; `unknown` = missing or conflicting evidence. Explain exceptions in the cards. Never treat an unknown as a negative.

## Evidence ledger

| ID | Implementation / version | Claim or dimension | URL or document and passage | Date | Evidence type | Limits |
|---|---|---|---|---|---|---|
| <ID> | <name> | <claim> | <source and section> | <date> | <observed, reported, estimate or inference> | <scope> |

## Limits and gaps

- Sample bias: <what the source mix obscures; unresolved conflicts and exclusions>
- Verified limitation: <implementation, dimension, concrete failure, evidence ID>
- Evidence gap: <what could not be established, for which version and why>

Keep recommendations out of the report. Summarize the findings and limitations in the response even if this document is saved.
