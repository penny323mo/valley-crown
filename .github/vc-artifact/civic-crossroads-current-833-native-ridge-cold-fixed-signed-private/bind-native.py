from pathlib import Path
import json,hashlib,sys,zipfile,io,subprocess,shutil
D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest();P=lambda b:{'bytes':len(b),'sha256':H(b)}
base,mf,out=map(Path,sys.argv[1:])
p=json.loads((D/'actual-independent-native-ridge-cold-pin.json').read_bytes());q=json.loads((D/'expected-compiled-833-manifest.json').read_bytes())
assert p['schema']=='vc-private-833-native-ridge-cold-gate-independent-official/1' and p['actual_browser_pending'] and not p['publish'] and not p['public'] and q['actual_native_ridge_cold_gate_official_pin_sha256']==H((D/'actual-independent-native-ridge-cold-pin.json').read_bytes())
m=json.loads(mf.read_bytes());assert H(mf.read_bytes())=='725e82eb669e1f0390ca1060a57ee4b25b959395eb8c2e0f48624aad5f8a447f'
def inv(root):return {z.relative_to(root).as_posix():P(z.read_bytes())for z in root.rglob('*')if z.is_file()}
assert inv(base)==m['files']
def gh(s):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+s])
for kind in ['reference','proof']:
 k=p['actual_metadata'][kind];a=json.loads(gh('actions/artifacts/'+str(k['artifact'])));j=json.loads(gh('actions/jobs/'+str(k['job'])));assert a['id']==k['artifact'] and not a['expired'] and a['workflow_run']['id']==k['run']==j['run_id'] and a['workflow_run']['head_sha']==k['activation_commit'] and j['id']==k['job'] and j['status']=='completed' and j['conclusion']=='success' and a['size_in_bytes']==k['bytes'] and a['digest']=='sha256:'+k['sha256']
ref=gh('actions/artifacts/'+str(p['actual_metadata']['reference']['artifact'])+'/zip');assert P(ref)==p['actual_reference_outer']
with zipfile.ZipFile(io.BytesIO(ref))as z:
 assert z.testzip()is None;a=z.read('reference/reference-audit.json');i=z.read('reference/reference.zip');b=z.read('pack-audit.json')
 assert H(a)==p['actual_reference_audit_sha256'] and H(b)==p['actual_pack_audit_sha256'] and P(i)==p['actual_inner_reference']
 with zipfile.ZipFile(io.BytesIO(i))as zz:assert zz.testzip()is None;newpack=zz.read('index.pck')
assert P(newpack)==p['actual_pack']==q['files']['index.pck']
assert set(q['files'])==set(m['files']) and {k for k,v in m['files'].items()if q['files'][k]!=v}=={'index.pck','index.html','vc-static-config.js'}
source={'index.pck':newpack,'index.html':(D/'index.html').read_bytes(),'vc-static-config.js':(D/'vc-static-config.js').read_bytes()}
assert all(P(v)==q['files'][k]for k,v in source.items())
shutil.copytree(base,out/'package')
for k,v in source.items():(out/'package'/k).write_bytes(v)
assert inv(out/'package')==q['files']
(out/'manifest.json').write_bytes((D/'expected-compiled-833-manifest.json').read_bytes())
(out/'native-binding-receipt.json').write_text(json.dumps({'actual_new_native_pck':p['actual_pack'],'actual_converged833_prior_manifest_sha256':H(mf.read_bytes()),'actual_compiled_833_manifest_sha256':H((out/'manifest.json').read_bytes()),'actual_830_other_old_files_exact':True,'actual_browser_cold_pending':True,'public':False},sort_keys=True,indent=2)+'\n')
