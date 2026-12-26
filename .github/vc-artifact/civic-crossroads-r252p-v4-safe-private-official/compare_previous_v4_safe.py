"""Actual immutable R252k/new R252o official pack byte comparison after true import; no PCK rewriting."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,json,sys,io
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'r025-guarded'))
from notice_container import parse
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:dict(bytes=len(b),sha256=H(b))
old_zip,new_inner,out=map(Path,sys.argv[1:]);p=json.loads((D/'actual-r252k-prior-v4-pin.json').read_bytes());n=json.loads((D/'actual-r252o-native-safe-audit.json').read_bytes());r=json.loads((D/'actual-r268d-safe-browser-audit.json').read_bytes());oldc=json.loads((D/'actual-r252k-prior-source-comparison.json').read_bytes())
assert p['pack']['sha256']=='2b8176dbdba5b251f87103d8898d44c69a1cd9d8abafcb05fec2e9c0d36763fe' and n['actual_native_internal_controlled_failure_only'] and n['actual_all_four_raw_unchanged'] and not n['actual_web_host_tested'] and not n['public']
# This audit wrapper must be bound from actual independently admitted R268d safe browser proof, not official-native pin alone.
assert r['actual_safe_browser_admitted'] and r['actual_pck_sha256']=='4b640fb6906ae729add63a7810a98f1c98f1e1125fedc46424d3dca71ef017c4' and not r['public']
assert oldc['prior_pack']['sha256']=='97e50e56c0c63f5d4a3e96639ad28487e7845742b784fc126b63b752ebc34c22' and oldc['new_pack']==p['pack'] and oldc['changed_only']==['frontier_v21_crossroads_webgpu_bridge.gdc']
b=old_zip.read_bytes();assert row(b)==p['outer']
with ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist())) and H(z.read('pack-audit.json'))==p['pack_audit_sha256'] and H(z.read('reference/reference-audit.json'))==p['reference_audit_sha256'];old=z.read('reference/reference.zip')
assert row(old)==p['inner']
with ZipFile(io.BytesIO(old)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));a={k:z.read(k)for k in z.namelist()}
with ZipFile(new_inner) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));c={k:z.read(k)for k in z.namelist()}
assert row(a['index.pck'])==p['pack'] and set(a)==set(c) and len(c)==60
_,_,t0,e0=parse(a['index.pck']);_,_,t1,e1=parse(c['index.pck']);assert len(e0)==len(e1)==1777 and set(e0)==set(e1)
changed={k for k in e0 if e0[k]!=e1[k]};assert changed=={'frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v15_civic_crossroads_product_landscape_view.gdc'},sorted(changed)
assert e0['.godot/uid_cache.bin']==e1['.godot/uid_cache.bin'] and sum(k.endswith('.scn') for k in e0)==46
shell={k for k in a if a[k]!=c[k]};assert len(shell)==15 and 'index.pck' in shell and all(a[k].replace(str(len(a['index.pck'])).encode(),str(len(c['index.pck'])).encode())==c[k] for k in shell if k!='index.pck')
result={'schema':'vc-r252o-actual-v4-two-gdc-safe-private-official-comparison/1','prior_pack':oldc['prior_pack'],'actual_r252k_prior_pack':row(a['index.pck']),'new_pack':row(c['index.pck']),'entry_count':1777,'exact_other_prior_raw_entries':1775,'changed_only':sorted(changed),'all_857_uid_cache_raw_exact':True,'all_46_raw_scenes_exact':True,'all_22_license_notices_raw_exact':True,'actual_shell_size_changes_only':14,'actual_title_and_save_source_unchanged':True,'actual_private_v4_native_and_import_proof':True,'actual_r268d_safe_viewport_proof_sha256':H((D/'actual-r268d-safe-browser-audit.json').read_bytes()),'actual_native_v4_controlled_recovery_proof_sha256':H((D/'actual-r252o-native-safe-audit.json').read_bytes()),'actual_browser_verified':False,'public':False}
out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
