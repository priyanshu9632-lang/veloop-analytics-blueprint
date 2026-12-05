"""Render the ER and operating diagrams from the proposed model."""
from pathlib import Path
import subprocess
from model import MODEL
output=Path('public/reports')
relations=[
    ('users','sessions','user_id'),('users','task_activity','user_id'),
    ('tasks','task_activity','task_id'),('sessions','task_activity','session_id (optional)'),
    ('users','rewards','user_id'),('task_activity','rewards','activity_id (optional)'),
    ('users','wallet','user_id'),('rewards','wallet','reward_id (optional)'),
    ('users','withdrawals','user_id'),('withdrawals','wallet','withdrawal_id (optional)'),
    ('users','referrals','referrer_user_id and referred_user_id'),
    ('users','feature_events','user_id'),('sessions','feature_events','session_id (optional)'),
    ('wallet','wallet','original_transaction_id (optional)'),
    ('rewards','rewards','original_reward_id (optional)')
]
keys={}
header='digraph G { graph [bgcolor="white", rankdir=LR, pad=.3]; node [shape=record,style=filled,fillcolor="#e7f4f0",color="#23675e",fontname="Arial"]; edge [fontname="Arial",fontsize=9,color="#407970"];'
rows=[]
for entity,(_,spec) in MODEL.items():
    fields=[line.split('|')[0].rstrip('?') for line in spec.strip().splitlines()]
    keys[entity]=fields[0]
    label=[entity,'PK '+fields[0],*fields[1:5]]
    rows.append(f'{entity} [label="{{{"|".join(label)}}}"];')
for parent,child,fk in relations:
    rows.append(f'{parent} -> {child} [label="{fk}   1 : 0..n"];')
for filename,graph in [
    ('10-entity-relationship.svg',header+'\n'.join(rows)+'}'),
    ('16-pipeline.svg',header+'''source [label="Application + backend outbox"]; raw [label="Append-only raw storage"]; validate [label="Schema + quality checks"]; typed [label="Typed analytics layer"]; report [label="BI + reporting"]; quarantine [label="Quarantine / replay"]; source -> raw -> validate -> typed -> report; validate -> quarantine; }''')
]:
    subprocess.run(['dot','-Tsvg','-o',str(output/filename)],input=graph,text=True,check=True)
