"""Read exact committed Git blobs into disposable Windows CI source directory.
No normalization or source change; preserve checkout/raw mismatch evidence."""
from pathlib import Path
import json,hashlib,subprocess,sys,os
assert len(sys.argv)==4 and os.name=='nt' and os.environ['GITHUB_ACTIONS']=='true'
commit=sys.argv[1];out=Path(sys.argv[2]);proof=Path(sys.argv[3]);assert len(commit)==40 and commit==os.environ['GITHUB_SHA'] and not out.exists()
H=lambda b:hashlib.sha256(b).hexdigest()
old='.github/vc-artifact/civic-crossroads-r208w-windows-warp-dual-webgpu'
new='.github/vc-artifact/civic-crossroads-r208w2-windows-raw-source-checkout-retry'
def blob(f):return subprocess.check_output(['git','cat-file','blob',commit+':'+f])
raw_marker=blob(new+'/approved.json');m=json.loads(raw_marker)
assert m['schema']=='vc-r208w2-windows-raw-source-checkout-retry-activation-v1'and m['private']and not m['public']and not m['gameplay']and not m['physical_hardware_claim']
assert m['prior_actual_prebrowser_failure_sha256']=='5b1bf0cd705ecbf3dc3d6be870ff54eb0f6aa4954eff8c494999321d2ce1e294'
self_raw=blob(new+'/recover_exact_git_source.py');assert H(self_raw)==m['raw_source_recovery_sha256']
raw_manifest=blob(old+'/SHA256SUMS');assert H(raw_manifest)==m['old_exact_source_manifest_sha256']=='de1a4ed7ab3accd3e96e91b3be54502dae2a1cc9924228191b4136fb3bfa040d'
rows={}
for line in raw_manifest.decode().splitlines():
 sha,f=line.split('  ',1);assert f==Path(f).name and len(sha)==64 and f not in rows;rows[f]=sha
rows['SHA256SUMS']=H(raw_manifest)
assert len(rows)==9;out.mkdir(parents=True)
comparisons=[]
for f,expected in sorted(rows.items()):
 b=blob(old+'/'+f);assert H(b)==expected and len(b)>0
 ck=Path(old)/f;cb=ck.read_bytes()if ck.is_file()else None
 comparisons.append({'file':f,'expected_git_blob_sha256':expected,'actual_raw_git_blob_bytes':len(b),'checkout_sha256':H(cb)if cb else None,'checkout_bytes':len(cb)if cb else None,'checkout_exact':cb==b,'checkout_crlf_to_lf_exact':bool(cb and cb!=b and cb.replace(b'\r\n',b'\n')==b)})
 (out/f).write_bytes(b);assert H((out/f).read_bytes())==expected
q={'schema':'vc-r208w2-actual-raw-committed-source-readback-v1','actual_commit':commit,'actual_marker_sha256':H(raw_marker),'actual_old_manifest_sha256':H(raw_manifest),'actual_all_raw_committed_source_exact':True,'actual_checkout_mismatch_count':sum(not x['checkout_exact']for x in comparisons),'actual_checkout_crlf_only_count':sum(x['checkout_crlf_to_lf_exact']for x in comparisons),'actual_core_autocrlf':subprocess.run(['git','config','--get','core.autocrlf'],capture_output=True,text=True).stdout.strip(),'comparisons':comparisons,'prior_failure_actual_cause':'Source manifest mismatch, conversion not assumed until actual checkout comparison'}
proof.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print(json.dumps(q,indent=2))
