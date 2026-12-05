# Simulated profiling and data quality

Both supplied workbooks were inspected as separate sources. Each worksheet profile lists grain, counts and duplicate rules. Field profiles use typed Excel dates and report categories, null counts, numeric ranges and distinct non-null values. Relationship checks use the behavior workbook’s own Users and Sessions tables. Cleansed and messy audit sheets overlap with their corresponding base sheets. Compare these variants independently and never sum them as additive populations.

Review the audit workbook for measured duplicate-key excess, malformed values, orphan links, whitespace, case variants, vocabulary deviations and chronological problems. Multiple rules can flag the same row. Key duplicates count rows beyond the first. Duplicate-key evidence and exact-row duplicate counts help distinguish conflicting copies from replay candidates. Missing status checks use required timestamps and keys, with context-dependent nulls preserved. For simulated withdrawals or referral state transitions, the supplied workbooks provide no authoritative transition history. The proposed control should reject an out-of-order transition or replay it through reconciliation with a trusted version.

Some account counts and observed task or event counts can be computed on their original simulated sheets. A validated task-completion rate needs validation decisions. A task credit indicator cannot establish a wallet credit. Payout and referral metrics require entity-level transition history. Review the feasibility worksheet before wiring any dashboard metric. Use synthetic rows only in a separately labelled test environment.

## Control framework

| Layer | Check | Response | Owner |
|---|---|---|---|
| Application | Stable IDs, required fields, approved status transitions | Reject invalid commands | Feature engineering |
| Collection | Version allowlist, timestamp type, permitted fields, retry-stable IDs | Quarantine bad payload, acknowledge retries | Platform |
| Raw | Append-only lineage, checksum and partition completeness | Replay failed batch from immutable source | Data engineering |
| Transformation | Unique keys, same-owner joins, currency and amount constraints, stage order | Exclude invalid rows, publish issue counts and trace ID | Data engineering |
| Analytics | Reconcile ledger totals per unit, ratios and cohort maturity checks | Block affected refresh | Analytics and Finance |
| Dashboard | Freshness indicator and coverage metadata | Show last successful refresh and affected metrics | Analytics |
