"""Render the executive summary as a two-page PDF."""
import json
import sys
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

p=json.load(open(sys.argv[1]))
rows={r[0]:r[1] for r in p['datasets']}
styles=getSampleStyleSheet()
styles['Heading1'].textColor=colors.HexColor('#13564d')
styles['BodyText'].leading=16
doc=SimpleDocTemplate('public/reports/01-executive-summary.pdf',title='VELOOP Analytics Executive Summary',author='Analytics blueprint')
story=[]
def add(title, text):
    story.extend([Paragraph(title,styles['Heading2']),Paragraph(text,styles['BodyText']),Spacer(1,14)])
story.append(Paragraph('VELOOP Rewards | Analytics readiness',styles['Heading1']))
add('Executive summary', 'Product data readiness and operating blueprint. The source workbooks contain fictional data for analytical testing. Product availability, production schema and operational metrics require verification.')
add('Scope', 'The review covers the account lifecycle, earning attempts, rewards, wallet, payouts, referrals, engagement and support. The package includes versioned event contracts, a logical data model, KPI definitions, a responsive dashboard blueprint and an implementation backlog.')
add('What the supplied data supports', f"The behavior workbook contains {rows['01_Users_1000']:,} user rows, {rows['05_Task_Activity']:,} task-attempt rows and {rows['03_Feature_Events']:,} feature-event rows. These are input row counts from the simulation. The profile shows data grain, coverage, time spans and relationship results. The quality audit flags {len(p['quality'])} nonzero dataset-field checks, with overlapping issues counted separately.")
add('Where measurement is blocked', 'The material contains no standalone reward, wallet, withdrawal or referral fact tables. A reward status flag on an attempt can inform exploration, while credit verification depends on posted movements. A referral interaction event can indicate intent. Conversion requires a verified attribution lifecycle.')
add('Priorities', 'Confirm stable user, transaction and payout IDs. Add authoritative transition histories and reconcile each asset independently. Approve retention, access and minimum data collection before wiring production dashboards.')
story.append(PageBreak())
story.append(Paragraph('Implementation and decision gates',styles['Heading1']))
add('Gate 1 | Source contracts', 'Engineering and Product confirm which features are live or planned. Agree on event time, producer, stable identifiers, transition versions and rule ownership. Finance validates reporting grain, unit precision and the compensation model.')
add('Gate 2 | Measurement quality', 'Emit authoritative events via a durable outbox. Check schema, IDs, chronology, ownership and reconciliation prior to dashboard refresh. Preserve raw lineage to replay delivery failures. Make late-arriving records and missing coverage visible.')
add('Gate 3 | Business reporting', 'Review the KPI definitions with owners. Limit the pilot to metrics with reliable source evidence. Make cohort maturity, event qualification, asset units and freshness explicit. Expand the scope after reconciled pilot runs.')
add('Risks and open decisions', 'Key open items include provider callback semantics, source timezone, activation and referral definitions, payout reconciliation and data retention. See the verification register for owners and evidence required to close each item.')
add('Evidence and traceability', 'The source register lists the task brief and two linked Drive workbooks. The profiling, quality and feasibility workbooks trace simulated findings to individual sheets. Supporting specifications, diagrams and wireframes are cross-referenced in the final report.')
doc.build(story)
