#!/usr/bin/env python3
"""Strict source-only successor integration from actual R346 and exact R351 virtual parent."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re,difflib,sys
from materialize import scan,uid_rows
from merge_exact import merge
D=Path(__file__).resolve().parent; W=D.parent; B=W/'vc-r346-integrated-private-source'; P=B/'project'
U=W/'vc-r351-integrated-ore-masonry-observer-prep'; G=W/'vc-r351-native-assault-frontage-prep'
def need(v,label):
 if not v:raise ValueError('HOLD '+label)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:need(sha(p)==h,'exact pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def rel(p):return str(p.relative_to(W))
def diff_file(k,old,new):
 return ''.join(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),'a/'+k if old else '/dev/null','b/'+k)).encode()
def replay(patch,old,new):
 need(set(old)==set(new),'exact patch path set')
 with tempfile.TemporaryDirectory(dir=D) as td:
  root=Path(td)
  for k,data in old.items():
   if data is not None:
    (root/k).parent.mkdir(parents=True,exist_ok=True);(root/k).write_bytes(data)
  for rev in (False,True):
   z=subprocess.run(['patch','--batch','--fuzz=0','-p1']+(['-R'] if rev else ['--forward'])+['-i',str(patch)],cwd=root,capture_output=True)
   need(z.returncode==0 and not re.search(rb'\b(?:offset|with fuzz)\b',z.stdout+z.stderr),'exact patch replay '+str(patch)+' '+str(z.stdout)+str(z.stderr))
   for k,want in (old if rev else new).items():
    q=root/k
    need(q.exists()==(want is not None) and (want is None or q.read_bytes()==want),'full patch replay bytes '+k)
u=read(U/'source-receipt.json','cfd74158a5d749da02e2b64506071dcda7186354f17eef7d0da0d0c4837e0425')
b=read(B/'actual-import-receipt.json','7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415')
g=read(G/'source-receipt.json','b4439b9ba90a3bf471bb6ec1cc096fdb41b37bb441b25e864801689de601aa1e')
need(u['final_sealed'] and u['source_only'] and not u['actual_runtime'] and not u['actual_materialization'] and g['state']=='SOURCE_ONLY' and not g['actual_parse'] and not g['actual_runtime'] and not g['new_uid'] and g['actual_base_import']==u['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and g['exact_r349_source_receipt_sha256']=='5979e7a528fc3affbf050f874ccc73e25a67d30ba13795293f549972e60661d3','exact common actual R346 and source-only R349→R351')
s=read(B/'actual-source-files.json',u['base_source_files_sha256']);f=read(B/'actual-full-files.json',u['base_full_files_sha256']);i=read(B/'actual-import-files.json',u['base_import_files_sha256']);um=read(B/'actual-uid-path-map-files.json',u['exact_unchanged_uid_semantic_map_sha256'])
need(scan(P)==f and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==u['exact_base_uid_cache_sha256'] and len(um)==1198,'complete immutable original actual R346 rehash and exact UID')
us=read(U/'expected-source-files.json',u['expected_source_files_sha256']);uf=read(U/'expected-pre-import-full-files.json',u['expected_pre_import_full_files_sha256']);ui=read(U/'expected-import-files.json',u['expected_import_files_sha256'])
changes=dict(u['changed_source']); require=dict(u['unchanged_critical_source_pins']); reviewed=dict(u['reviewed_changed_old_critical_pins']); pins=dict(u['source_component_receipt_pins'])
need(len(changes)==10 and us==s|{k:v['after'] for k,v in changes.items()} and uf==f|{k:v['after'] for k,v in changes.items()} and ui==i,'closed exact virtual R351 successor')
for k,x in changes.items():
 need(s.get(k)==x['before'] and (sha(P/k) if (P/k).exists() else None)==x['before'] and sha(W/x['from'])==x['after'] and sha(W/x['patch'])==x['patch_sha256'] and x['exact_forward_inverse'],'prior exact path '+k)
for k,h in pins.items():need(sha(W/k)==h,'prior audited pins '+k)
def original(k):return (P/k).read_bytes() if (P/k).exists() else None
def current(k):return (W/changes[k]['from']).read_bytes() if k in changes else original(k)
def add(k,src,lane):
 old=original(k);data=src.read_bytes();before=s.get(k);after=sha(src)
 need((hashlib.sha256(old).hexdigest() if old is not None else None)==before,'actual immutable old '+k)
 p=D/(k+'.patch');p.write_bytes(diff_file(k,old or b'',data));replay(p,{k:old},{k:data})
 changes[k]={'before':before,'after':after,'from':rel(src),'bytes':len(data),'patch':rel(p),'patch_sha256':sha(p),'exact_forward_inverse':True,'lane':lane}
 if k in require:need(require.pop(k)==before,'reviewed changed original critical '+k);reviewed[k]=before
# R351 assault was authored against R349 exact virtual source. The R351
# ore/observer integration does not touch these paths. Reapply exact delta
# against that virtual prior and preserve complete R349 Stop source.
gp=G/'r351-assault-frontage.patch';need(sha(gp)==g['patch_sha256'] and set(g['files'])=={'frontier_team_match.gd','frontier_team_view.gd'},'exact sealed assault scope')
go={};gn={}
for k,r in g['files'].items():
 go[k]=current(k);gn[k]=(G/k).read_bytes()
 need(hashlib.sha256(go[k]).hexdigest()==us[k]==r['before'] and sha(G/k)==r['after'] and len(gn[k])==r['bytes'],'exact sequential virtual parent '+k)
replay(gp,go,gn)
for k in g['files']:add(k,G/k,'R348 military Stop preserved exactly, then R351 native two/six group assault frontage')
# Second independent visual lane may have a shared R142 source path. Its
# spec is pinned separately when the original keep-art agent seals it.
cfg=read(D/'visual-lane.json'); q=W/cfg['receipt']; vr=read(q,cfg['receipt_sha256'])
need(cfg['source_only'] and vr['source_only'] and not vr['actual_runtime'] and not vr['actual_import'] and not vr['actual_render_or_screenshot'] and not vr['actual_full_keep_2k'] and not vr['changes_affect_native_geometry_or_rules'] and cfg['base_actual_import_sha256']==vr['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json'),'visual reviewed source-only exact R346')
need(set(cfg['files'])==set(vr['new_source_files'])|{'frontier_r142_six_detailed_keep.gd'} and all(cfg['files'][k]['after']==h for k,h in vr['new_source_files'].items()),'exact reviewed keep helper and shader source')
need(cfg['original_source_assets']=={x['path']:x['sha256'] for x in vr['candidate_exact_current_R346_packed_raw_maps'].values()},'exact reviewed original/derivative map scope')
for k,h in cfg['old_donor_imports'].items():need(i[k]==sha(P/k)==h,'actual old donor import byte pin '+k)
for k,h in cfg['original_source_assets'].items():
 need(s[k]==sha(P/k)==h,'visual genuine existing native source asset '+k);require[k]=h
for k in cfg['known_optional_originals_absent']:need(k not in s and not (P/k).exists(),'optional source absent, do not claim original '+k)
vp=W/cfg['patch'];need(sha(vp)==cfg['patch_sha256'],'visual sealed patch')
vo={};vn={};merge_proofs={}
for k,r in cfg['files'].items():
 src=W/r['source'];data=src.read_bytes();prev=original(k)
 need((hashlib.sha256(prev).hexdigest() if prev is not None else None)==s.get(k)==r['before'] and sha(src)==r['after'],'visual exact immutable base '+k)
 vo[k]=prev;vn[k]=data
replay(vp,vo,vn)
for k,r in cfg['files'].items():
 src=W/r['source']
 if k in changes:
  prev=original(k);cur=current(k)
  need(prev is not None,'independent new path collision '+k)
  allowed=[((139,139),(137,139))] if k=='frontier_r142_six_detailed_keep.gd' else []
  result,proof=merge(prev,cur,vn[k],allowed);m=D/k;m.write_bytes(result);src=m
  if allowed:
   p=W/cfg['separate_r349_keep_patch'];need(sha(p)==cfg['separate_r349_keep_patch_sha256']==vr['source_changes']['R349']['patch_sha256'] and sha(m)==cfg['expected_merged_r142_sha256']==vr['source_changes']['R349']['after'],'independent agent exact merged R349 SHA agrees')
   replay(p,{k:cur},{k:result})
   proof['independent_exact_R349_forward_inverse']=True
  if allowed:
   merged=result.decode();guard='if not current_visible_detail(v):r351_materials.restore();r306_caps.hide();_r296_restore_court();_r296_restore_dressed();return false\n\tif not r347_edge_attempted:_r347_early_court(v)'
   need(guard in merged,'explicit boundary order: both visual restore and visibility guard precede early apron admission')
  merge_proofs[k]=proof
 add(k,src,'R351 keep original visual lane merged with preserved R349 natural apron where applicable')
target=s|{k:x['after'] for k,x in changes.items()};full=f|{k:x['after'] for k,x in changes.items()}
new=sorted(set(target)-set(s));sidecars=[k+'.uid' for k in new if k.endswith(('.gd','.gdshader'))]
need(all(k.endswith(('.gd','.gdshader')) for k in new) and len(new)==len(sidecars) and all(target[k]==v for k,v in require.items()) and set(require).isdisjoint(changes),'only new script/shader with actual UID, no asset binary/sidecar fabricated')
for n,v in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),v)
for p in [U/'source-receipt.json',G/'source-receipt.json',q,D/'compose.py',D/'materialize.py',D/'merge_exact.py',D/'visual-lane.json']:pins[rel(p)]=sha(p)
checks=set(u['required_direct_parser_checks'])|{k for k in changes if k.endswith('.gd')}
shader_pins=dict(u['shader_export_exact_source_pins'])
for k in new:
 if k.endswith('.gdshader'):shader_pins[k]=target[k]
for shader in cfg['new_shader_locks']:
 need(shader in shader_pins and shader_pins[shader]==target[shader],'exact new shader export pin '+shader)
 for helper in cfg['new_shader_locks'][shader]:need(target[shader] in (W/changes[helper]['from']).read_text(),'exact shader lock embedded in '+helper)
v=dict(u);v.update({'schema':'vc-r352-r346-reviewed-product-source-only/1','changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+len(sidecars),'expected_full_count':len(full)+len(sidecars),'expected_new_uid_cache_paths':['res://'+k for k in new],'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'new_source_paths':new,'new_source_sidecars':sidecars,'required_direct_parser_checks':sorted(checks),'unchanged_critical_source_pins':require,'reviewed_changed_old_critical_pins':reviewed,'actual_new_uid_raw_bytes_not_known':True,'visual_three_way_exact_merge_proof':merge_proofs,'shader_export_exact_source_pins':shader_pins,'original_keep_asset_exact_rehash':cfg['original_source_assets'],'optional_original_keep_assets_absent':cfg['known_optional_originals_absent'],'semantic_compatibility':u['semantic_compatibility']+' R351 two/six pure military structure assault frontage uses exact prior R349 Stop and native accepted path as fallback, no damage/paid economy changes. Original keep detail distinct visual material source-only lane. No actual parser, import, export, runtime, raster or phone claim.'})
dump(D/'source-receipt.json',v)
print('R352_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),'expected post',v['expected_source_count'],v['expected_full_count'],len(checks))
