#!/usr/bin/env python3
"""Exact reviewed source overlay; shared path edits merged only after explicit late lane review."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,difflib,shutil,re
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r314-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,x):
 need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
a=read(B/'actual-import-receipt.json','4e9227d2303defff5f70097aa52344d190bdbcd032ab01a55436449eb271d8a2');b=read(B/'source-receipt.json','cffc78a3b72d3d3075cc14d28d70bc096c0b241feafa801ad0624ca7f2557e29');prior_dir=W/'vc-r314-integrated-six-paid-atlas-prep';prev=read(prior_dir/'source-receipt.json','628afc28b488db42da49d3e6b0380bb73075fcd720754d26a1ac5ce8c5f84c3d')
need(a['actual_import_exit']==0 and a['source_receipt_sha256']==sha(B/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==a['candidate_overlay_receipt_sha256']==sha(prior_dir/'source-receipt.json') and not a['changed_imports'] and a['shared_mutable_inode_count']==0,'exact R314 base closure')
s=read(B/'actual-source-files.json',a['source_files_sha256']);i=read(B/'actual-import-files.json',a['import_files_sha256']);f=read(B/'actual-full-files.json',a['full_files_sha256'])
need(len(s)==2636 and len(i)==806 and len(f)==3532 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact prior ledgers')
need(s==read(prior_dir/'expected-source-files.json',prev['expected_source_files_sha256']) and not a['new_source_sidecars'] and i==read(prior_dir/'expected-import-files.json',prev['expected_import_files_sha256']),'actual prior had no new sidecars')
T=W/'vc-r316-title-hk-glyph-spacing-prep';U=W/'vc-r316-six-authentic-worker-wool-prep';C=W/'vc-r317-six-caps-active-scene-correction-prep'
t=read(T/'receipt.json','986c2e6d23d7e250ec76a336c2cf05e9b9afe4dc2630eb6de4d4f0ab3c740d67');u=read(U/'receipt.json','95e7346ed3e61e06dfcfd9fabc7c5057e2c8b55bab2e4d34f4cd46e75c84d483');c=read(C/'receipt.json','2c037ab1e615eea61fda50394a56ab109c83d0c8881f101163c9a9db3eaa6ddd')
need(t['base_actual_import_receipt_sha256']==c['base_import_sha256']==sha(B/'actual-import-receipt.json') and u['base']=='R314 actual import '+sha(B/'actual-import-receipt.json'),'exact same R314 base')
need(not any(t[k] for k in ['actual_import','actual_parser','actual_runtime','actual_browser','actual_raster','actual_push']) and u['status']==c['status']=='source_only_no_runtime' and c['forward_reverse_patch_exact'] and u['forward_inverse_patch_exact'],'source-only reviewed lanes')
def patch_parts(raw):
 blocks=[];current=[]
 for line in raw.splitlines(keepends=True):
  if line.startswith(b'--- ') and current:blocks.append(b''.join(current));current=[]
  current.append(line)
 blocks.append(b''.join(current));need(b''.join(blocks)==raw,'exact patch partition')
 out={}
 for block in blocks:
  k=block.splitlines()[1].decode().removeprefix('+++ b/');need(k not in out,'duplicate patch path '+k);out[k]=block
 return out
def patch_exact(k,base,patch,expect,reverse=False):
 # use detached exact old/new bytes, zero fuzz AND no offset; /dev/null add
 # is evaluated using explicit target path and empty bytes.
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/'input';q=Path(td)/'delta';p.write_bytes(base);q.write_bytes(patch)
  x=subprocess.run(['patch','--batch','--fuzz=0','--verbose']+(['-R'] if reverse else [])+['-o','-','-i',str(q),str(p)],capture_output=True)
  need(x.returncode==0 and x.stdout==expect and re.search(rb'\b(?:offset|with fuzz)\b',x.stderr) is None,'exact forward/inverse patch '+k+' '+x.stderr.decode(errors='replace'))
changes={};lanes={}
def add(k,p,patch,before,after,lane):
 need(s.get(k)==before and (sha(P/k)==before if before is not None else not (P/k).exists()) and sha(p)==after,'exact source bytes '+k)
 cand=p.read_bytes();base=(P/k).read_bytes() if before is not None else b''
 if patch is not None:patch_exact(k,base,patch,cand);patch_exact(k,cand,patch,base,True)
 else:need(before is None and k.startswith('ui/fonts/') and k.endswith(('.otf','.md')),'only exact new original font or OFL notice')
 entries=lanes.setdefault(k,[]);need(not any(x['lane']==lane for x in entries),'duplicate lane '+k)
 entries.append({'path':p,'candidate':cand,'before':before,'after':after,'patch':patch,'lane':lane})
for k,v in t['exact_source_changes'].items():
 z=T/(k+'.patch');p=T/'project'/k
 if v['before'] is not None:need(sha(z)==v['patch_sha256'],'title font/layout patch '+k)
 add(k,p,z.read_bytes() if v['before'] is not None else None,v['before'],v['after'],'R316 title genuine HK glyphs and measured layout')
coverage=read(T/'font-coverage.json',t['font_coverage_sha256'])
need(all(v['all_required_covered'] and v['exact_original_outline_and_advance_per_glyph_verified'] and s[v['base_file']]==sha(P/v['base_file'])==v['base_sha256'] for v in coverage['fonts']) and s[coverage['existing_license_file']]==sha(P/coverage['existing_license_file'])==coverage['existing_license_sha256'],'exact original primary font and OFL')
um=json.loads((U/'manifest.json').read_text());raw=(U/'r316.patch').read_bytes();need(h(raw)==u['patch_sha256'],'exact original worker patch')
parts=patch_parts(raw);need(set(parts)==set(um)=={'frontier_r46_parallel_fronts_view.gd','frontier_r316_six_worker_wool.gd'},'worker exact source paths')
need(read(U/'candidate-source-files.json',u['complete_candidate_source_ledger_sha256'])==s|{k:v['candidate_sha256'] for k,v in um.items()} and read(U/'candidate-full-files.json',u['complete_candidate_full_ledger_sha256'])==f|{k:v['candidate_sha256'] for k,v in um.items()},'exact standalone worker ledgers')
for k,v in um.items():add(k,U/'project'/k,parts[k],v['base_sha256'],v['candidate_sha256'],'R316 genuine worker body and original 2K wool')
for v in u['authentic_original_2k_images']:need(s[v['path']]==sha(P/v['path'])==v['sha256'] and v['decoded_pixels']==[2048,2048],'exact original worker wool '+v['path'])
cm=json.loads((C/'manifest.json').read_text());raw=(C/'r317.patch').read_bytes();need(h(raw)==c['candidate_source_patch_sha256'],'exact cap correction patch')
parts=patch_parts(raw);need(set(parts)==set(cm)=={'frontier_r306_six_fort_caps.gd'},'exact cap source path')
need(read(C/'candidate-source-files.json',c['candidate_source_ledger_sha256'])==s|{k:v['candidate_sha256'] for k,v in cm.items()} and read(C/'candidate-full-files.json',c['candidate_full_ledger_sha256'])==f|{k:v['candidate_sha256'] for k,v in cm.items()},'exact standalone cap ledgers')
for k,v in cm.items():add(k,C/'project'/k,parts[k],v['base_sha256'],v['candidate_sha256'],'R317 actual active curtain donor cap correction')
for k,v in c['actual_raw_source_sha256'].items():need(s[k]==sha(P/k)==v,'exact unmodified cap donor '+k)
need(c['actual_original_native_deck_aperture_query_fog_and_actor_ray_guard_source_preserved'],'cap query/actor guard')
# Late placement lane must have explicit exact pin + paths and scope review.
late=D/'placement-pin.json'
if not late.is_file():
 print('R320_PRELIMINARY_SOURCE_ONLY',sorted(lanes),'await exact reviewed placement lane; no final receipt or actual materialization')
 raise SystemExit(0)
z=json.loads(late.read_text());need(z['reviewed_source_only'] and z['same_base_import_sha256']==sha(B/'actual-import-receipt.json'),'explicit reviewed late lane')
Q=W/z['directory'];q=read(Q/z['receipt_name'],z['receipt_sha256'])
for k,v in z['paths'].items():
 p=Q/v['source_path'];patch=Q/v['patch_path'];need(sha(patch)==v['patch_sha256'],'exact reviewed late patch')
 add(k,p,patch.read_bytes(),v['before'],v['after'],'late exact placement preview and failure context')
 inv=Q/v['inverse_path'];need(sha(inv)==v['inverse_sha256'],'exact reviewed explicit late inverse');patch_exact(k,p.read_bytes(),inv.read_bytes(),(P/k).read_bytes())
# Resolve only explicitly reviewed same-path lanes. Edits use original
# base coordinates, rejecting overlapping replacement/insertion boundaries.
def intervals(base,candidate):
 a=base.splitlines(keepends=True);b=candidate.splitlines(keepends=True)
 sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
 return [(x,y,b[u:v]) for op,x,y,u,v in sm.get_opcodes() if op!='equal']
def intersects(x,y):
 a,b,_=x;c,d,_=y
 return max(a,c)<min(b,d) or a==b and c<=a<=d or c==d and a<=c<=b
merge={}
for k,entries in sorted(lanes.items()):
 if len(entries)==1:
  v=entries[0];p=v['path'];cand=v['candidate'];patch=v['patch'];lane=v['lane']
 else:
  need(k in z['explicit_shared_paths'] and all(v['before']==s[k] for v in entries),'only explicit reviewed shared source '+k)
  base=(P/k).read_bytes();edits=[]
  for v in entries:
   e=intervals(base,v['candidate'])
   need(not any(intersects(x,y) for x in e for y in edits),'overlapping semantic/source hunks '+k)
   edits.extend(e)
  b=base.splitlines(keepends=True)
  for x,y,new in sorted(edits,key=lambda r:r[0],reverse=True):b[x:y]=new
  cand=b''.join(b);p=D/'merged'/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(cand)
  patch=''.join(difflib.unified_diff(base.decode().splitlines(keepends=True),cand.decode().splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k)).encode()
  patch_exact(k,base,patch,cand);patch_exact(k,cand,patch,base,True)
  lane=' + '.join(v['lane'] for v in entries)
  for v in entries:
   other=''.join(difflib.unified_diff(v['candidate'].decode().splitlines(keepends=True),cand.decode().splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k)).encode();patch_exact(k,v['candidate'],other,cand);patch_exact(k,cand,other,v['candidate'],True)
  merge[k]={'each_base_candidate_sha256':{v['lane']:v['after'] for v in entries},'actual_nonoverlapping_base_relative_edit_count':len(edits),'merged_sha256':h(cand),'exact_forward_inverse':True,'each_source_lane_to_merged_and_reverse_verified':True}
 row={'before':entries[0]['before'],'after':h(cand),'bytes':len(cand),'from':str(p.relative_to(W)),'lane':lane}
 if patch is not None:
  path=D/(k.replace('/','_')+'.patch');path.write_bytes(patch);row.update({'patch':str(path.relative_to(W)),'patch_sha256':sha(path),'exact_forward_inverse':True})
 else:row.update({'patch':None,'exact_new_original_bytes':True})
 changes[k]=row
need(set(merge)==set(z['explicit_shared_paths']),'exact declared overlap review')
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()};need(set(k for k in target if s.get(k)!=target[k])==set(changes),'closed reviewed delta')
new=[k for k,v in changes.items() if v['before'] is None];new_gd=[k for k in new if k.endswith('.gd')];font_paths=[k for k in new if k.endswith('.otf')]
need(len(font_paths)==2 and len(new_gd)==1 and all(k.startswith('ui/fonts/') for k in font_paths),'two genuine fonts and one worker helper only')
rawn={k:{'sha256':changes[k]['after'],'bytes':changes[k]['bytes']} for k in font_paths}
fontlayout={}
for k in font_paths:
 stem=f'.godot/imported/{Path(k).name}-{hashlib.md5(("res://"+k).encode()).hexdigest()}'
 fontlayout[k]={'fontdata':stem+'.fontdata','md5':stem+'.md5'}
sidecars=[k+'.uid' for k in new_gd]+[k+'.import' for k in font_paths];imports=sorted(v for row in fontlayout.values() for v in row.values())
need(all(k not in s for k in sidecars) and all(k not in i for k in imports),'actual new source/import paths only')
for name,o in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(name+'.json'),o)
critical={k:s[k] for k in set(prev['unchanged_critical_source_pins'])|set(prev['changed_source']) if k not in changes}
for k in ('frontier_team_view.gd','frontier_team_match.gd','frontier_r121_native_match_router.gd','frontier_r118_spacing_records_title.gd','candidate-layout-balanced-r218.json','ui/fonts/field_hk.otf','ui/fonts/field_display_hk.otf','ui/fonts/NOTO-LICENSE.txt','ui/fonts/ROYAL-FONT-CREDITS.md'):
 need(k not in changes,'critical exact untouched '+k);critical[k]=s[k]
need(all(s[k]==target[k]==v and sha(P/k)==v for k,v in critical.items()),'critical pin')
pins={str(p.relative_to(W)):sha(p) for p in [T/'receipt.json',U/'receipt.json',C/'receipt.json',Q/z['receipt_name']]}
o={'schema':'vc-r320-r314-reviewed-six-hk-worker-cap-placement-source-only/1','final_sealed':True,'source_only':True,'public':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'base':str(P),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'changed_source':changes,'explicit_shared_source_merge':merge,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+len(sidecars),'expected_import_count':len(i)+len(imports),'expected_full_count':len(full)+len(sidecars)+len(imports),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':new,'new_immutable_raw':rawn,'new_source_sidecars':sidecars,'new_imports':imports,'expected_font_import_layout':fontlayout,'expected_new_uid_cache_paths':['res://'+k for k in new_gd+font_paths],'required_direct_parser_checks':sorted({k for k in changes if k.endswith('.gd')}|{'frontier_r46_parallel_fronts_view.gd','frontier_r51_spacing_view.gd','frontier_r121_native_match_router.gd','frontier_v9_pocket_console_restore_base.gd'}),'shader_source_requires_actual_import_and_raster':[],'unchanged_critical_source_pins':critical,'exact_r218_raw_manifest':prev['exact_r218_raw_manifest'],'default_native_admitted':prev['default_native_admitted'],'default_private_web_admitted':prev['default_private_web_admitted'],'six_web_only_argument':prev['six_web_only_argument'],'r291_exact_source_dispatch_block_retained':True,'native_camera_mount_call_retained':True,'prior_806_imports_exact_expected':True,'semantic_compatibility':z['semantic_review']+' Title-local font derivatives only add genuine missing Noto HK glyphs, measured line slots, exact OFL credits; preserve shared locale and actual route/Start/save. Real worker body uses bounded three existing actors and authenticated original 2K maps (not full-HD). Actual active curtain donor fixes missing cap mesh; query envelope/fog/actor guard unchanged. Runtime and imported font resources not yet proven.'}
dump(D/'source-receipt.json',o);print('R320_SOURCE_ONLY',sha(D/'source-receipt.json'),sorted(changes),len(target),len(i),len(full),'expected post',o['expected_source_count'],o['expected_import_count'],o['expected_full_count'])
