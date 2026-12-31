"""Verify actual R361 -> R366 byte-exact cache reuse, no chunks written, no hosting."""
from pathlib import Path
import hashlib,json,sys,importlib.util
W=Path(__file__).resolve().parent.parent;D=Path(__file__).resolve().parent
X=W/'vc-r366-r361-entry-stable-cache-prep';Y=W/'vc-r366-r361-chunk-cache-source-prep'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError('HOLD '+m)
def read(p):return json.loads(p.read_text())
def write(n,x):
 p=D/n;need(not p.exists(),'fresh '+n);p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def module(name,p):
 s=importlib.util.spec_from_file_location(name,p);r=importlib.util.module_from_spec(s);s.loader.exec_module(r);return r
sys.dont_write_bytecode=True
need(sha(X/'receipt.json')=='323786f1528629ceaa44715216de3916424c8413b5bb2f0ca9b4613eb856c040','exact prior actual proof')
need(sha(X/'actual-entry-stable-stream-reconstruction.json')=='181a1c1737065ada5bda694359d7b8e4aebe46cff8b8eb700acbfa6d834cc31f','exact prior actual stream')
prior=read(X/'receipt.json')
need(sha(X/'derive_entry_stable.py')==prior['source_recipe_sha256'],'exact prior boundary recipe')
r=module('prior_recipe',X/'derive_entry_stable.py');q=module('prior_adoption',Y/'derive.py');p=q.load_prior_method()
oldstage=Path('/tmp/vc-r361-native-adoption-stage');curstage=Path('/tmp/vc-r366-native-adoption-stage')
OLD_S='357919b5c850d796c921866d48ad75535a785a0d95fc0c753a429cbb759d79f6';OLD_M='b4a5ca9cde05998c0aef213b0899a53944baa343fbb962d043fc4615f5b6b4ea';OLD_P='9a197325eedf719e774c0b8f53e65e0702f90d88f6dbba3e60071a7c4fd656b5'
CUR_S='9a981e0e7f5f252ff7e4f84c6e17368d6fed0ffbbcabf861f228e76a9efc10b2';CUR_M='8e9455b97ae3b149d4248ebfb693a5129f41b3b17811b435ee0e334f1931cd2d';CUR_P='0660afd54c50a7a99081821f1bd5669b63834af573fc61b9f9c23364d0851cc9'
E='f500b24ae6b48ff8c5c88dce395a50918a2948313973db5eef8bfb077f85c7a2'
need(sha(W/'vc-r366-split-native-only-export/export-receipt.json')==E,'exact R366 official export')
oldr,oldm,oldp=q.stage(oldstage,OLD_S,OLD_M,OLD_P)
curr,curm,curp=q.stage(curstage,CUR_S,CUR_M,CUR_P);need(curr['actual_export_sha256']==E,'export chain')
old,oldmeta=r.entry_plan(p,oldp,OLD_P);cur,curmeta=r.entry_plan(p,curp,CUR_P)
need(sha(X/'r361-entry-stable-plan.json')==prior['actual_plan_sha256'] and old==read(X/'r361-entry-stable-plan.json'),'all earlier R361 chunk boundaries reproduced')
cmp=p.reuse(old,cur);base={(x['sha256'],x['bytes']):x for x in old['chunks']}
whole=hashlib.sha256();shared=novel=offset=0;events=[]
with oldp.open('rb') as po,curp.open('rb') as pn,curp.open('rb') as expected:
 for x in cur['chunks']:
  need(x['offset']==offset,'contiguous logical destination')
  prev=base.get((x['sha256'],x['bytes']));src,sr=(po,prev) if prev else (pn,x)
  src.seek(sr['offset']);remaining=x['bytes'];dig=hashlib.sha256()
  while remaining:
   n=min(remaining,p.BLOCK);v=src.read(n);actual=expected.read(n);need(len(v)==n and actual==v,'exact actual byte equality');dig.update(v);whole.update(v);remaining-=n
  need(dig.hexdigest()==x['sha256'],'exact chunk SHA')
  if prev:shared+=x['bytes']
  else:novel+=x['bytes']
  events.append({'index':x['index'],'destination_offset':offset,'source':'R361' if prev else 'R366','source_offset':sr['offset'],'bytes':x['bytes'],'sha256':x['sha256'],'actual_byte_equal':True})
  offset+=x['bytes']
 need(expected.read(1)==b'','complete real file')
need(whole.hexdigest()==CUR_P and offset==cur['whole_bytes'] and shared==cmp['shared_bytes'] and novel==cmp['potential_warm_new_pack_bytes'] and shared+novel==offset,'whole exact reconstruction')
unique={(x['sha256'],x['bytes']) for m in (old,cur) for x in m['chunks']}
write('r366-entry-stable-plan.json',cur)
proof={'schema':'vc-r374-r366-entry-stable-readonly/1','prior_plan_sha256':prior['actual_plan_sha256'],'actual_old_stage_sha256':OLD_S,'actual_new_stage_sha256':CUR_S,'actual_new_manifest_sha256':CUR_M,'actual_new_export_sha256':E,'actual_reconstructed_sha256':whole.hexdigest(),'actual_reconstructed_bytes':offset,'actual_reused_bytes':shared,'actual_novel_bytes':novel,'actual_reused_fraction':shared/offset,'original_chunk_count':len(old['chunks']),'current_chunk_count':len(cur['chunks']),'actual_old_metadata':oldmeta,'actual_current_metadata':curmeta,'actual_extent_sources':events,'actual_full_byte_match':True,'two_version_theoretical_unique_bytes':sum(x[1] for x in unique),'two_version_raw_whole_bytes':old['whole_bytes']+cur['whole_bytes'],'cold_wasm_bytes':curm['wasm']['bytes'],'actual_binary_chunks_written':False,'actual_duplicate_pck_written':False,'actual_browser':False,'actual_phone':False,'actual_host_cache':False,'actual_host_billing':False,'public':False}
write('actual-reconstruction.json',proof)
write('receipt.json',{'source_only':True,'actual_byte_proof':True,'recipe_sha256':sha(D/'derive.py'),'actual_proof_sha256':sha(D/'actual-reconstruction.json'),'actual_plan_sha256':sha(D/'r366-entry-stable-plan.json'),'actual_new_pack_sha256':CUR_P,'actual_new_export_sha256':E,'actual_reused_bytes':shared,'hypothetical_same_scheme_warm_bytes':novel,'public':False,'actual_network':False,'actual_host_billing':False})
print(json.dumps({k:v for k,v in proof.items() if k!='actual_extent_sources'},indent=2))
