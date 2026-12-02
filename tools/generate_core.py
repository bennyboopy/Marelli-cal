#!/usr/bin/env python3
from __future__ import annotations
import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
SCHEMA=ROOT/'shared/mm8gmc_core_v3.json'
PYOUT=ROOT/'classic/mm8gmc_generated.py'
RSOUT=ROOT/'rust/src/generated.rs'

def hx(v): return int(v,16) if isinstance(v,str) else int(v)
def rust_str(x): return json.dumps(str(x),ensure_ascii=False)
def rust_opt_addr(v): return f'Some(0x{hx(v):X})' if v else 'None'
def rust_labels(xs): return '&['+','.join(rust_str(x) for x in xs)+']'
def rust_axis(a):
    return ('AxisDescriptor { address:%s, count:%d, bits:%d, signed:%s, units:%s, equation:%s, labels:%s }' % (
        rust_opt_addr(a.get('address')),int(a.get('count',0)),int(a.get('bits',16)),str(bool(a.get('signed'))).lower(),rust_str(a.get('units','')),rust_str(a.get('equation','X')),rust_labels(a.get('labels',[]))))
def rust_policy(p):
    return {
      'read_only':'WritePolicy::ReadOnly','expert_only':'WritePolicy::ExpertOnly','effect_tuner_lambda':'WritePolicy::EffectTunerLambda',
      'effect_tuner_vva':'WritePolicy::EffectTunerVva','injector_studio_fuel':'WritePolicy::InjectorStudioFuel',
      'injector_studio_only':'WritePolicy::InjectorStudioOnly','injector_studio_paired_delta_only':'WritePolicy::InjectorPairedDelta',
      'injector_studio_manual_only':'WritePolicy::InjectorManualOnly'
    }[p]

def generate_py(s):
    lines=['# GENERATED from shared/mm8gmc_core_v3.json; do not hand edit.',f'SCHEMA_VERSION = {s["schema_version"]}']
    for k,out in [('target','TARGET'),('checksum','CHECKSUM'),('catalog','CATALOG'),('dtc_rules','DTC_RULES'),('preserved_upstream_dtc','PRESERVED_UPSTREAM_DTC'),('unresolved_dtc','UNRESOLVED_DTC'),('definitions','REV15_DEFINITIONS'),('native_catalog','REV15_NATIVE_CATALOG')]:
        lines.append(f'{out} = '+repr(s[k]))
    return '\n'.join(lines)+'\n'

def generate_rs(s):
    sigs=[]
    for x in s['target']['signatures']:
        val=(x.get('hex') or x.get('ascii').encode().hex()).upper()
        sigs.append(f'    Signature {{ offset:0x{hx(x["offset"]):X}, hex:{rust_str(val)} }},')
    dtcs=[]
    for d in s['dtc_rules']:
        dtcs.append(f'    DtcRule {{ code:{rust_str(d["code"])}, address:0x{hx(d["address"]):X}, expected_hex:{rust_str(d["expected_hex"])}, masked_hex:{rust_str(d["masked_hex"])}, confidence:{rust_str(d["confidence"])} }},')
    native=[]
    for d in s['native_catalog']:
        native.append('    MapDescriptor { id:0x%04X, name:%s, category:%s, data_address:0x%X, bits:%d, rows:%d, cols:%d, signed:%s, units:%s, equation:%s, x:%s, y:%s, write_policy:%s, confidence:%s },' % (
            hx(d['id']),rust_str(d['name']),rust_str(d['category']),hx(d['data_address']),int(d['bits']),int(d['rows']),int(d['cols']),str(bool(d['signed'])).lower(),
            rust_str(d.get('units','')),rust_str(d.get('equation','X')),rust_axis(d['x']),rust_axis(d['y']),rust_policy(d['modern_write_policy']),rust_str(d['confidence'])))
    return f'''// GENERATED from shared/mm8gmc_core_v3.json; do not hand edit.\npub const SCHEMA_VERSION:u32={s['schema_version']};\npub const ROM_SIZE:usize=0x{int(s['target']['image_size']):X};\npub const CHECKSUM_WORD:usize=0x{hx(s['checksum']['word_address']):X};\npub const CHECKSUM_COMP:usize=0x{hx(s['checksum']['complement_address']):X};\npub const NATIVE_MAP_COUNT:usize={len(native)};\npub const SIGNATURES:[Signature;{len(sigs)}]=[\n{chr(10).join(sigs)}\n];\npub const REV15_NATIVE:[MapDescriptor;{len(native)}]=[\n{chr(10).join(native)}\n];\npub const DTC_RULES:[DtcRule;{len(dtcs)}]=[\n{chr(10).join(dtcs)}\n];\n'''

def main():
    s=json.loads(SCHEMA.read_text(encoding='utf-8'))
    PYOUT.write_text(generate_py(s),encoding='utf-8')
    outputs=[str(PYOUT)]
    if RSOUT.parent.exists():
        RSOUT.write_text(generate_rs(s),encoding='utf-8'); outputs.append(str(RSOUT))
    else:
        print('skip missing Rust target:',RSOUT.parent)
    print('generated',*outputs,'native',len(s['native_catalog']))
if __name__=='__main__': main()
