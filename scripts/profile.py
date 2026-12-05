"""Aggregate the supplied fictional workbooks without exporting row-level data."""
from collections import Counter
from datetime import datetime, date
import json
import re
import sys
from openpyxl import load_workbook

def read(path):
    result = {}
    for sheet in load_workbook(path, read_only=True, data_only=True):
        rows = sheet.values
        columns = next(rows)
        indices = [i for i, name in enumerate(columns) if name]
        result[sheet.title] = (
            [columns[i] for i in indices],
            [tuple(row[i] for i in indices) for row in rows if any(v is not None for v in row)],
        )
    return result

def profile(primary, behavior):
    a = read(primary)
    b = read(behavior)
    sheets = a | b
    users = {r[0] for r in b['01_Users_1000'][1]}
    session_columns, session_rows = b['02_Sessions']
    sessions = {r[0]: r[session_columns.index('user_id')] for r in session_rows}
    metadata = {'Data_Dictionary','Synthetic_Summary','README_Data_Status','08_Data_Dictionary','09_README_Status'}
    aggregates, quality, relationships, charts = [], [], [], {}
    keys = {'01_Users_1000':'user_id','02_Sessions':'session_id','03_Feature_Events':'event_id',
            '04_Daily_Activity':'user_id,activity_date','05_Task_Activity':'activity_id',
            '06_Milestones':'user_id,milestone_type,milestone_datetime','07_Feature_Usage':'feature_name',
            '10_Event_Data_Quality_Audit':'event_id','Users_1000_Clean':'user_id','Users_Messy_Audit':'user_id'}
    def issue(name, field, problem, count, severity, logic, correction):
        if count:
            quality.append([f'DQ-{len(quality)+1:03}',name,field,problem,count,severity,logic,
                            'Possible producer, export, or fixture defect',correction,
                            'Validate at source and quarantine rule failures at ingestion','Data Engineering','Open'])
    for name, (fields, rows) in sheets.items():
        raw = dict(zip(fields,zip(*rows)))
        key = keys.get(name)
        seen = Counter(tuple(row[fields.index(k)] for k in key.split(',')) for row in rows) if key else Counter()
        dup = sum(n-1 for k,n in seen.items() if None not in k)
        aggregates.append([name,len(rows),len(fields),key or 'N/A',len([k for k in seen if None not in k]),dup,len(rows)-len(set(rows))])
        issue(name,key,'Duplicate key',dup,'High','Non-null key frequency minus first occurrence','Quarantine conflicting copies; preserve original identifiers')
        if key:
            issue(name,key,'Missing key',sum(n for k,n in seen.items() if None in k),'Critical','Null key component','Quarantine and recover source key')
        for field, values in raw.items():
            populated = [v for v in values if v is not None]
            dates = [v.isoformat() for v in populated if isinstance(v,(datetime,date))]
            numerics = [v for v in populated if type(v) in (float,int)]
            distinct = len(set(populated))
            text_values = [v for v in populated if isinstance(v,str)]
            category = field.endswith(('status','flag')) or field in {'feature_name','task_category','event_name','platform','device','acquisition_source','milestone_type'}
            distributions = json.dumps(Counter(str(v) for v in populated),ensure_ascii=False) if category and name not in metadata else ''
            yield ('columns',[name,field,len(values)-len(populated),distinct,min(dates,default=''),max(dates,default=''),
                              min(numerics,default=None),max(numerics,default=None),distributions])
            if name in metadata:
                continue
            issue(name,field,'Outer whitespace',sum(v != v.strip() for v in text_values),'Medium','Value differs from trimmed value','Normalize controlled tokens; retain raw evidence')
            if dates or field in {'event_datetime','registration_datetime'}:
                issue(name,field,'Malformed timestamp',sum(not isinstance(v,(datetime,date)) for v in populated),'High','Non-null value is not an Excel date cell','Replay or parse only with explicit date format')
            if field in {'event_datetime','registration_datetime','session_start','activity_date','milestone_datetime'}:
                issue(name,field,'Missing required time',len(values)-len(populated),'High','Null required time','Recover occurrence time from source')
            if numerics and field not in {'sequence_number'}:
                issue(name,field,'Negative numeric',sum(v < 0 for v in numerics),'High','Numeric field falls below zero','Investigate and correct upstream; preserve source')
                issue(name,field,'Invalid numeric',len(populated)-len(numerics),'High','Non-numeric cell in numeric field','Reject or replay invalid value')
            if name in {'Users_Messy_Audit','10_Event_Data_Quality_Audit'}:
                base = 'Users_1000_Clean' if name.startswith('Users') else '03_Feature_Events'
                base_fields,base_rows = sheets[base]
                if field in base_fields and (category or field in {'feature_name','event_name'}):
                    allowed = {r[base_fields.index(field)] for r in base_rows}
                    variants = {v.strip().casefold() for v in allowed if isinstance(v,str)}
                    issue(name,field,'Case/spacing variant',sum(v not in allowed and v.strip().casefold() in variants for v in text_values),'Medium','Trimmed casefold matches reference vocabulary','Map aliases to canonical spelling')
                    issue(name,field,'Unexpected category',sum(v not in allowed and v.strip().casefold() not in variants for v in text_values),'High','Value outside supplied clean sheet vocabulary','Review and map or quarantine')
        if 'user_id' in raw and not name.startswith(('01_Users','Users_')):
            missing = sum(v is None for v in raw['user_id'])
            orphan = sum(v is not None and v not in users for v in raw['user_id'])
            relationships.append([name,'user_id','01_Users_1000',len(rows)-missing-orphan,missing,orphan])
            issue(name,'user_id','Orphan account',orphan,'Critical','Left anti-join to behavior Users','Quarantine or reconcile source identifiers')
        if 'session_id' in raw and name != '02_Sessions':
            missing = sum(v is None for v in raw['session_id'])
            orphan = sum(v is not None and v not in sessions for v in raw['session_id'])
            mismatch = sum(v in sessions and sessions[v] != u for v,u in zip(raw['session_id'],raw['user_id']))
            relationships.append([name,'session_id','02_Sessions',len(rows)-missing-orphan,missing,orphan])
            issue(name,'session_id','Orphan session',orphan,'High','Left anti-join to behavior Sessions','Reconcile or quarantine')
            issue(name,'session_id','Session owner mismatch',mismatch,'High','Joined session owner differs from row user_id','Correct attribution before user reporting')
        for first,last in [('session_start','session_end'),('task_viewed_at','task_started_at'),('task_started_at','task_completed_at')]:
            if first in raw and last in raw:
                count = sum(type(a) is datetime and type(b) is datetime and a>b for a,b in zip(raw[first],raw[last]))
                issue(name,last,'Impossible chronology',count,'High',f'{last} earlier than {first}','Recover ordered authoritative timestamps')
        if name=='03_Feature_Events':
            charts['Engagement'] = Counter(raw['feature_name']).most_common(8)
            charts['Overview'] = sorted(Counter(v.date().isoformat()[:7] for v in raw['event_datetime'] if type(v) is datetime).items())
        if name=='01_Users_1000':
            charts['Users'] = Counter(raw['account_status']).most_common()
        if name=='05_Task_Activity':
            charts['Tasks'] = Counter(raw['task_status']).most_common()
    for label, records in [('datasets',aggregates),('quality',quality),('relationships',relationships)]:
        for row in records:
            yield label,row
    yield 'charts',charts

def main():
    results = {}
    for kind,row in profile(*sys.argv[1:3]):
        results.setdefault(kind,[]).append(row)
    with open(sys.argv[3],'w',encoding='utf-8') as stream:
        json.dump(results,stream,ensure_ascii=False,indent=2)

if __name__ == '__main__':
    main()
