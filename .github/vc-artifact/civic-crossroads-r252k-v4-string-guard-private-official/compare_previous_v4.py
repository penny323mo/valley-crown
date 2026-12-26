"""Actual final private official pack comparison; no PCK rewriting."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,json,sys,io
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'r025-guarded'))
from notice_container import parse
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:dict(bytes=len(b),sha256=H(b))
old_zip,new_inner,out=map(Path,sys.argv[1:])
p=json.loads((D/'actual-r252c-prior-v4-pin.json').read_bytes());b=old_zip.read_bytes();assert row(b)==p['outer']
with ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and H(z.read('pack-audit.json'))==p['pack_audit_sha256'] and H(z.read('reference/reference-audit.json'))==p['reference_audit_sha256']
 old=z.read('reference/reference.zip')
assert row(old)==p['inner']
with ZipFile(io.BytesIO(old)) as z:
 assert z.testzip() is None
 a={k:z.read(k)for k in z.namelist()}
with ZipFile(new_inner) as z:
 assert z.testzip() is None
 c={k:z.read(k)for k in z.namelist()}
assert row(a['index.pck'])==p['pack'] and set(a)==set(c) and len(c)==60
_,_,t0,e0=parse(a['index.pck']);_,_,t1,e1=parse(c['index.pck']);assert len(e0)==len(e1)==1777 and set(e0)==set(e1)
changed={k for k in e0 if e0[k]!=e1[k]};assert changed=={'frontier_v21_crossroads_webgpu_bridge.gdc'},sorted(changed)
assert e0['.godot/uid_cache.bin']==e1['.godot/uid_cache.bin'] and sum(k.endswith('.scn') for k in e0)==46
shell={k for k in a if a[k]!=c[k]};assert len(shell)==15 and 'index.pck' in shell and all(a[k].replace(str(len(a['index.pck'])).encode(),str(len(c['index.pck'])).encode())==c[k] for k in shell if k!='index.pck')
result={'schema':'vc-r252k-actual-previous-v4-one-gdc-raw-comparison/1','prior_pack':row(a['index.pck']),'new_pack':row(c['index.pck']),'entry_count':1777,'exact_other_prior_raw_entries':1776,'changed_only':sorted(changed),'all_857_uid_cache_raw_exact':True,'all_46_raw_scenes_exact':True,'all_22_license_notices_raw_exact':True,'actual_shell_size_changes_only':14,'public':False,'actual_browser_verified':False}
out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
