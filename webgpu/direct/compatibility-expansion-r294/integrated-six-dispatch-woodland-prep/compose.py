#!/usr/bin/env python3
"""Tiny detached source-only overlay. No materialization, import, export or runtime."""
from pathlib import Path
import hashlib,json,difflib,subprocess,sys,re,tempfile,itertools
D=Path(__file__).resolve().parent; W=D.parent; B=W/'vc-r287-integrated-private-source'; P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,x):
 need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
a=read(B/'actual-import-receipt.json','493754de22ba150e0be75f7488c9f5363e7eaaf5ead0afa8aafa356fab1846e6')
b=read(B/'source-receipt.json','dd4046d240937685021220f7c3a57791dfb45aef92393a8b02f494f4b7d36e74')
r287=read(W/'vc-r287-integrated-crown-six-routing-prep/source-receipt.json','e12f2984fe8d969639f2a69b5c2a457658cc70646e63dd4d19861de83d848dd9')
need(a['actual_import_exit']==0 and a['source_receipt_sha256']==sha(B/'source-receipt.json') and a['candidate_overlay_receipt_sha256']==b['candidate_overlay_receipt_sha256']==sha(W/'vc-r287-integrated-crown-six-routing-prep/source-receipt.json') and a['changed_imports']=={} and a['shared_mutable_inode_count']==0,'exact actual prior R287 closure')
source=read(B/'actual-source-files.json',a['source_files_sha256']); imports=read(B/'actual-import-files.json',a['import_files_sha256']); full=read(B/'actual-full-files.json',a['full_files_sha256'])
need(len(source)==2626 and len(imports)==806 and len(full)==3522 and source=={k:v for k,v in full.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in full.items() if k.startswith('.godot/imported/')},'exact prior full/source/import ledgers')
need(source==read(W/'vc-r287-integrated-crown-six-routing-prep/expected-source-files.json',r287['expected_source_files_sha256']) and imports==read(W/'vc-r287-integrated-crown-six-routing-prep/expected-import-files.json',r287['expected_import_files_sha256']),'actual R287 exact expected source/imports')
view='frontier_r46_parallel_fronts_view.gd'; helper='frontier_r293_six_woodland.gd'
A=W/'vc-r291-six-native-dispatch-receipt-prep'; C=W/'vc-r293-six-authored-woodland-prep'
r291=read(A/'receipt.json','2edbe6b156b20a0b48c4dad23af332df435d50928e5002f346179b5162b15751')
r293=read(C/'receipt.json','a5c12505f487fbe93687c949b84867144e584ebd9040f2f06c075989bedeadc1')
need(r291['actual_r287_import_receipt_sha256']==r293['base_actual_r287_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and r291['exact_forward_inverse'] and r293['exact_forward_inverse'] and r291['all_routes_original_super_call_exactly_once_per_event'] and r291['original_handler_unchanged'] and not any(r291[k] for k in ['actual_import','actual_runtime','actual_export','actual_public']) and not any(r293[k] for k in ['actual_import','actual_runtime','actual_raster','actual_web_export']),'exact reviewed dispatch and woodland private source lanes')
need(read(C/'candidate-source-files.json',r293['candidate_source_ledger_sha256'])==source|{k:v['candidate_sha256'] for k,v in r293['source_files'].items()} and read(C/'candidate-full-files.json',r293['candidate_full_ledger_sha256'])==full|{k:v['candidate_sha256'] for k,v in r293['source_files'].items()},'exact standalone woodland source/full ledger')
need(set(r293['source_files'])=={view,helper} and source[view]==r291['base_sha256']==r293['source_files'][view]['base_sha256']==sha(P/view) and helper not in source,'exact shared view base, new woodland helper')
need(sha(A/'r291-forward.patch')==r291['forward_sha256'] and sha(A/'r291-inverse.patch')==r291['inverse_sha256'] and sha(C/'r293.patch')==r293['source_patch_sha256'],'exact separate lane patch pins')
def blocks(raw):
 rows=[];current=[]
 for line in raw.splitlines(keepends=True):
  if line.startswith(b'--- ') and current:rows.append(b''.join(current));current=[]
  current.append(line)
 rows.append(b''.join(current));need(b''.join(rows)==raw,'exact combined patch partition')
 out={}
 for q in rows:
  k=q.splitlines()[1].decode().removeprefix('+++ b/');need(k not in out,'duplicate patch path '+k);out[k]=q
 return out
def patch_bytes(base,patch,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  x=Path(td)/'source'; y=Path(td)/'patch';x.write_bytes(base);y.write_bytes(patch)
  cmd=['patch','--batch','--silent','--fuzz=0']+(['-R'] if reverse else [])+['-o','-','-i',str(y),str(x)]
  return subprocess.check_output(cmd)
def ranges(patch):
 out=[]
 for line in patch.decode().splitlines():
  m=re.match(r'^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@',line)
  if m:
   n=int(m[1]);c=int(m[2] or 1);out.append((n,n+c-1))
 return out
def unchanged_overlap(a,b):
 return not any(max(x[0],y[0])<=min(x[1],y[1]) for x in ranges(a) for y in ranges(b))
def each(path,base,cand,patch,expected_before,expected_after):
 need((h(base) if expected_before is not None else None)==expected_before and h(cand)==expected_after,'exact lane bytes '+path)
 need(patch_bytes(base,patch)==cand and patch_bytes(cand,patch,True)==base,'exact zero-fuzz forward/inverse '+path)
q291=(A/'r291-forward.patch').read_bytes(); i291=(A/'r291-inverse.patch').read_bytes(); q293=blocks((C/'r293.patch').read_bytes())
need(set(q293)=={view,helper},'two exact woodland patch partitions')
base=(P/view).read_bytes(); d291=(A/view).read_bytes(); d293=(C/'project'/view).read_bytes(); wood=(C/'project'/helper).read_bytes()
each(view,base,d291,q291,r291['base_sha256'],r291['candidate_sha256']);need(patch_bytes(d291,i291)==base,'explicit R291 inverse exact')
each(view,base,d293,q293[view],r293['source_files'][view]['base_sha256'],r293['source_files'][view]['candidate_sha256'])
each(helper,b'',wood,q293[helper],None,r293['source_files'][helper]['candidate_sha256'])
need(unchanged_overlap(q291,q293[view]),'base hunk overlap R291 and R293')
merged=patch_bytes(d291,q293[view]);need(merged==patch_bytes(d293,q291),'both application orders commute, exact bytes')
need(patch_bytes(patch_bytes(merged,q293[view],True),q291,True)==base and patch_bytes(patch_bytes(merged,q291,True),q293[view],True)==base,'both sequential inverse reverse orders recover exact base')
need(merged.count(b'func _unhandled_input(event:InputEvent):')==1 and merged.count(b'func _process(delta:float):')==1 and merged.count(b'r293_woodland.refresh(self)')==1 and merged.count(b'r293_woodland.reset()')==2,'single disjoint observer and lifecycle hooks')
# Source-only review: R291 dispatch observer is inserted after current aim publication;
# R293 has lifecycle calls before aim readiness, in reset and report, no touch handler.
# Both can coexist yet actual frame cost and input delivery remain unverified.
pins={str((A/'receipt.json').relative_to(W)):sha(A/'receipt.json'),str((C/'receipt.json').relative_to(W)):sha(C/'receipt.json')}
review={'schema':'vc-r294-exact-disjoint-source-merge/1','base_view_sha256':h(base),'r291_receipt_sha256':sha(A/'receipt.json'),'r293_final_receipt_sha256':sha(C/'receipt.json'),'r291_view_sha256':h(d291),'r293_view_sha256':h(d293),'original_r291_patch_ranges':ranges(q291),'original_r293_patch_ranges':ranges(q293[view]),'r291_r293_full_hunk_ranges_disjoint':True,'both_forward_orders_identical':True,'both_reverse_inverses_exact_base':True,'semantic_review':'R291 inserts native unhandled-input diagnostic after current aim; R293 inserts preload, post-super process refresh, reset and native readback. No duplicate handler/lifecycle symbol, no input injection, no geometry authority changes; shared frame cost unknown.','actual_runtime':False,'actual_raster':False,'private':True}
rows={view:merged,helper:wood};lane_paths={view:['r291-native-dispatch','r293-authored-woodland'],helper:['r293-authored-woodland']}
for x in r293['actual_source_asset_decodes']:need(source[x['path']]==sha(P/x['path'])==x['asset_sha256'],'original woodland asset bytes '+x['path'])
# Additional optional castle lane: explicit separate reviewed receipt supplied by parent.
# May touch shared view only when complete original hunk context is disjoint and all
# orders/inverses reproduce exact bytes, never silently resolve conflicts.
if len(sys.argv)>1:
 need(len(sys.argv)==3 and sys.argv[1]=='--seal-castle','usage compose.py [--seal-castle EXACT_REVIEWED_RECEIPT_SHA]')
 castle=W/'vc-r296-six-masonry-forecourt-prep';p=castle/'receipt.json';rc=read(p,sys.argv[2])
 need(not rc.get('actual_import',False) and not rc.get('actual_runtime',False) and not rc.get('actual_raster',False) and rc.get('base_actual_r287_import_receipt_sha256',rc.get('base_r287_import_receipt_sha256',rc.get('base_actual_import_receipt_sha256')))==sha(B/'actual-import-receipt.json'),'castle exact private R287 source lane')
 manifest=read(castle/'manifest.json',rc.get('manifest_sha256',sha(castle/'manifest.json')));need(manifest==rc['source_paths'],'exact final castle receipt path map')
 need(read(castle/'candidate-source-files.json',rc['candidate_source_ledger_sha256'])==source|{k:v['candidate_sha256'] for k,v in manifest.items()} and read(castle/'candidate-full-files.json',rc['candidate_full_ledger_sha256'])==full|{k:v['candidate_sha256'] for k,v in manifest.items()},'exact standalone castle source/full ledger')
 for asset in rc['actual_original_assets']:need(source[asset['path']]==sha(P/asset['path'])==asset['sha256'],'original castle asset bytes '+asset['path'])
 need(rc['exact_forward_inverse'] and rc['separate_r293_view_hooks_patch_apply'] and not rc['actual_web_export'] and not rc['actual_push'],'exact reviewed castle source-only scope')
 praw=(castle/'r296.patch').read_bytes()
 need(h(praw)==rc.get('source_patch_sha256',rc.get('patch_sha256')),'castle patch pin')
 cp=blocks(praw);need(set(manifest)==set(cp)=={view,'frontier_r142_six_detailed_keep.gd','frontier_r296_six_forecourt.gdshader'},'explicit distinct castle paths')
 for k,z in manifest.items():
  t=(P/k).read_bytes() if k in source else b'';c=(castle/'project'/k).read_bytes()
  need(source.get(k)==z['base_sha256'],'castle before ledger '+k)
  each(k,t,c,cp[k],z['base_sha256'],z['candidate_sha256'])
  if k==view:
   need(unchanged_overlap(cp[k],q291) and unchanged_overlap(cp[k],q293[k]),'castle hunk overlap, explicit reviewed merge required')
   result=patch_bytes(merged,cp[k])
   for order in itertools.permutations([q291,q293[k],cp[k]]):
    f=base
    for patch in order:f=patch_bytes(f,patch)
    need(f==result,'all six exact three-lane forward orders')
    for patch in reversed(order):f=patch_bytes(f,patch,True)
    need(f==base,'all six exact inverse reverse orders')
   rows[k]=result;lane_paths[k].append('r296-six-masonry-forecourt')
   review.update(castle_receipt_sha256=sha(p),castle_view_sha256=h(c),original_castle_patch_ranges=ranges(cp[k]),castle_disjoint_full_hunk_ranges=True,all_six_forward_orders_identical=True,all_six_inverse_reverse_exact_base=True)
  else:
   need(k not in rows,'castle overlap without explicit merge '+k);rows[k]=c;lane_paths[k]=['r296-six-masonry-forecourt']
 pins[str(p.relative_to(W))]=sha(p)
 review['semantic_review']+=' Castle adds separate refresh override after native super refresh; woodland refresh still executes after super process. Castle keep reset override and woodland reset are separately called; R296 independent r296_frame guard and R293 inherited forest_work_frame are not a shared upload budget: actual combined frame cost and behavior unverified.'
elif len(sys.argv)!=1:raise RuntimeError('unknown arguments')
review['merged_view_sha256']=h(rows[view]);dump(D/'merge-review.json',review)
changes={}
for k,t in rows.items():
 p=D/k;p.write_bytes(t);origin=(P/k).read_bytes() if k in source else b''
 patch=''.join(difflib.unified_diff(origin.decode().splitlines(keepends=True),t.decode().splitlines(keepends=True),fromfile='a/'+k if k in source else '/dev/null',tofile='b/'+k)).encode();q=D/(k+'.patch');q.write_bytes(patch)
 each(k,origin,t,patch,source.get(k),h(t))
 changes[k]={'before':source.get(k),'after':h(t),'bytes':len(t),'from':str(p.relative_to(W)),'patch':str(q.relative_to(W)),'patch_sha256':h(patch),'exact_forward_inverse':True,'lane':lane_paths[k]}
new=[k for k in changes if k not in source]; uid=[k+'.uid' for k in new]
need(all(k.endswith(('.gd','.gdshader')) for k in changes) and all(k not in source for k in uid),'only exact new code/UIDs, no raw assets')
target=source|{k:v['after'] for k,v in changes.items()};tf=full|{k:v['after'] for k,v in changes.items()}
need(len(target)==2626+len(new) and len(tf)==3522+len(new) and set(k for k in target if source.get(k)!=target[k])==set(changes),'closed exact new/change source set')
for name,obj in [('expected-source-files',target),('expected-import-files',imports),('expected-pre-import-full-files',tf)]:dump(D/(name+'.json'),obj)
critical=dict(r287['unchanged_critical_source_pins']);critical.update({k:source[k] for k in ['candidate-layout-balanced-r218.json','export_presets.cfg','frontier_r121_native_match_router.gd','frontier_r158_native_title_modes.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_r142_six_ground_atlas.gd','frontier_r142_six_ground.gdshader','frontier_r142_six_materials.gd','frontier_r46_parallel_fronts_ai.gd','frontier_r78_native_detailed_keep.gd']})
critical={k:v for k,v in critical.items() if k not in changes};need(all(source[k]==target[k]==v for k,v in critical.items()),'unchanged route/native critical ledgers')
checks=sorted({k for k in changes if k.endswith('.gd')}|{'frontier_r121_native_match_router.gd','frontier_r51_spacing_view.gd'})
r={'schema':'vc-r294-r287-reviewed-six-dispatch-woodland-source-only/1','actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'source_only':True,'public':False,'final_sealed':len(sys.argv)>1,'base':str(P),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'exact_merge_review_sha256':sha(D/'merge-review.json'),'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(tf),'expected_source_count':len(target)+len(uid),'expected_import_count':len(imports),'expected_full_count':len(tf)+len(uid),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':new,'new_immutable_raw':{},'new_source_sidecars':uid,'new_imports':[],'required_direct_parser_checks':checks,'shader_source_requires_actual_import_and_raster':sorted(k for k in changes if k.endswith('.gdshader')),'unchanged_critical_source_pins':critical,'exact_r218_raw_manifest':r287['exact_r218_raw_manifest'],'default_native_admitted':r287['default_native_admitted'],'default_private_web_admitted':r287['default_private_web_admitted'],'six_web_only_argument':r287['six_web_only_argument'],'scope':'R291 native dispatch receipt observer and final R293 authentic woodland source, optional explicitly sealed disjoint R296 six castle forecourt. No actual parser/import/runtime/raster/export. Existing exact source assets, 806 source imports and native authority preserved.'}
out=D/('source-receipt.json' if r['final_sealed'] else 'draft-source-receipt.json');dump(out,r);print('R294_SOURCE_ONLY',sha(out),sorted(changes),len(target),len(imports),len(tf),'postimport expected',r['expected_source_count'],r['expected_full_count'])
