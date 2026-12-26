"""Recover *metadata and archive only* from actual R3 official final export.
No Godot run, renderer, PCK editing, cache injection, or release."""
from pathlib import Path
import sys,json,hashlib,struct,zipfile,stat,re,io
S,R,O=map(Path,sys.argv[1:]);sys.path.insert(0,str(S));import strict_crossroads_pack as g
g.load_config()
assert g.H((S/'pack-contract.json').read_bytes())=='554426bf0871c334ba592298b575637ef71406352d1a19895522a68ad8171b17'
def same(p,h):assert g.H(p.read_bytes())==h,p
same(R/'failed-packs.zip','2ec9f0fb55ce4d3dbd138236cb5346a5169503ce69c5c0bc0afa91b9e9d2535d')
same(R/'logs.zip','6a27107d991ed3007128b3d67e79e97e7d6947a4d8584715bca14af5cc47e77b')
assert not O.exists()
# Extracted evidence must be the actual uploaded artifacts byte for byte.
for n in ['failed-packs.zip','logs.zip']:
 with zipfile.ZipFile(R/n) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  for k in z.namelist():assert not Path(k).is_absolute() and '..' not in Path(k).parts and (R/k).read_bytes()==z.read(k),k
assert (R/'reference-audit.exit').read_text().strip()=='1'
l=(R/'reference-audit.log').read_text();assert 'FileNotFoundError:' in l and 'actual-ridge-classifier-independent-admission.json' in l and 'strict_crossroads_shell.py' in l and 'final_site' in l
exit_files=list(R.rglob('*.exit'));assert len(exit_files)>280
for x in exit_files:
 if x.name!='reference-audit.exit':assert x.read_text().strip()=='0',x
uid=json.loads((R/'uid-roundtrip.json').read_text());assert uid['actual_roundtrip'] and uid['all_prior_ids_engine_roundtrip'] and uid['combined']==849 and uid['old_distinct']==849 and uid['new_distinct']==0
for stage in ['initial','final']:
 a=json.loads((R/f'main-ancestry-{stage}.json').read_text());assert a['source_commit']==g.P['source_commit'] and a['source_tree']==g.P['source_tree'] and a['behind_by']==0
 same(R/f'main-compare-{stage}.json',a['comparison_sha256'])
 c=json.loads((R/f'main-compare-{stage}.json').read_text());assert c['base_commit']['sha']==g.P['source_commit']==c['merge_base_commit']['sha'] and c['base_commit']['commit']['tree']['sha']==g.P['source_tree'] and c['behind_by']==0
P=R/'paid-native-replay'; same(P/'actual-compiled-audit.json','64f503634e98a8e43c54a211d80ddfb2ebba0881d734e1d1a3036e601502459e');same(P/'actual-source-audit.json','319003cc82c7c4c85b4ceaf94360d3afd5c4a645933ebb05df242d4e82b415fb')
audit=json.loads((P/'actual-compiled-audit.json').read_text());assert audit['actual_compiled_pending'] is False and audit['actual_compiled_semantic_exact_excluding_process_instance_ids'] is True and audit['actual_source_old4_semantic_exact_excluding_process_instance_ids'] is True
for arm,k in [('old4',4),('source4',4),('compiled4',4),('source2',2),('compiled2',2)]:
 q=P/arm; expected='ea160e47697fee17e243c3933d45a7b913d3658fa3f5817d9720d9b34d3295a7' if k==2 else '35f243704446a1e7634baff791a8cda169328c600f40063e9f0e4e9167f3acd1'
 same(q/'receipt.json',expected);a=json.loads((q/'receipt.json').read_text());assert a['checks']==(241 if k==2 else 249) and not a['failures']
 assert audit[arm]['receipt_sha256']==expected
 assert not re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',(q/'actual.log').read_text(),re.M)
 for i in range(5):same(q/f'actual-count2-phase-{i}.json',audit[arm]['raw_packets'][i])
 same(q/'actual-count2-paid-barracks-geometry.json',audit[arm]['geometry_sha256'])
for a,b in [('source4','old4'),('compiled4','old4'),('compiled2','source2')]:
 assert audit[a]['semantic_packets']==audit[b]['semantic_packets'] and audit[a]['geometry_sha256']==audit[b]['geometry_sha256']
p,files,old,base0,t0,e0,scene=g.load_donor(R/'actual-current-v281-donor.zip')
f=(R/'fresh-official/index.pck').read_bytes();raw=(R/'official/index.pck').read_bytes()
assert g.row(raw)=={'bytes':57959956,'sha256':'8e4b8d03dd0ef19cd64f627ae5e030a191b5b082adbd4bde2a04762dce6bc74e'}
assert g.row(f)=={'bytes':57959956,'sha256':'7f5ebef25f75c360f9e8f8bb00bff100292ed4ddec29038db7b3111b5fd04452'}
b,idx,t,e=g.parse(raw);fb,fi,ft,fe=g.parse(f)
assert len(e)==1761 and len(g.uid_map(e[g.UID]))==849 and e[g.UID]==e0[g.UID] and len([k for k in e if k.endswith('.scn')])==46
changed=[k for k in e if e[k]!=e0[k]];assert changed==['frontier_v21_crossroads_webgpu_bridge.gdc'];assert e[changed[0]]==fe[changed[0]]
assert {k for k in fe if fe[k]!=e0[k]}==set(scene)|set(changed)
for k in scene:
 c,fld=g.canonical(g.expand(fe[k])[0]);assert g.row(c)==scene[k]['canonical'] and all(fld[x]==scene[k]['field'][x] for x in fld if x!='node_ids'),k
b1,o1=g.layout(f,old,base0,t0,e0,ft,fe,p);b2,o2=g.layout(raw,old,base0,t0,e0,t,e,p)
assert list(t)==list(ft);N=set(g.C['notice_order_exact'])
assert [k for k in sorted(t,key=lambda k:t[k]['offset']) if k not in N]==[k for k in sorted(ft,key=lambda k:ft[k]['offset']) if k not in N]
assert all(g.row(e[k])==scene[k]['raw'] for k in scene)
ids=[i for k in scene for i in scene[k]['field']['node_ids']];assert len(ids)==len(set(ids))==102
can={k:g.canonical(g.expand(e[k])[0])[0] if k in scene else g.expand(e[k])[0] for k in e if k.endswith('.scn')}
hits=[]
for i in ids:
 needle=struct.pack('<I',i)
 for k,x in can.items():assert needle not in x
 for k,x in e.items():
  if k.endswith('.scn'):continue
  hit=x.find(needle)
  if hit<0:continue
  assert k.endswith('.ctex') and x==e0[k]
  hits.append({'id':i,'path':k,'offset':hit})
key=lambda q:(q['id'],q['path'],q['offset']);assert sorted(hits,key=key)==sorted(p['incidental_exact_texture_hits'],key=key)
# This reproduces original final-site assembly without claiming discarded fresh
# runtime shell files were downloaded. Original job reached final metadata line
# only after its runtime byte comparison, deterministic shell and archive checks.
rx=re.compile(r'const GODOT_CONFIG = (\{[^\n]*\});')
patched={};shells={}
for k,expected in p['shells'].items():
 s=files[k].decode();v=rx.findall(s);assert len(v)==1;oldcfg=json.loads(v[0]);assert oldcfg['args']==expected['args'] and oldcfg['persistentPaths']==[]
 cfg=oldcfg|{'fileSizes':{'index.pck':len(raw),'index.wasm':len(files['index.wasm'])}}
 q=rx.sub('const GODOT_CONFIG = '+json.dumps(cfg,separators=(',',':'))+';',s)
 assert rx.sub('const GODOT_CONFIG = '+json.dumps(oldcfg,separators=(',',':'))+';',q)==s
 patched[k]=q.encode();shells[k]={'args':cfg['args'],'persistentPaths':[],'fileSizes':cfg['fileSizes'],'same_pck_sha256':g.H(raw),'sha256':g.H(patched[k])}
assert len(patched)==14 and shells['index-regional-royal.html']['args']==[] and patched['index-regional-royal.html']==patched['index-v5.html']==patched['index-regional-product.html']
payload=files|patched|{'index.pck':raw};assert len(payload)==60
for k,x in payload.items():
 if k.startswith('licenses/'):assert x==e[k.removeprefix('licenses/')]
rows={k:g.row(x) for k,x in payload.items()};O.mkdir(parents=True)
z=O/'reference.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as ar:
 for k in sorted(rows):
  zi=zipfile.ZipInfo(k,date_time=(2026,12,25,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16;ar.writestr(zi,payload[k],compresslevel=6)
with zipfile.ZipFile(z) as ar:assert ar.testzip() is None and {k:g.row(ar.read(k)) for k in ar.namelist()}==rows
q={'schema':'vc-square2-official-pck-metadata-recovery/1','source_job':{'run':52014001025,'job':160822695848,'head':'25191c5f8cddea9701c0c0c34d02a4d7c5cf4f25','conclusion':'failure','failure_scope':'stale inherited optional ridge metadata missing, after actual final pack and reference runtime checks'},'pck_artifact':{'id':17938380935,'outer':g.row((R/'failed-packs.zip').read_bytes())},'logs_artifact':{'id':17937888741,'outer':g.row((R/'logs.zip').read_bytes())},'actual_recovery_no_new_export':True,'actual_compiled_replay_sha256':g.H((P/'actual-compiled-audit.json').read_bytes()),'native_checks':{'compiled2':241,'compiled4':249,'source2':241,'source4':249,'old4':249},'actual_clean_exit_files':len(exit_files)-1,'pack':g.row(raw),'fresh_pack':g.row(f),'prior_pack':p['pack'],'entry_count':1761,'exact_other_old_entries':1760,'uid_count':849,'scene_count':46,'all_prior_46_scene_raw_exact':True,'all_22_notice_bytes_unchanged':True,'old_uid_exact_unchanged':True,'source_commit':g.P['source_commit'],'source_tree':g.P['source_tree'],'source_manifest_sha256':g.P['source_manifest_sha256'],'source_overlay_binding_sha256':g.P['source_overlay_binding_sha256'],'ordinary_primary_shell':'index-regional-royal.html','ordinary_primary_args':[],'notice_order':o2,'notice_block':b2,'entries':{k:g.row(x) for k,x in e.items()},'archive':g.row(z.read_bytes()),'files':rows,'shells':shells,'runtime_donor_reconstructed_exact':True,'source_original_cache_application_receipt_archived':False,'source_original_final_pack_audit_archived':False,'independent_generated_cache_restoration_verified_by_all_46_raw_scene_bytes':True,'scope_note':'Actual V281 square2 own barracks paid V3 only. No native-ridge addition; browser paid/cold pending. Recovery archive assembled from retained actual official PCK and exact pre-existing donor runtime. Original job remains failed.','release_ready':False,'publish':False,'public':False}
(O/'reference-audit.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print('PASS actual final official PCK metadata-only recovery',g.row((O/'reference-audit.json').read_bytes()),q['archive'])
