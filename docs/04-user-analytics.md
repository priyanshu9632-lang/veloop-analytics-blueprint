# User and account analytics

The user field workbook specifies registration source, platform, device category, activation and lifecycle fields. Capture authoritative registration at account commit. Count login on successful authentication with a new session. Log explicit logout when it closes a session. Apply an inactivity rule to other endings once Product approves its duration. Onboarding begins on the first flow entry, records configured milestones and completes after the final required step is accepted. Account state changes carry backend event time and a monotonic version. Last activity derives from qualifying actions.

| Identifier | Scope and use |
|---|---|
| user_id | Opaque immutable account key across sources, needed for lifecycle and attribution joins |
| event_id | Global retry-stable occurrence key, needed for deduplicating delivery |
| session_id | Authenticated window key, needed for session duration and device attribution |
| transaction_id | Immutable ledger movement key, needed for reconciliation and reversal links |

Account dimensions use signup-time first-touch values. Retain history for mutable status. Treat activation as a separately versioned product rule. Exclude name, email, birth date, phone, exact location and authentication data from analytics. Publish coarse geography only after governance approval and sufficient cohort size.
