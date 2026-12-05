"""Build publishable specifications and aggregate workbooks."""
import csv
import json
import sys
from pathlib import Path
from collections import Counter
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from model import EVENTS, MODEL

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'public/reports'
def workbook(filename, sheets):
    book = Workbook()
    book.remove(book.active)
    for name, columns, rows in sheets:
        sheet = book.create_sheet(name)
        sheet.append(['VELOOP Analytics Blueprint • SIMULATED DATA AND PROPOSED CONTRACTS'])
        sheet.merge_cells(start_row=1,start_column=1,end_row=1,end_column=len(columns))
        sheet.append(columns)
        for row in rows:
            sheet.append(row)
        sheet.freeze_panes = 'B3'
        sheet.auto_filter.ref = f'A2:{get_column_letter(len(columns))}{sheet.max_row}'
        for row in sheet.iter_rows():
            for cell in row:
                if cell.row < 3:
                    cell.fill = PatternFill('solid',fgColor='164E4B')
                    cell.font = Font(color='FFFFFF',bold=True)
                elif cell.row % 2:
                    cell.fill = PatternFill('solid',fgColor='EAF5F2')
                cell.alignment = Alignment(vertical='top',wrap_text=True)
        for index,label in enumerate(columns,1):
            values = [len(str(cell.value or '')) for cell in tuple(sheet.columns)[index-1][2:]]
            sheet.column_dimensions[get_column_letter(index)].width = min(57,max(14,len(label)+3,max(values,default=0)+2))
        for index in range(3,sheet.max_row+1):
            sheet.row_dimensions[index].height = min(110, max(26, 15 * max(
                1 + len(str(cell.value or '')) // int(sheet.column_dimensions[cell.column_letter].width)
                for cell in sheet[index])))
    book.save(REPORTS / filename)

FIELDS = {}
TYPES = {'id':('string','usr_sim_001','Nonempty stable identifier; immutable'),
         'time':('timestamp','2026-08-01T10:00:00Z','Valid ISO 8601 timestamp normalized to UTC'),
         'amount':('decimal','12.50','Nonnegative decimal; enforce configured per-unit precision'),
         'int':('integer',1,'Integer ≥ 0'), 'text':('string','example_code','Trimmed nonempty approved token'),
         'object':('object','{}','JSON object; reject unseen keys per schema version')}
for entity,(grain,spec) in MODEL.items():
    for line in spec.strip().splitlines():
        name,kind,definition = line.split('|')
        required = not name.endswith('?')
        name = name.rstrip('?')
        if kind.startswith('enum:'):
            allowed = kind[5:]
            dtype,example,rule = 'enum',allowed.split(',')[0],'Must match an allowed value'
        else:
            allowed = ''
            dtype,example,rule = TYPES[kind]
        FIELDS[entity,name] = [entity,name,dtype,definition,example,'Yes' if required else 'No',allowed,rule,
                               {'users':'Auth','sessions':'Auth','wallet':'Ledger','withdrawals':'Payout backend','rewards':'Rewards service'}.get(entity,'Feature producer'),
                               'Restricted' if kind=='id' or entity in {'wallet','withdrawals'} else 'Internal',
                               f'{grain}: {definition.lower()}','Proposed']
extra = {
    'milestone_id':('id','Identifier of configured onboarding milestone'),
    'claim_id':('id','Identifier of accepted daily claim'),
    'streak_days':('int','Eligible consecutive days after the update'),
    'mission_id':('id','Identifier of mission version'),
    'badge_id':('id','Identifier of badge definition'),
    'spin_id':('id','Identifier of accepted spin'),
    'ticket_id':('id','Opaque support ticket identifier'),
    'article_id':('id','Identifier of viewed help article'),
    'issue_category':('text','Approved support category code'),
}
for name,(kind,definition) in extra.items():
    dtype,example,rule=TYPES[kind]
    FIELDS['event_properties',name]=['event_properties',name,dtype,definition,example,'Conditional','',rule,'Feature producer','Internal','Event-specific grouping or deduplication','Proposed']
field_headers=['Entity','Field','Type','Definition','Example','Required','Allowed values','Validation','Source','Sensitivity','Analytical use','Status']
workbook('09-data-dictionary.xlsx',[('Dictionary',field_headers,FIELDS.values())])
def field(name, entity):
    return FIELDS.get((entity,name)) or next(value for (_,key),value in FIELDS.items() if key==name)
events, coverage, handoff = [], [], []
for index,(name,feature,producer,trigger,entity,kpi,required) in enumerate(EVENTS,1):
    requirement=f'EV-{index:03}'
    critical = producer in {'Auth','Ledger','Payout backend'} or name in {'task_started','task_validated','referral_converted'}
    priority='Critical' if critical else 'High' if producer!='Frontend' else 'Medium'
    dedup='event_id plus (event_name, subject_id, transition_version)' if producer!='Frontend' else 'Retry-stable event_id'
    payload='; '.join(f'{p}: {field(p,entity)[2]}' for p in required.split()) or 'No additional properties'
    events.append([requirement,name,trigger,trigger,'Required','Required','Required (UTC)','Required',feature,
                   'Event-specific outcome when defined',payload,'session_id for session-bound user actions',
                   'Typed JSON envelope',f'{dedup}; validate subject ownership and properties',producer,
                   f'Measure {kpi.lower()}',kpi,'Proposed',priority])
    coverage.append([feature,name,trigger if producer=='Frontend' else 'See feature flow',trigger if producer!='Frontend' else 'Collect interaction',
                     kpi,required,name,producer,f'How does {kpi.lower()} vary over time?','Proposed',priority])
    if critical:
        common=['event_id','user_id','event_name','timestamp','feature','schema_version','source','subject_id','transition_version']
        acceptance=f'Exercise: {trigger}. Replay the same delivery twice and verify one usable {name} with correct subject, event time and version. Try a missing required property and verify quarantine.'
        for prop in dict.fromkeys(common+required.split()):
            f=field(prop,entity)
            handoff.append([requirement,name,trigger,prop,f[2],'Yes',f[7],dedup,
                            'Producer occurrence time in UTC; received_at assigned by collector',producer,kpi,acceptance,priority])
workbook('08-event-tracking-plan.xlsx',[('Event catalogue',['Requirement','Event name','Trigger','Definition','User ID','Event ID','Timestamp','Schema version','Feature','Status','Required properties','Optional properties','Data type','Validation','Source','Business purpose','KPI dependency','Implementation status','Priority'],events)])
workbook('03-data-coverage-matrix.xlsx',[('Coverage',['Product area','Feature','User action','System action','Business outcome','Data required','Proposed event','Source','Business question','Status','Priority'],coverage)])
workbook('04-user-analytics-spec.xlsx',[('Fields',field_headers,[v for k,v in FIELDS.items() if k[0] in {'users','sessions'}])])
workbook('15-developer-handoff.xlsx',[('Critical payloads',['Requirement','Event','Trigger','Payload field','Type','Required','Validation','Deduplication','Timestamp','Source','Why and KPI dependency','Acceptance test','Priority'],handoff)])
with (ROOT/'scripts/kpis.psv').open() as stream:
    kpis=list(csv.reader(stream,delimiter='|'))
kpi_rows=[]
for area,name,formula,source,fields,owner,purpose in kpis:
    limitation = ('Require full follow-up or mark recent cohorts provisional' if 'within' in formula else
                  'Report independently by unit; asset conversion rules require separate verification' if 'unit' in fields else
                  'Sensitive to instrumentation coverage and late-arriving records')
    kpi_rows.append([area,name,formula.split(' in W')[0],formula,fields,source,'Daily','UTC W = [start, end)',owner,purpose,
                     f'Use changes in {name.lower()} to {purpose[0].lower()+purpose[1:]}; inspect coverage first',limitation,'Proposed'])
workbook('11-kpi-catalogue.xlsx',[('KPIs',['Area','Name','Definition','Formula','Required fields','Source','Frequency','Date basis','Stakeholder','Purpose','Interpretation','Limitation','Status'],kpi_rows)])
dashboard=[]
for row in kpi_rows:
    area,name,_,formula,_,source,freq,_,_,decision,*_=row
    view='100% stacked bar' if 'distribution' in name.lower() else 'Daily trend with headline total'
    dimensions={'Users':'acquisition_source, platform','Engagement':'feature, task_type','Rewards':'feature, reward_unit','Wallet':'unit, transaction_type','Withdrawals':'method, unit','Referrals':'source, rule_version','Support':'issue_category, article_id'}[area]
    dashboard.append([area,name,formula,source,view,'Date, applicable dimensions',dimensions,'Trailing 30 UTC days or custom',freq,f'How is {name.lower()} changing?',decision])
dashboard += [['Overview',*item[1:]] for item in dashboard if item[1] in {'Daily active users','Feature adoption','Reward credits','Wallet transactions','Withdrawal requests','Referral conversions'}]
workbook('14-dashboard-specifications.xlsx',[('Visuals',['Dashboard','Metric','Calculation','Source','Visualization','Filters','Dimensions','Date range','Refresh','Business question','Decision supported'],dashboard)])
profile=json.loads(Path(sys.argv[1]).read_text())
workbook('12-simulated-data-profiling.xlsx',[
    ('Datasets',['Dataset','Rows','Columns','Key grain','Distinct complete keys','Duplicate key excess','Exact row excess'],profile['datasets']),
    ('Fields',['Dataset','Field','Missing','Distinct non-null','Earliest date','Latest date','Numeric min','Numeric max','Category distribution'],profile['columns']),
    ('Relationship tests',['Dataset','Field','Parent','Matched','Missing','Orphaned'],profile['relationships']),
    ('KPI feasibility',['KPI','Readiness','Evidence or required data'],[
        ['Registrations','Conditional','01_Users_1000 contains timestamp and key; document timezone and reject invalid or duplicate keys'],
        ['Task starts','Conditional','05_Task_Activity contains start timestamp and attempt key; check join and chronology'],
        ['Task completion rate','Blocked','Task status is present; authoritative validated_at and validation_status are absent'],
        ['Reward credits','Blocked','Task reward_status is an indicator; need entitlement and posted ledger movement'],
        ['Wallet credit volume','Blocked','No wallet movement export with direction, amount, unit and posting time'],
        ['Processing time','Blocked','No payout transition records with processing and completion instants'],
        ['Referral conversion rate','Blocked','No referral claim and independently verified conversion timestamp']])])
workbook('13-data-quality-audit.xlsx',[('Issues',['Issue ID','Dataset','Field','Issue type','Records affected','Severity','Detection logic','Likely cause','Correction','Prevention','Owner','Status'],profile['quality'])])
charts=profile['charts'][0]
summary={'datasets':profile['datasets'],'charts':charts,'issues':len(profile['quality']),'events':len(EVENTS),'fields':len(FIELDS),'kpis':len(kpis)}
(ROOT/'public/profile.js').write_text('window.profile = '+json.dumps(summary,ensure_ascii=False)+';\n')

uncertainties = [
('A01','Stable cross-system account identifier','Reliable identity joins','Critical','Auth','Confirm IDs from two independent staging producers'),
('A02','Ledger movement key, asset registry and compensation policy','Reconcile credits and reversals per unit','Critical','Finance and Ledger','Sample reconciled staging movements'),
('A03','Payout transitions, provider settlement, timestamps','Measure queue and completed payouts','Critical','Payout Engineering','Trace a complete and reversed staging payout'),
('A04','Supported earning features and external providers','Choose feasible task instrumentation','High','Product','Review feature catalogue and callback contracts'),
('A05','Task validation authority and provider IDs','Compute validated completion','High','Task Engineering','Confirm validation payload and duplicate handling'),
('A06','Referral windows, eligibility and activation rule','Measure attribution and conversion','High','Growth','Sign off rule version and eligibility examples'),
('A07','Source timezone, clock skew and late events','Establish consistent date windows','High','Data Engineering','Verify timestamps against staging source logs'),
('A08','Session timeout, activity allowlist and anonymous policy','Define repeat activity and session reporting','High','Product Analytics','Approve lifecycle examples and event allowlist'),
('A09','Data retention and geographic reporting boundaries','Protect privacy','High','Privacy','Approve retention and aggregate cohort policy'),
('A10','Dashboard freshness and incident ownership','Operate production reports','Medium','Analytics','Confirm refresh SLA and alert routing'),
('A11','Calendar submission deadline and submission channel','Submit on time and through the intended channel','Medium','Assignment sponsor','Confirm calendar date and submission destination'),
]
workbook('19-assumption-verification-register.xlsx',[
    ('Assumptions',['ID','Unknown','Why it matters','Risk','Owner','Verification action','Status','Source checked'],
     [[*item,'To Be Verified','Assignment brief and supplied workbooks'] for item in uncertainties]),
    ('Sources',['Information','Source','Source type','Date checked','Status','Notes'],[
     ['Project scope and integrity rules','Data_Analyst_01 (4).pdf','Internal','2026-12-05','Confirmed','Confirmed as assignment requirements'],
     ['Simulated user dimension and messy examples','https://drive.google.com/file/d/1O4J9wfhykDpzszd5f2z-_JG4SS7rOGdb/view','Simulated','2026-12-05','Confirmed','Supplied fictional workbook'],
     ['Simulated lifecycle, sessions, events and attempts','https://drive.google.com/file/d/1u2vdTb0MmjKzRqQdnV865XJr1vFi1dYl/view','Simulated','2026-12-05','Confirmed','Supplied fictional workbook; table coverage only'],
     ['Product help center documents reward units and support topics','https://www.velooprewards.in/help-center','Official','2026-12-05','Confirmed','Verifies public documentation; production events and live feature coverage require confirmation'],
     ['Public level guidance describes XP-based progression and corrections','https://www.velooprewards.in/help-center/earning/level-system','Official','2026-12-05','Confirmed','Published behavior informs model review; verify implementation with Engineering'],
     ['Third-party activity can be delayed or fail due to provider conditions','https://www.velooprewards.in/disclaimer','Official','2026-12-05','Confirmed','Supports modelling pending and provider failure independently'],
     ['Product feature availability and event producer contracts','Assignment brief, product context','Internal','2026-12-05','To Be Verified','Feature examples establish candidate areas'],
     ['Proposed analytics contract','Data dictionary and event catalogue','Internal','2026-12-05','Proposed','Requires production owner validation']])])
workbook('18-readiness-scorecard.xlsx',[('Scorecard',['Area','Score (0–2)','Evidence','Priority','Next gate'],[
    ['Event coverage',1,'39 proposed events; behavior data contains simulated names','High','Verify staging emission and coverage'],
    ['Engineered instrumentation',0,'Producer lifecycle and delivery semantics unverified','Critical','Stage idempotent outbox and replay tests'],
    ['Data model',1,'Proposed ERD with absent transaction sources','Critical','Confirm ledger and payout grain'],
    ['Dictionary',1,'Field contracts are proposed','High','Review with producer owners'],
    ['KPI definitions',1,'Draft formulas and feasibility checks','High','Approve windows, sources and owners'],
    ['Data quality',1,'Measured checks on fictional exports','High','Configure production cross-source controls'],
    ['Dashboard',1,'Wireframes and partial simulated aggregates','Medium','Approve schemas and quality gate'],
    ['Access',0,'Role proposal only','High','Review grants and retention'],
    ['Documentation',1,'Blueprint, workbooks and handoff','Medium','Assign version owners'],
    ['Reporting',0,'No production refresh or reconciliation evidence','High','Run a reconciled daily pilot'],
    ['Scale','0 = no production evidence; 1 = design or simulation; 2 = verified staging or operational readiness','','','']
])])
workbook('20-implementation-backlog.xlsx',[('Backlog',['Priority','Requirement','Reason','Dependency','Owner','Stage'],
    [[priority,task,reason,dependency,owner,stage] for priority,task,reason,dependency,owner,stage in [
    ('Critical','Align stable identity keys','Prevent misattribution','Auth contract','Auth Engineering','Pre-launch'),
    ('Critical','Approve unit registry and immutable ledger IDs','Enable financial reconciliation','Finance review','Ledger Engineering','Pre-launch'),
    ('Critical','Capture withdrawal state history','Compute as-of queue and settlement','Payout provider semantics','Payout Engineering','Pre-launch'),
    ('Critical','Emit durable authoritative outbox events','Prevent duplicate outcomes and lost events','Stable IDs','Platform','Pre-launch'),
    ('High','Capture task validation and callback linkage','Separate receipt from eligibility','Provider survey','Task Engineering','Pre-launch'),
    ('High','Apply schema, chronology and same-owner join controls','Prevent invalid reporting','Raw landing layer','Data Engineering','Pre-launch'),
    ('High','Approve access grants and retention','Protect restricted data','Privacy review','Privacy','Pre-launch'),
    ('High','Approve versioned referral conversion rule','Measure verified conversion','Growth sign-off','Growth','Pilot'),
    ('High','Reconcile DAU, rewards and wallet aggregates','Validate production reporting','Quality gate','Analytics and Finance','Pilot'),
    ('Medium','Pilot seven dashboards with owners','Validate decisions and SLA','Reconciled aggregates','Analytics','Pilot'),
    ('Low','Add approved coarse geography','Enable regional breakdowns','Privacy review and cohort size','Product','Post-launch')
    ]])])
workbook('metric-event-change-log.xlsx',[('Change log',['Date','Change','Old definition','New definition','Reason','Affected KPIs','Affected dashboards','Affected reports','Owner','Version'],[
    ['2026-12-05','Proposed baseline','Initial draft','Authoritative payout completion from reconciliation settlement','Consistent settlement measurement','Completed withdrawals; Processing time','Withdrawals; Overview','Executive and Operations','Payout Engineering','0.1'],
    ['2026-12-05','Proposed baseline','Initial draft','Task completion receipt and task validation are distinct events','Maintain different source-of-truth stages','Task completions; Completion rate','Engagement','Product analytics','0.1']
])])
