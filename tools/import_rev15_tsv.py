#!/usr/bin/env python3
from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TSV=ROOT/'shared/rev15_native_catalog.tsv'
SCHEMA=ROOT/'shared/mm8gmc_core_v3.json'

def ax(parts):
    addr,count,bits,signed,units,eq,labels=parts
    return {
        'address': addr or None,
        'count': int(count or 0),
        'bits': int(bits or 16),
        'signed': bool(int(signed or 0)),
        'units': units,
        'equation': eq or 'X',
        'labels': [x for x in labels.split(',') if x!=''] if labels else []
    }

def confidence(uid,title):
    n=int(uid,16)
    if uid=='0x5003': return 'VERY_HIGH'
    if uid in {'0x5000','0x5001','0x5002','0x5010','0x5011','0x5012','0x5013','0x5014','0x5025'}: return 'HIGH'
    if uid in {'0x5015'}: return 'MEDIUM_HIGH'
    if uid in {'0x5027','0x5028','0x5029','0x502A','0x502B','0x502C','0x502D','0x502E','0x502F','0x5030','0x5031'}: return 'HIGH_STRUCTURE_SEMANTIC_CAUTION'
    if n>=0x5032: return 'REV15_RESEARCH'
    if 'UNRESOLVED' in title or 'PARTIAL' in title or 'Candidate' in title: return 'RESEARCH_PARTIAL'
    if uid in {'0x5004','0x5005','0x5006','0x5007','0x5008','0x5009'}: return 'HIGH_STRUCTURE'
    return 'EXEC_BOUND_RESEARCH'

def policy(uid):
    if uid=='0x5000': return 'effect_tuner_lambda'
    if uid=='0x5002': return 'effect_tuner_lambda'
    if uid=='0x5003': return 'effect_tuner_vva'
    if uid=='0x5025': return 'injector_studio_fuel'
    return {
      '0x5032':'injector_studio_only',
      '0x5033':'injector_studio_paired_delta_only',
      '0x5034':'read_only',
      '0x5035':'read_only',
      '0x5036':'injector_studio_paired_delta_only',
      '0x5037':'injector_studio_manual_only',
      '0x5038':'read_only',
      '0x5039':'read_only',
    }.get(uid, 'expert_only' if uid in {'0x5001','0x5004','0x5005','0x5006','0x5007','0x5008','0x5009'} else 'read_only')

rows=[]
for raw in TSV.read_text(encoding='utf-8').splitlines():
    p=raw.split('|')
    if len(p)!=24: raise SystemExit(f'bad field count {len(p)}: {raw[:100]}')
    uid,title,cat,address,bits,rows_n,cols_n,signed,units,eq=p[:10]
    d={
      'id':uid,'name':title,'category':cat,'data_address':address,'bits':int(bits),
      'rows':int(rows_n),'cols':int(cols_n),'signed':bool(int(signed)),'units':units,
      'equation':eq or 'X','x':ax(p[10:17]),'y':ax(p[17:24]),
      'confidence':confidence(uid,title),'modern_write_policy':policy(uid),'classic_policy':('expert_raw_warn' if policy(uid)=='read_only' else 'expert_raw')
    }
    rows.append(d)
if len(rows)!=54 or len({x['id'] for x in rows})!=54: raise SystemExit('catalog count/id failure')
s=json.loads(SCHEMA.read_text(encoding='utf-8'))
s['schema_version']=3
s['catalog']['base_revision']='REV15'
s['catalog']['base_count']=54
s['catalog']['revision']='REV15_NATIVE'
s['catalog']['delta_count']=0
s['catalog']['planned_total']=54
s['catalog']['native_count']=54
s['native_catalog']=rows
# Preserve legacy definitions as the REV15 research/injector subset for compatibility.
SCHEMA.write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('updated schema',SCHEMA,'native maps',len(rows))
