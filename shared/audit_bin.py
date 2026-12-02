#!/usr/bin/env python3
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'classic'))
from mm8gmc_core import *
def main():
 if len(sys.argv)!=2: raise SystemExit('usage: audit_bin.py file.bin')
 p=Path(sys.argv[1]); b=p.read_bytes(); ok,s,c,e=checksum_status(b)
 rep={'file':p.name,'bytes':len(b),'sha256':sha256(b),'strict_target':strict_target(b),'checksum':{'valid':ok,'stored':s,'complement':c,'expected':e},'native_map_count':54,'native_maps':{},'rev15_delta':{},'dtc':{}}
 for m in native_rev15_catalog(): rep['native_maps'][m.uid]={'name':m.name,'address':hex(m.address),'geometry':[m.rows,m.cols],'signed':m.signed,'units':m.units,'values':read_map(b,m)}
 for m in builtin_rev15_delta(): rep['rev15_delta'][m.uid]={'name':m.name,'values':read_map(b,m)}
 for r in DTC_RULES: rep['dtc'][r['code']]=dtc_state(b,r)
 print(json.dumps(rep,indent=2))
if __name__=='__main__':main()
