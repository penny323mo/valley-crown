"""Offline future release seal. No hosting/remote writes. Never manufactures proof.
Input is independently reviewed, exact public-safe payload and actual raw receipts.
Reject unknown/held proof rather than converting source-only results to playability.
"""
from pathlib import Path
import hashlib,json,re,sys
H=re.compile(r"^[a-f0-9]{64}$")
R=re.compile(r"^r[1-9]\d{0,8}$")
E=re.compile(r"^frontier-[A-Za-z0-9-]+\.html$")
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def dump(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
def demand(x,msg):
 if not x:raise SystemExit("HOLD: "+msg)
def pin(file,expected):demand(H.fullmatch(expected or '') is not None and sha(file)==expected,f"exact reviewed source digest mismatch: {file.name}")
def safe(path):return len(path)<=240 and all(re.fullmatch(r"[A-Za-z0-9._-]+",s) and s not in ['.','..'] for s in path.split('/'))
def main():
 payload,stage_receipt,browser,native,admission,out=map(Path,sys.argv[1:])
 a=load(admission);b=load(browser);n=load(native)
 demand(a.get('schema')=='vc-independent-public-release-admission/3','independent public admission schema missing')
 stage=load(stage_receipt)
 demand(stage.get('public') is True and stage.get('private') is False and stage.get('native_only_private') is not True,'private stage cannot be relabeled public')
 demand(a.get('reviewed_public_host_contract') is True and a.get('no_private_receipts_or_save_data') is True and a.get('existing_pages_source_approved') is True,'public host and access review missing')
 demand(a.get('release') and R.fullmatch(a['release']) and a.get('mode') in ('duel','crossroads','parallel'),'release mode invalid')
 flags=['actual_browser','actual_native_title_start','actual_paid_gameplay','exact_scope','public_access_approved','fresh_only','no_auto_start','reviewed_public_payload','independent_audit']
 demand(all(a.get(x) is True for x in flags),'actual independently reviewed launch/paid gameplay/access approval incomplete')
 for f,k in [(stage_receipt,'exact_stage_sha256'),(browser,'actual_browser_receipt_sha256'),(native,'native_gameplay_receipt_sha256')]:pin(f,a.get(k,''))
 # Existing browser raw receipt pass:false never admitted. Unknown future
 # proof must have exact stage and actual browser + paid gameplay fields
 # as part of its independently authored raw proof, not just a summary.
 demand(b.get('pass') is True and b.get('stage_sha256')==a['exact_stage_sha256'],'actual browser exact stage proof did not pass')
 demand(b.get('actual_browser_run') is True and b.get('actual_public_route_equivalent') is True and b.get('exact_public_route_prefix')==a.get('exact_public_route_prefix'),'actual exact public-route-equivalent browser run missing')
 demand(b.get('full_product_pass') is True,'opening screenshot alone is insufficient')
 demand(b.get('actual_paid_gameplay') is True and b.get('actual_native_title_start') is True,'raw browser paid gameplay/title start missing')
 demand(n.get('pass') is True,'native gameplay proof did not pass')
 demand(n.get('stage_sha256')==a['exact_stage_sha256'] and n.get('native_pack_sha256')==a.get('native_pack_sha256'),'native gameplay proof exact stage/pack mismatch')
 demand(n.get('actual_paid_gameplay') is True,'native gameplay actual paid sequence missing')
 entry=a.get('entry','');pack=a.get('pack','')
 demand(E.fullmatch(entry) and safe(pack) and pack.endswith('.pck'),'entry or pack path invalid')
 demand(payload.is_dir() and not payload.is_symlink(),'payload directory invalid')
 files={}
 for f in sorted(payload.rglob('*')):
  demand(not f.is_symlink(),'symlink in payload')
  if not f.is_file():continue
  k=f.relative_to(payload).as_posix();demand(safe(k) and k not in ('release-manifest.json','release-receipt.json'),'invalid payload path')
  files[k]={'bytes':f.stat().st_size,'sha256':sha(f)}
 demand(entry in files and pack in files,'missing entry or pack')
 demand(files[entry]['sha256']==a.get('entry_sha256') and files[entry]['bytes']==a.get('entry_bytes') and files[entry]['bytes']<=131072,'entry exact mismatch')
 demand(files[pack]['sha256']==a.get('native_pack_sha256') and files[pack]['bytes']==a.get('native_pack_bytes'),'pack exact mismatch')
 canonical=''.join(path+'\0'+str(z['bytes'])+'\0'+z['sha256']+'\n' for path,z in sorted(files.items()))
 closure=hashlib.sha256(canonical.encode()).hexdigest()
 demand(closure==a.get('closure_sha256'),'actual reviewed payload closure mismatch')
 # Exact stage entry and pack bytes match underlying actual browser scope.
 stage=load(stage_receipt);stage_files=stage.get('stage_files',stage.get('files',stage))
 demand(stage_files.get(entry)==files[entry] and stage_files.get(pack)==files[pack],'actual stage immutable entry/pack mismatch')
 # No implicit copying old private evidence or mutating active pack.
 demand(not out.exists(),'output must be new independent directory')
 proof={k:a[k] for k in flags[:7]+['mode','exact_stage_sha256','native_pack_sha256','actual_browser_receipt_sha256','native_gameplay_receipt_sha256']}
 proof['scope']='independently-qualified-exact-release';proof['release_admission_receipt_sha256']=sha(admission)
 m={'schema':'vc-qualified-release/2','release':a['release'],'closure_sha256':closure,'entry':{'path':entry,**files[entry]},'proof':proof,'files':files}
 data=dump(m);demand(len(data)<=524288,'manifest exceeds bounded client size')
 prefix='play/releases/'+a['release']+'-'+closure+'/'
 demand(a.get('exact_public_route_prefix')=='https://penny323mo.github.io/valley-crown/'+prefix,'exact intended public origin/path mismatch')
 pointer={'schema':'vc-latest-pointer/2','state':'qualified','release':a['release'],'closure_sha256':closure,'manifest':{'path':prefix+'release-manifest.json','bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}}
 (out/prefix).mkdir(parents=True);(out/prefix/'release-manifest.json').write_bytes(data);(out/'latest.json').write_bytes(dump(pointer))
 print('Offline metadata sealed only; no site files copied or published. Preserve exact immutable payload, public readback still required.')
if __name__=='__main__':
 demand(len(sys.argv)==7,'provide payload, exact-stage-receipt, raw-browser-receipt, raw-native-gameplay-receipt, independent-reviewed-admission, new-output-directory')
 main()
