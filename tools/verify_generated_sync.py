#!/usr/bin/env python3
from pathlib import Path
import hashlib, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
files=[p for p in [ROOT/'classic/mm8gmc_generated.py',ROOT/'rust/src/generated.rs'] if p.exists()]
before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
subprocess.check_call([sys.executable,str(ROOT/'tools/generate_core.py')])
after={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
if before!=after: raise SystemExit('generated files were stale; regenerate and commit')
print('generated-core sync: PASS')
