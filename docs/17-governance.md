# Privacy and governance

| Role | Proposed access |
|---|---|
| Feature engineering | Instrumentation, staging payloads and scoped troubleshooting for its producers |
| Data engineering | Restricted ingestion/transform access through audited service roles |
| Analyst | Approved pseudonymized tables and aggregate views |
| Product and Operations | Aggregate dashboards and approved operational breakdowns |
| Finance | Reconciliation views with scoped ledger references |
| Content | Approved aggregate article and issue-category performance |
| Intern | Sanitized fictional inputs or approved aggregate deliverables |

Keep passwords, authentication secrets, API keys, payment credentials, detailed payout destinations, support free text and security rules outside analytics payloads. Protect opaque identifiers as restricted because they can be linked. Require access owner approval, audit service and human access, review grants periodically and define retention and deletion with Privacy. Keep environments physically or logically segregated and require an environment key at ingestion. Public reports contain aggregate simulation results and proposed specifications. Retention and geography policies require legal and product sign-off.

## Change procedure

Record a request and impact assessment, then have the producer and KPI owner approve the schema or definition. Version incompatible fields, metrics and attribution rules. Use a migration window with parallel validation and an explicit cutover date. Update downstream contracts and dashboards, document gaps in historical comparability and publish change records. Roll back to the last compatible transform and preserve both raw versions when reconciliation fails.
