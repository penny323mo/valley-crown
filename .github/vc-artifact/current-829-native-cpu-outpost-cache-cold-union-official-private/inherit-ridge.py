from pathlib import Path
import hashlib
root=Path('.github/vc-artifact')
priors=[(root/'civic-crossroads-r272m-typed-satellite-preview-official','b38c76fa27b86b11a203e47066709dda5fb6b913229f5c9863b64f5fb381076d'),(root/'civic-crossroads-current-native-paid-stage-transport-private-official','03cc2731cd2fc16c4dd8767d90a7b8422966d7235a1ae8aebdda35b6e8739187'),(root/'civic-crossroads-current-native-count-five-stage-private-official','fc0cb7043cc631e44f624df91cea7c7629c4bfde339eaa057852ba6c6ee15184'),(root/'civic-crossroads-current-native-count-stage-ash-private-official','494b9e05773b991fd3b50dcf35a78efc7b906e544c36aa12ab6ee82b4ed11284'),(root/'civic-crossroads-current-native-count-stage-v3-ash-private-official','32d88b45814bd02e26bb252bee57317761a8212b504622ccf1caa53468f67f4c'),(root/'civic-crossroads-current-native-count-stage-v3-ash-v281-private-official','cddc126376e78ac0e1bd145072ebe5aa4a952c402954e3fe18df017f843bac64')]
new=root/'civic-crossroads-current-native-v281-ridge-classifier-private-official'
import json,re
H=lambda b:hashlib.sha256(b).hexdigest()
def rows(d,expected=None):
 f=(d/'SHA256SUMS').read_bytes()
 if expected is not None:assert H(f)==expected
 out={}
 for l in f.decode().splitlines():
  sha,n=l.split('  ',1);p=Path(n)
  assert re.fullmatch('[0-9a-f]{64}',sha) and not p.is_absolute() and '..' not in p.parts and p.as_posix()==n and n not in out and n!='approved.json'
  b=(d/p).read_bytes();assert H(b)==sha;out[n]=b
 return out
inherited={}
for path,h in priors:inherited.update(rows(path,h))
custom=rows(new)
a=json.loads(custom['actual-ridge-classifier-independent-admission.json'])
assert a['schema']=='vc-current-actual-ridge-classifier-native-admission/1' and a['native_only'] is True and a['public'] is False
assert a['actual_merged_native_ash_current_scope'] is True and a['actual_ash_helper_source_path']=='frontier_v25_current_ash_settlement_authority.gd' and not a['actual_added_source_rows'] and a['actual_v281_current_outpost_stock_scope'] is True and a['actual_native_ridge_current_scope'] is True and a['actual_masked_source_classifier_scope'] is True
source_names=set(a['actual_changed_source_rows'])|set(a['actual_added_source_rows'])
required={'source-plan.json','prior-independent-official-pin.json','overlay-binding.json','pack-contract.json','pins.json','source.part-00','source.part-01','source.part-02','prior-current-source.part-00','prior-current-source.part-01','prior-current-source.part-02','strict_crossroads_pack.py','strict_crossroads_shell.py','verify_uid_roundtrip.gd','build-ci.sh','actual-ridge-classifier-independent-admission.json','verify-actual-ridge-classifier-admission.py'}
# Evidence files are individually pinned in the admission by exact relative filename and SHA. They are not inferred from checkout.
proof=set(a['actual_independent_evidence_sha256'])
assert not (proof&required or proof&source_names)
assert set(custom)==required|source_names|proof
for n,h in a['actual_independent_evidence_sha256'].items():assert H(custom[n])==h
for i in range(3):assert custom[f'prior-current-source.part-{i:02}']==inherited[f'source.part-{i:02}']
for n,b in inherited.items():
 if n in custom:continue
 p=new/n;assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
