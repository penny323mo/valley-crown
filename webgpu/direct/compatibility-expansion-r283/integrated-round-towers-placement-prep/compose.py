#!/usr/bin/env python3
"""Source-only R283 recipe, actual R276 base, exact reversible two-file patch."""
from pathlib import Path
import hashlib,json,difflib,subprocess
D=Path(__file__).resolve().parent; W=D.parent
A=W/'vc-r276-integrated-private-source'; P=A/'project'
B=W/'vc-r279-integrated-horse-web-round-fort-prep'
C=W/'vc-r281-build-placement-prep'
T=W/'vc-r278-real-fort-watchtower-pair-prep'
H=W/'vc-r276-integrated-horse-web-understory-prep'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p,h=None):
 if h:assert sha(p)==h,(p,sha(p),h)
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
a=read(A/'actual-import-receipt.json','d0d20b0481164890a7f1a91ac210a8dcdde55635eaf937e8b85ffc55eb46b953')
h=read(H/'source-receipt.json','47e8377f781aeffdacb444bd5a6e472a61fb3435fd81cfd935c8f56fca0b1c90')
b=read(B/'source-receipt.json','9d97011ccdcf1cf80e751a7da2a1ac2c73f1a972c68d3a354d2077274847d0ac')
proof=read(B/'actual-isolated-observer/receipt.json','0be32742d518b76dfab2a83a89195ef14f392db6cec16d48327955c01813c550')
t=read(T/'source-receipt.json','837575121f5ff74dd9ee33ea855992099cfb7577977dddf61e935b7e65452c51')
c=read(C/'receipt.json','b3ef0fc5552bfefc47d07a8ddd5b74006f7bcc2f3b645627c9f145ebd2fe05de')
assert a['source_receipt_sha256']==sha(A/'source-receipt.json') and a['candidate_overlay_receipt_sha256']==sha(H/'source-receipt.json')
assert proof['pass'] and proof['actual_native_scene'] and not proof['actual_render'] and not proof['actual_new_import']
assert proof['actual_candidate_source_receipt_sha256']==sha(B/'source-receipt.json') and proof['actual_base_import_receipt_sha256']==sha(A/'actual-import-receipt.json')
assert proof['source_ledger_verified'] and proof['existing_import_ledger_verified'] and proof['original_full_ledger_before_after_verified']
s=read(A/'actual-source-files.json',a['source_files_sha256']); i=read(A/'actual-import-files.json',a['import_files_sha256']); f=read(A/'actual-full-files.json',a['full_files_sha256'])
assert len(s)==2626 and len(i)==806 and len(f)==3522
assert {k:v for k,v in f.items() if not k.startswith('.godot/')}==s and {k:v for k,v in f.items() if k.startswith('.godot/imported/')}==i
assert s==read(H/'expected-source-files.json',h['expected_source_files_sha256']) and i==read(H/'expected-import-files.json',h['expected_import_files_sha256'])
# Verify entire actual R276 project hashes; no writes to this tree.
actual={p.relative_to(P).as_posix():sha(p) for p in P.rglob('*') if p.is_file()}
assert actual==f,'R276 actual base mutated'
old=dict(s)
k=t['source_change']['path']; j=c['path'].removeprefix('rebuild/')
assert k!=j and b['changed_source'][k]['after']==t['source_change']['after']==proof['exact_candidate_sha']
assert sha(T/(k+'.patch'))==t['source_change']['patch']
assert sha(C/c['forward_patch'])==c['forward_sha256'] and sha(C/c['inverse_patch'])==c['inverse_sha256']
assert not t['new_uid'] and t['new_source_assets']==t['new_raw_bytes']==0
for x,v in c['unchanged_actual_native_source_hashes'].items():assert s[x]==sha(P/x)==v
for x,v in h['unchanged_critical_source_pins'].items():assert s[x]==v
changes={}; fw=[]; iv=[]
for x,src,pre,post,patch in [(k,T/k,t['source_change']['before'],t['source_change']['after'],T/(k+'.patch')),(j,C/c['candidate_file'],c['original_sha256'],c['candidate_sha256'],C/c['forward_patch'])]:
 assert sha(P/x)==s[x]==f[x]==pre and sha(src)==post
 assert subprocess.check_output(['patch','--silent','-o','-','-i',str(patch),str(P/x)])==src.read_bytes()
 assert subprocess.check_output(['patch','--silent','-R','-o','-','-i',str(patch),str(src)])==(P/x).read_bytes()
 for a1,b1,array in [(P/x,src,fw),(src,P/x,iv)]:
  array += difflib.unified_diff(a1.read_text().splitlines(keepends=True),b1.read_text().splitlines(keepends=True),fromfile='a/rebuild/'+x,tofile='b/rebuild/'+x)
 changes[x]={'before':pre,'after':post,'bytes':src.stat().st_size,'from':str(src.relative_to(W)),'exact_forward_inverse':True}
 s[x]=f[x]=post
assert {x for x in s if s[x]!=old[x]}=={k,j}
assert s['frontier_r178_native_meadow_understory.gd']==old['frontier_r178_native_meadow_understory.gd']
assert s['frontier_r219_native_horse_detail.gd']==old['frontier_r219_native_horse_detail.gd']
for filename,array in [('r283-forward.patch',fw),('r283-inverse.patch',iv)]: (D/filename).write_text(''.join(array))
for x,src in [(k,T/k),(j,C/c['candidate_file'])]:
 for filename,pre,post in [('r283-forward.patch',P/x,src),('r283-inverse.patch',src,P/x)]:
  # Direct exact component patch replay checked above. Extract generated hunk for this file; do not create clone.
  patch=(D/filename).read_text(); section=patch.split('--- a/rebuild/'+x+'\n',1)[1].split('--- a/rebuild/',1)[0]
  payload=('--- a/rebuild/'+x+'\n'+section).encode()
  assert subprocess.check_output(['patch','--silent','-o','-',str(pre)],input=payload)==post.read_bytes()
for filename,x in [('expected-source-files.json',s),('expected-import-files.json',i),('expected-pre-import-full-files.json',f)]:dump(D/filename,x)
pins={str(p.relative_to(W)):sha(p) for p in [A/'actual-import-receipt.json',A/'source-receipt.json',H/'source-receipt.json',B/'source-receipt.json',B/'actual-isolated-observer/receipt.json',T/'source-receipt.json',C/'receipt.json']}
r={'schema':'vc-r283-r276-towers-placement-source-only/1','base':str(P),'base_actual_import_receipt_sha256':sha(A/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(A/'source-receipt.json'),'base_full_files_sha256':a['full_files_sha256'],'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'source_component_receipt_pins':pins,'changed_source':changes,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_source_count':len(s),'expected_import_count':len(i),'expected_full_count':len(f),'forward_patch_sha256':sha(D/'r283-forward.patch'),'inverse_patch_sha256':sha(D/'r283-inverse.patch'),'new_source_assets':0,'new_source_sidecars':[],'new_imports':[],'new_raw_bytes':0,'actual_r279_isolated_native_round_tower_proof':True,'r279_actual_raster':False,'r279_actor_occlusion_positive_witness':proof['actor_occlusion_hide_witness'],'r281_source_only':True,'combined_actual_import':False,'combined_actual_runtime':False,'combined_actual_raster':False,'public':False,'scope':'R276 exact sole R78 opt-in round tower source, plus sole R51 guarded actual rejected construction explanation. Preserve horse, R178 Web repair, other source/imports. No barracks R280/R282, six-lane or new gameplay authority. Source-only.'}
dump(D/'source-receipt.json',r)
print('R283_SOURCE_ONLY',sha(D/'source-receipt.json'),len(s),len(i),len(f),changes)
