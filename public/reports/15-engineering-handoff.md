# Developer analytics handoff

The Event Tracking Plan defines the event names and required properties. The Developer Handoff workbook defines one typed payload row per property for critical events, plus acceptance checks. Use lower snake_case with a stable object followed by a completed action or lifecycle state. Keep producer and schema version in the envelope to support change management without renaming stable business concepts.

Assign event_id before the first delivery attempt. For backend actions, write the state change and outbox event within the same transaction, then publish with retries. Use an immutable producer event_id plus a unique event_name, subject_id and transition_version where a backend transition exists. Frontend views use a retry-stable event_id and a product-approved visibility rule. Collect occurrence time in UTC and assign received_at at ingestion. A backend is authoritative for ledger, validation and settlement outcomes.

Acceptance tests should check healthy transitions, retries, missing fields, incompatible versions, delayed delivery and out-of-order sequence. Verify a missing or unknown business key is quarantined after the applicable arrival grace period. Start with account commit, validated task attempt, confirmed ledger posting and payout transitions. Release only after staging events reconcile to backend totals and privacy approves the schema.
