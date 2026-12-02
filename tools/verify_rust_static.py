#!/usr/bin/env python3
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
s=json.loads((ROOT/'shared/mm8gmc_core_v3.json').read_text())
g=(ROOT/'rust/src/generated.rs').read_text(); l=(ROOT/'rust/src/lib.rs').read_text(); a=(ROOT/'rust/src/tauri_adapter.rs').read_text(); m=(ROOT/'rust/src/main.rs').read_text()
assert s['schema_version']==3
assert len(s['native_catalog'])==54
assert 'NATIVE_MAP_COUNT:usize=54' in g
assert 'REV15_NATIVE:[MapDescriptor;54]' in g
assert f'DTC_RULES:[DtcRule;{len(s["dtc_rules"])}]' in g
for d in s['native_catalog']:
    assert d['name'] in g
for d in s['dtc_rules']:
    assert d['code'] in g and d['expected_hex'] in g
for sym in ['strict_target','checksum_valid','correct_checksum','read_descriptor','mask_dtcs','descriptor_by_id']:
    assert f'pub fn {sym}' in l or f'fn {sym}' in l
assert 'expected_native_map_count()' in a and 'native_detected_maps' in a and 'got {}' in a
assert 'REV15_NATIVE.iter()' in m
for f in [g,l,a,m]:
    assert f.count('{')==f.count('}'), 'brace mismatch'
    assert f.count('(')==f.count(')'), 'paren mismatch'
print('Rust native-54 generated/static contract: PASS')
