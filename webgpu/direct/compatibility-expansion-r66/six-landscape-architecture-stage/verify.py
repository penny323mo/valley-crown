#!/usr/bin/env python3
"""Read-only exact private stage verification; never starts a browser."""
from pathlib import Path
import json
from stage import HERE, STAGE, BASE, RECEIPT, inventory, sha
PIN='92c8bbf13785f6837de83ceb080c5bf2817ac2bbb5fad37fcd988b88b232c499'
r=STAGE/RECEIPT
assert sha(r)==PIN
receipt=json.loads(r.read_text());m=HERE/'stage-manifest-r66.json'
assert sha(m)==receipt['stage_manifest_sha256']
expected=json.loads(m.read_text());actual=inventory(STAGE);actual.pop(RECEIPT)
assert actual==expected
old=inventory(BASE)
assert len(old)==receipt['inherited_files']
assert all(actual[n]==v and (BASE/n).stat().st_ino==(STAGE/n).stat().st_ino for n,v in old.items())
assert {n:v for n,v in actual.items() if n not in old}==receipt['added']
assert receipt['architecture_preset']=='balanced' and receipt['architecture_full_profile_installed'] is False
assert sorted(x.name for x in (STAGE/'assets/architecture-r66').iterdir())==['SOURCE-CREDITS.json','medieval_wood_arm_r66_1k.jpg','medieval_wood_diff_2k.jpg','medieval_wood_nor_gl_r66_1k.jpg','roof_slates_02_arm_r66_1k.jpg','roof_slates_02_diff_2k.jpg','roof_slates_02_nor_gl_r66_1k.jpg']
print('EXACT PRIVATE R66 stage',len(actual),'files + receipt',PIN)
