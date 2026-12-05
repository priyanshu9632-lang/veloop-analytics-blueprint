# Product data readiness audit

The assignment brief describes a developing rewards and engagement ecosystem. The two linked workbooks are fictional evidence of possible data shapes. The proposed events and tables require product and engineering review before production use. VELOOP’s help center documents reward units, support categories, and XP-based progression. Its disclaimer describes provider tracking failures and delayed credits. These public descriptions establish product context. Engineering must confirm event coverage and lifecycle implementation. [Help center](https://www.velooprewards.in/help-center) · [Level system](https://www.velooprewards.in/help-center/earning/level-system) · [Disclaimer](https://www.velooprewards.in/disclaimer)

| Product area | User action | System outcome | Required data | Business question | Status |
|---|---|---|---|---|---|
| Account | Register, sign in, complete onboarding | Identity and session created, onboarding state changes | Account key, occurrence time, acquisition, platform, status history | Where does onboarding stall? | Proposed |
| Watch Ads / Offers / Surveys | View, open, start, finish | Provider reports outcome, backend validates | Attempt key, provider reference, validation decision, timestamps | Where does completion fail? | To Be Verified |
| Tap & Earn / Mining / Follow & Earn / CAPTCHA | Initiate or complete task | Backend records eligible attempt or rejection | Task type, attempt key, failure category | Which activities result in validated attempts? | To Be Verified |
| Daily rewards / Streaks | Open and claim | Eligibility evaluated, streak updated | Claim ID, rule day, streak count, entitlement | How often do eligible users claim? | Proposed |
| Missions / Badges / Levels | Join mission or view progression | Mission verified, achievement awarded | Mission version, badge ID, level transition, effective time | Which mechanics bring users back? | Proposed |
| Spin | Request spin | Outcome recorded and entitlement created when eligible | Spin ID, outcome reference, reward link | How often do accepted spins settle? | Proposed |
| Referrals | Share invite, register | Attribution accepted, activation and conversion evaluated | Claim ID, both users, timestamps, rule version | Where do referrals drop out? | Proposed |
| Wallet / Exchange | View balance or request exchange | Ledger movement posted or rejected | Transaction ID, direction, unit, rate version, linked movement | Can balances reconcile per unit? | To Be Verified |
| Withdrawals | Submit request | Review, processing, settlement, rejection or reversal | Request ID, state history, method, amount, reason category | Where does the payout queue age? | Proposed |
| Help center / Support | View article or submit ticket | View collected, ticket opened | Article or ticket ID, approved issue category | Which topics warrant better guidance? | Proposed |
| Leaderboard | View rankings | Ranking snapshot served | Ranking period, view event, snapshot version | How widely are rankings used? | To Be Verified |

See the coverage workbook for proposed producer-level instrumentation. User interaction is evidence of intent. A backend transition can establish a lifecycle milestone, and financial outcome depends on the ledger or reconciliation record. Treat views of exchange, wallet or referrals in the simulation as engagement signals.

## Priority gaps

1. **Critical.** Cross-producer user ID contract is unverified. Missing or incompatible IDs prevent lifecycle joins.
2. **Critical.** Ledger movements are absent from both supplied workbooks. Credits, debits and payout compensation cannot be reconciled.
3. **Critical.** Withdrawal state history is absent. Queue at a historical cutoff and processing time cannot be calculated.
4. **Critical.** Backend idempotency semantics are unverified. Retries can inflate metrics or duplicate ledger changes.
5. **High.** Session joins require ownership checks. A matching session ID alone can misattribute engagement.
6. **High.** Task validation outcome and time are absent from the attempt export. Recorded completion cannot establish eligibility.
7. **High.** Provider callback provenance is unavailable. Disputes and delays cannot be attributed.
8. **High.** Referral attribution and conversion rules are unverified. Signup can be confused with earned conversion.
9. **High.** Event times lack an explicit timezone in the Excel cells. Calendar reporting needs a source timezone declaration.
10. **High.** No verified unit registry. Totals across VEs, XP, Gems, Tokens and payouts would be ambiguous.
11. **High.** Access and retention policies require owner sign-off. Source workbooks include realistic personal-looking fields.
12. **Medium.** Dashboard refresh coverage and dictionary versioning lack production ownership and acceptance evidence.
