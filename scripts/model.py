"""Proposed analytics contract. Each entity declares its grain and field rules."""
MODEL = {
'users': ('One account', '''
user_id|id|Stable account key
registration_datetime|time|Account creation instant
acquisition_source|text|First-touch acquisition channel
primary_device|text|Device class observed at signup
platform|text|Client platform at signup
account_status|enum:active,restricted,closed|Current account lifecycle state
status_changed_at|time|Instant current account state took effect
last_activity_at?|time|Most recent qualifying event
onboarding_started_at?|time|First onboarding entry
onboarding_completed_at?|time|First successful onboarding completion
closed_at?|time|Effective closure instant'''),
'sessions': ('One authenticated activity window', '''
session_id|id|Stable session key
user_id|id|Owning account
started_at|time|Session opened
ended_at?|time|Last event plus inactivity timeout or logout
device|text|Device category at session start
platform|text|Client platform
end_reason?|enum:logout,timeout,expired|Reason the session was closed'''),
'tasks': ('One version of a task definition', '''
task_id|id|Version-specific task key
task_type|text|Controlled task classification
feature|text|Product feature owning the task
provider_id?|id|External provider key
published_at|time|When task became available
retired_at?|time|When eligibility ended
definition_version|int|Version of offer requirements'''),
'task_activity': ('One task attempt', '''
activity_id|id|Stable attempt key
user_id|id|Account attempting the task
task_id|id|Attempted task version
session_id?|id|Session where the attempt began
viewed_at?|time|First recorded discovery
opened_at?|time|First detail open
started_at|time|Attempt accepted
completed_at?|time|Completion reported by client or provider
validated_at?|time|Authoritative validation decision instant
task_status|enum:started,completed,failed,abandoned|Latest attempt state
validation_status|enum:pending,passed,failed|Validation decision
failure_category?|enum:tracking,validation,abandoned,system,provider,unknown|Proposed normalized failure family
expected_reward_amount?|amount|Quoted reward magnitude
expected_reward_unit?|text|Unit of the quoted reward
provider_reference?|id|External attempt reference'''),
'rewards': ('One reward entitlement', '''
reward_id|id|Stable entitlement key
user_id|id|Beneficiary account
activity_id?|id|Originating task attempt if applicable
feature|text|Originating feature
issued_at|time|Entitlement creation instant
reward_status|enum:pending,credited,reversed,corrected|Latest entitlement state
reward_amount|amount|Entitlement magnitude
reward_unit|text|Approved asset code
credited_at?|time|Initial confirmed posting instant
original_reward_id?|id|Prior entitlement for audited corrections'''),
'wallet': ('One ledger movement', '''
transaction_id|id|Stable ledger movement key
user_id|id|Wallet owner
created_at|time|Movement creation instant
posted_at?|time|Authoritative posting instant
transaction_type|enum:reward_credit,redemption,reversal,adjustment,exchange|Proposed movement category
amount|amount|Unsigned magnitude in the specified unit
direction|enum:credit,debit|Balance impact sign
unit|text|Approved asset code
status|enum:pending,completed,failed|Movement posting status
source|text|Authoritative producer
reward_id?|id|Linked reward entitlement
withdrawal_id?|id|Linked payout request
reference_id|id|Originating business operation
original_transaction_id?|id|Movement being reversed or adjusted'''),
'withdrawals': ('One payout request', '''
withdrawal_id|id|Stable payout request key
user_id|id|Requesting account
requested_amount|amount|Requested payout magnitude
unit|text|Payout asset code
method|text|Approved payout method code
requested_at|time|Request accepted by backend
processing_at?|time|First processing state instant
final_at?|time|Most recent terminal transition instant
status|enum:requested,under_review,processing,completed,rejected,reversed|Latest payout state
reason_category?|enum:eligibility,provider,system,unknown|Approved non-sensitive reason group'''),
'referrals': ('One attribution claim', '''
referral_id|id|Stable attribution claim key
referrer_user_id|id|Inviting account
referred_user_id?|id|Attributed account after signup
created_at|time|Recorded invite creation
registered_at?|time|Attributed signup timestamp
activated_at?|time|First qualifying activation after signup
converted_at?|time|Verified conversion after activation
status|enum:created,registered,activated,converted,invalidated|Latest referral state
source|text|Attribution channel
rule_version|int|Eligibility and attribution rules applied'''),
'feature_events': ('One immutable event occurrence or transition', '''
event_id|id|Producer-generated retry-stable event key
event_name|text|Catalogue event name
user_id|id|Account taking action or affected
session_id?|id|Authenticated interaction session when present
timestamp|time|UTC occurrence time
received_at|time|Collector receive time
feature|text|Owning product feature
status?|text|Result validated against event contract
schema_version|int|Version of event contract
source|text|Event producer identifier
subject_id?|id|Feature instance or lifecycle entity key
transition_version?|int|Monotonic version for backend transitions
properties|object|Typed catalogue properties'''),
}

# name, feature, producer, trigger, subject, decision, required properties
EVENTS = [
('user_registered','Account','Auth','Account creation commits','users','Registrations','acquisition_source platform primary_device'),
('user_logged_in','Account','Auth','Authentication succeeds and session is opened','sessions','Returning users','session_id platform device'),
('user_logged_out','Account','Auth','Explicit logout closes an authenticated session','sessions','Session exits','session_id end_reason'),
('account_status_changed','Account','Auth','An approved account status transition commits','users','Account lifecycle','account_status'),
('onboarding_started','Account','Frontend','First onboarding screen renders in the flow','users','Onboarding starts',''),
('onboarding_milestone_completed','Account','Backend','Configured onboarding milestone is recorded','users','Onboarding progress','milestone_id'),
('onboarding_completed','Account','Backend','Final required onboarding step is accepted','users','Onboarding completions',''),
('task_viewed','Tasks','Frontend','Task card meets the proposed visibility rule','tasks','Task discovery','task_id task_type'),
('task_opened','Tasks','Frontend','Task detail renders after selection','tasks','Task discovery','task_id task_type'),
('task_started','Tasks','Backend','An eligible attempt is persisted','task_activity','Task starts','activity_id task_id task_type'),
('task_completed','Tasks','Backend','A completion signal is accepted for an attempt','task_activity','Task completions','activity_id task_id task_type'),
('task_validated','Tasks','Backend','An authoritative validation decision is committed','task_activity','Task completion rate','activity_id task_id validation_status'),
('task_failed','Tasks','Backend','Attempt transitions to failed or expires as abandoned','task_activity','Task failures','activity_id task_id failure_category'),
('reward_pending','Rewards','Rewards service','Pending entitlement is recorded','rewards','Pending rewards','reward_id reward_amount reward_unit'),
('reward_credited','Rewards','Ledger','Reward posting commits and entitlement is credited','rewards','Reward credits','reward_id transaction_id reward_amount reward_unit'),
('reward_reversed','Rewards','Ledger','Linked compensating movement posts','rewards','Reward reversals','reward_id transaction_id original_transaction_id'),
('reward_corrected','Rewards','Ledger','Audited correction posts against original entitlement','rewards','Reward corrections','reward_id original_reward_id transaction_id'),
('daily_reward_claimed','Daily rewards','Backend','A claim is accepted for its configured reward day','feature_events','Feature adoption','claim_id'),
('streak_updated','Streaks','Backend','A streak changes after eligibility evaluation','feature_events','Feature usage','streak_days'),
('mission_started','Missions','Backend','User joins a mission version','feature_events','Feature usage','mission_id'),
('mission_completed','Missions','Backend','Mission conditions are verified','feature_events','Feature usage','mission_id'),
('badge_earned','Badges','Backend','Configured badge award commits','feature_events','Feature usage','badge_id'),
('spin_started','Spin','Backend','Eligible spin is accepted','feature_events','Feature usage','spin_id'),
('spin_completed','Spin','Backend','Spin outcome is recorded','feature_events','Feature usage','spin_id'),
('referral_created','Referrals','Backend','Invitation is recorded','referrals','Referrals created','referral_id source'),
('referral_registered','Referrals','Backend','Attribution is accepted for a signup','referrals','Referral registrations','referral_id referred_user_id rule_version'),
('referral_activated','Referrals','Backend','Attributed account passes activation rule','referrals','Referral activations','referral_id referred_user_id rule_version'),
('referral_converted','Referrals','Backend','Conversion eligibility is verified','referrals','Referral conversions','referral_id referred_user_id rule_version'),
('wallet_transaction_created','Wallet','Ledger','A ledger operation is recorded','wallet','Wallet transactions','transaction_id amount unit direction transaction_type'),
('wallet_transaction_completed','Wallet','Ledger','A movement is posted','wallet','Wallet credit volume','transaction_id amount unit direction transaction_type'),
('wallet_transaction_reversed','Wallet','Ledger','Compensating entry posts against the original','wallet','Wallet reversals','transaction_id original_transaction_id amount unit direction'),
('withdrawal_requested','Withdrawals','Payout backend','A payout request is committed','withdrawals','Withdrawal requests','withdrawal_id requested_amount unit method'),
('withdrawal_under_review','Withdrawals','Payout backend','Request enters review','withdrawals','Pending queue','withdrawal_id'),
('withdrawal_processing','Withdrawals','Payout backend','Request enters processing','withdrawals','Processing time','withdrawal_id'),
('withdrawal_completed','Withdrawals','Payout backend','Payout settles per provider reconciliation','withdrawals','Completed withdrawals','withdrawal_id requested_amount unit method'),
('withdrawal_rejected','Withdrawals','Payout backend','A request is denied and holds are released','withdrawals','Rejected withdrawals','withdrawal_id reason_category'),
('withdrawal_reversed','Withdrawals','Payout backend','A completed payout is reversed with reconciliation','withdrawals','Reversed withdrawals','withdrawal_id reason_category'),
('support_request_created','Support','Support backend','A ticket is accepted','feature_events','Support requests','ticket_id issue_category'),
('help_article_viewed','Help center','Frontend','An authenticated article view renders','feature_events','Help-center engagement','article_id'),
]
