#!/usr/bin/env python3
from pathlib import Path
p = Path(__file__).resolve().parent.parent / 'docs' / 'exegp' / 'ROUND6-ACCEPTANCE.md'
assert '0x0803FDC8' in p.read_text(encoding='utf-8')
print('OK exegp_round6_acceptance')