"""Exact R180 opt-in Crossroads bridge official PCK proof; dormant unless actual donor pins installed.
Read-only PCK parsing and generated-scene cache copy only; never rewrite PCK.
"""
from pathlib import Path
import sys,json,struct,hashlib,re,io,base64,zlib,subprocess
from zipfile import ZipFile
D=Path(__file__).resolve().parent
# Actual workflow package imports already pinned, existing guarded parser.
sys.path.insert(0,str(D.parent/'r025-guarded'))
from notice_container import parse,row,H,align16,contiguous_notice_block
from scene_fields import expand,canonical
UID='.godot/uid_cache.bin';CREDIT='ui/REALM-COMMAND-PORTRAIT-CREDITS.md';ART_CREDIT='art/ASSET-CREDITS.md'
def uid_map(b):
 n,=struct.unpack_from('<I',b);o=4;d={}
 for _ in range(n):
  u,l=struct.unpack_from('<QI',b,o);o+=12;assert 0<u<2**63 and 0<l<=len(b)-o
  k=b[o:o+l].decode();o+=l;assert k.startswith('res://') and k not in d;d[k]=u
 assert o==len(b) and n==len(set(d.values()));return d
def uid_raw_records(b):
 n,=struct.unpack_from('<I',b);o=4;d={}
 for _ in range(n):
  start=o;u,l=struct.unpack_from('<QI',b,o);o+=12;assert l>0 and o+l<=len(b);k=b[o:o+l].decode();o+=l;assert k not in d;d[k]=b[start:o]
 assert o==len(b) and n==len(d)
 return d
def sidecar(t):
 assert re.fullmatch(r'uid://[a-y0-8]+',t);a='abcdefghijklmnopqrstuvwxy012345678';u=0
 for c in t[6:]:u=u*34+a.index(c)
 assert 0<u<2**63;return u
def load_config():
 global P,S,C,ADDS,CHANGED,GDCS,DONOR
 P=json.loads((D/'pins.json').read_bytes());assert re.fullmatch(r'[0-9a-f]{40}',P['source_commit']) and re.fullmatch(r'[0-9a-f]{40}',P['source_tree']);raw=(D/'pack-contract.json').read_bytes();assert H(raw)==P['pack_contract_sha256'];C=json.loads(raw);DONOR=C['donor_actual_artifact'];assert DONOR is not None and DONOR['actual_independent_candidate_byte_proof_pass'] is True and DONOR['actual_native_admission_pending'] is False
 src=zlib.decompress(base64.b85decode(b''.join((D/f'source.part-{i:02d}').read_bytes() for i in range(P['source_parts']))));assert H(src)==P['source_manifest_sha256']==C['source_manifest_sha256'];S=json.loads(src);assert len(S)==C['source_count']==1768
 assert P['source_commit']==C['source_commit']=='81e7595d70ea7cceb614c85f2fb94f62af877574' and P['source_tree']==C['source_tree']=='2e2eb403d8d4384622a8deeea2aef27bd009d8ff';assert P['bound_actual_donor_sha256']=='f58e279a624d39ba68e187a996685434597b6d81f128b8a8cfb4b5106f62a4c9'
 ADDS=set(C['expected_additions']);CHANGED=set(C['expected_changed_old'])
 assert not ADDS
 assert CHANGED=={'frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v26_current_outpost_stock_presentation.gdc'}
 a=json.loads((D/'actual-ridge-classifier-independent-admission.json').read_bytes());assert H((D/'actual-ridge-classifier-independent-admission.json').read_bytes())==P['actual_ridge_classifier_admission_sha256']
 assert a['schema']=='vc-current-actual-ridge-classifier-native-admission/1' and a['native_only'] is True and not a['public'] and not a['actual_webgpu'] and a['actual_merged_native_ash_current_scope'] is True and a['actual_ash_helper_source_path']=='frontier_v25_current_ash_settlement_authority.gd'
 for k in ('actual_merged_native_default_timber4_parity','actual_merged_native_count2_pass','actual_merged_native_count6_pass','actual_merged_native_stage_wire_five_roles','actual_merged_native_ash_current_scope','actual_merged_native_v3_work_milestones','actual_v281_current_outpost_stock_scope','actual_native_ridge_current_scope','actual_masked_source_classifier_scope'):assert a[k] is True
 assert a['actual_prior_pck_sha256']==DONOR['pack']['sha256']=='6ef1c33d07996c6c1487b7a1b023b3fd3812a073799a86cc026c99274acda42d' and a['actual_candidate_source_manifest_sha256']==P['source_manifest_sha256'] and a['actual_candidate_source_overlay_sha256']==P['source_overlay_binding_sha256']
 raw=zlib.decompress(base64.b85decode(b''.join((D/f'prior-current-source.part-{i:02d}').read_bytes()for i in range(3))));assert H(raw)=='4617a39d2c52d71cef8a3de7f3e02adbea8c4e46dd69a570ecdd4d179e58ceed';prior=json.loads(raw)
 core={'frontier_v21_crossroads_webgpu_bridge.gd','frontier_v26_current_outpost_stock_presentation.gd'}
 assert len(prior)==len(S)==1768 and set(S)==set(prior) and {k for k in prior if S[k]!=prior[k]}==core
 assert a['actual_changed_source_rows']=={k:{'prior':prior[k],'candidate':S[k]}for k in core} and not a['actual_added_source_rows']
 assert S['frontier_v26_current_outpost_stock_presentation.gd']['sha256']=='f9adfc3d87164d64fb3fd056ec6644f360a5a33867633fd2ffe9275746d0d34d'
 assert not C['new_uid_source'] and C['prior_last_two_uid_sidecars']['frontier_v26_current_outpost_stock_presentation.gd.uid']=={'source':'frontier_v26_current_outpost_stock_presentation.gd','uid':'uid://cykc3w0ymotcg','id':'6478190023695319174'} and '6478190023695319174' in C['reserved_uid_ids']
 assert S['frontier_v26_current_outpost_stock_presentation.gd.uid']['sha256']=='971681f78408d967d86063a9dc59a51047f9ff0c004e720f049ff69868f33e5b'
 assert S['frontier_v15_civic_crossroads_product_landscape_view.gd']['sha256']=='adbed294e78e6dc6e03bb688add930e99dc81fe6f73da5021a9182002da56c75' and S['frontier_v21_crossroads_webgpu_bridge.gd']['sha256']=='43dd36587685885ac3b25860c5e6f01bc5f94851a4778ef386b2ad4b4322ceea'
 assert S['frontier_v25_current_ash_settlement_authority.gd']['sha256']=='926c914c6b6138a559412cf6c586f63fc935821b151d0843662e4c37708de62d'
 assert not C['new_uid_source'] and C['prior_last_two_uid_sidecars']['frontier_v25_current_ash_settlement_authority.gd.uid']=={'source':'frontier_v25_current_ash_settlement_authority.gd','uid':'uid://dyqo2vqjlu82b','id':'8877723724922866827'} and '8877723724922866827' in C['reserved_uid_ids']
 assert S['frontier_v25_current_ash_settlement_authority.gd.uid']['sha256']=='15380663b3c2bb7dc058bec6657bc56e640ff4b5b5c3de7ff0afc63d854ebfac' 
 assert H((D/'actual-ridge-classifier-independent-audit.json').read_bytes())==P['actual_ridge_classifier_independent_audit_sha256']==a['actual_independent_evidence_sha256']['actual-ridge-classifier-independent-audit.json']
 GDCS={k for k in ADDS if k.endswith('.gdc')};assert len(GDCS)==0
 assert C['expected_pck_count']==1761 and C['expected_uid_count']==849 and C['expected_scene_count']==46 and C['expected_site_files']==60 and C['expected_shell_count']==14 and len(C['new_uid_source'])==0 and len(C['reserved_uid_ids'])==849

def source_proof(project):
 actual={x.relative_to(project).as_posix():row(x.read_bytes()) for x in project.rglob('*') if x.is_file() and '.godot' not in x.relative_to(project).parts}
 assert actual==S,{'changed':[k for k in S if k in actual and S[k]!=actual[k]],'missing':sorted(set(S)-set(actual)),'extra':sorted(set(actual)-set(S))}
 for k in S:
  x=project/k;assert not x.is_symlink() and not Path(k).is_absolute() and '..' not in Path(k).parts
  if k.endswith(('.gd','.tscn','.tres')):assert not re.search(rb'\b(?:node_ids|id_paths|unique_id|get_node_by_unique_id|find_node_by_unique_id)\b',x.read_bytes()),k
 return True
def git(p,*a):return subprocess.check_output(['git','-C',str(p),*a])
def stage(repo,p):
 assert not p.exists() and git(repo,'rev-parse','HEAD').decode().strip()==P['source_commit'] and git(repo,'rev-parse','HEAD^{tree}').decode().strip()==P['source_tree'] and git(repo,'rev-parse','HEAD:rebuild').decode().strip()==C['candidate_rebuild_tree']
 objects={}
 for l in git(repo,'ls-tree','-r','-z','HEAD').split(b'\0'):
  if l:
   t,k=l.split(b'\t',1);objects[k.decode()]=t.decode().split()
 p.mkdir()
 for k,v in sorted(S.items()):
  ov=C['source_overlay'];assert H((D/'overlay-binding.json').read_bytes())==P['source_overlay_binding_sha256'] and json.loads((D/'overlay-binding.json').read_bytes())==ov
  delta=ov['overlay_rows'].get(k)
  if delta and delta['kind']=='add':
   assert 'rebuild/'+k not in objects;b=(D/k).read_bytes()
  else:
   mode,typ,sha=objects['rebuild/'+k];assert mode=='100644' and typ=='blob';b=git(repo,'cat-file','blob',sha)
   if delta:
    assert delta['kind']=='replace' and sha==delta['old_git_blob'] and H(b)==delta['old_sha256'];b=(D/k).read_bytes()
  if delta:assert H(b)==delta['new_sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==delta['new_git_blob']
  assert row(b)==v,k
  x=p/k;x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(b)
 source_proof(p)
def load_donor(path):
 outer=path.read_bytes();assert row(outer)==DONOR['outer']
 with ZipFile(io.BytesIO(outer)) as z:
  assert sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'] and z.testzip() is None
  ab=z.read('reference/reference-audit.json');cb=z.read('cache-application.json');pb=z.read('pack-audit.json');inner=z.read('reference/reference.zip')
 assert H(ab)==DONOR['reference_audit_sha256'] and H(cb)==DONOR['cache_application_sha256'] and H(pb)==DONOR['pack_audit_sha256'] and row(inner)==DONOR['inner']
 p=json.loads(ab);c=json.loads(cb);a=json.loads(pb);assert all(p[k]==v for k,v in a.items()) and p['source_commit']==C['prospective_donor_source_commit'] and p['source_tree']==C['prospective_donor_source_tree'] and p['entry_count']==1761 and p['uid_count']==849 and p['scene_count']==46 and p['source_count']==1768 and not p['publish'] and not p['release_ready']
 assert p['archive']==row(inner)
 with ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  files={k:z.read(k) for k in z.namelist()}
 return prove_donor_materialized(p,c,a,files)

def prove_donor_materialized(p,c,a,files):
 assert all(p[k]==v for k,v in a.items()) and p['source_commit']==C['prospective_donor_source_commit'] and p['source_tree']==C['prospective_donor_source_tree'] and p['entry_count']==1761 and p['uid_count']==849 and p['scene_count']==46 and p['source_count']==1768 and not p['publish'] and not p['release_ready']
 assert {k:row(v) for k,v in files.items()}==p['files']
 pack=files['index.pck'];assert row(pack)==p['pack']==DONOR['pack'];base,index,t,e=parse(pack);assert len(e)==1761 and {k:row(v) for k,v in e.items()}==p['entries'] and len(uid_map(e[UID]))==849 and sum(k.endswith('.scn') for k in e)==46
 scene=p['scene_proof'];assert len(scene)==44 and c['generated_rows']=={k:p['entries'][k] for k in scene}
 for k,v in scene.items():
  assert row(e[k])==v['raw'];can,f=canonical(expand(e[k])[0]);assert row(can)==v['canonical'] and f==v['field']
 assert sum(k.startswith('.godot/exported/') for k in scene)==18
 return p,files,pack,base,t,e,scene

def notice_semantic_rows(table,payload,notices):
 rows=[]
 for k in sorted(notices):
  assert k.endswith(('.md','.txt')) and any(x in k.lower() for x in ('license','credit','notice','copyright'))
  data=payload[k];r=table[k]
  assert r['flags']==0 and r['size']==len(data) and r['md5']==hashlib.md5(data).hexdigest()
  rows.append({'path':k,'class':k.rsplit('.',1)[1],'bytes':len(data),'sha256':H(data),'md5':r['md5'],'flags':r['flags'],'aligned_bytes':align16(len(data))})
 return rows
def layout(raw,oldraw,base0,t0,e0,t,e,prior):
 base,index,table,payload=parse(raw);assert base==base0 and table==t and payload==e
 oldbase,oldindex,oldtable,oldpayload=parse(oldraw);assert oldbase==base0 and oldtable==t0 and oldpayload==e0
 assert raw[:32]==oldraw[:32] and raw[40:base]==oldraw[40:base0]
 assert set(table)==set(t0)|ADDS and [k for k in table if k not in ADDS]==list(t0) and len(table)==1761
 word_delta=0
 for k,r in table.items():
  assert r['flags']==0
  taglen=((len(k.encode())+3)//4)*4
  if k in ADDS:word_delta+=4+taglen+36
  else:
   o=t0[k];assert r['flags']==o['flags']==0 and r['offset_word_position']-index==o['offset_word_position']-oldindex+word_delta
 assert len(raw)-index==len(oldraw)-oldindex+word_delta
 N=set(prior['notice_order']);assert N==set(C['notice_order_exact']) and CREDIT in N and ART_CREDIT in N and len(N)==22
 proof=C['notice_semantic_order_independent'];donor=C['notice_donor_actual_exact']
 oldrows=notice_semantic_rows(t0,e0,N);rows=notice_semantic_rows(table,payload,N)
 assert oldrows==proof['donor_rows']==rows==proof['candidate_rows']
 digest=lambda v:H(json.dumps(v,sort_keys=True,separators=(',',':')).encode())
 assert digest(oldrows)==proof['donor_semantic_sha256']==proof['candidate_semantic_sha256']==digest(rows)==prior['notice_semantic_sha256']
 assert sum(q['aligned_bytes']for q in oldrows)==sum(q['aligned_bytes']for q in rows)==163360
 assert all(row(payload[k])==S[k] and payload[k]==e0[k] for k in N)
 block,order=contiguous_notice_block(raw,base,table,payload,N);oldblock,oldorder=contiguous_notice_block(oldraw,base0,t0,e0,N)
 assert list(oldorder)==C['notice_order_exact']==donor['exact_order'] and oldblock[1]-oldblock[0]==block[1]-block[0]==163360 and set(order)==N and len(order)==22
 sorted_new=sorted(table,key=lambda k:table[k]['offset']);sorted_old=sorted(t0,key=lambda k:t0[k]['offset'])
 outside_new=[k for k in sorted_new if k not in N];outside_old=[k for k in sorted_old if k not in N]
 assert [k for k in outside_new if k not in ADDS]==outside_old
 before_new=[k for k in outside_new if base+table[k]['offset']<block[0]]
 before_old=[k for k in outside_old if base0+t0[k]['offset']<oldblock[0]]
 assert [k for k in before_new if k not in ADDS]==before_old
 assert 0<len(before_old)<len(outside_old) and 0<len(before_new)<len(outside_new)
 assert before_new[-1]==before_old[-1] and outside_new[len(before_new)]==outside_old[len(before_old)]
 permitted=CHANGED|set(prior['scene_proof']);assert len(permitted)==len(CHANGED)+len(prior['scene_proof'])==46
 delta=0;block_delta=None
 for i,k in enumerate(outside_new):
  if i==len(before_new):block_delta=delta
  r=table[k]
  if k in ADDS:
   delta+=align16(r['size']);continue
  o=t0[k];assert r['offset']==o['offset']+delta
  if k not in permitted:assert payload[k]==e0[k] and r['size']==o['size'] and r['md5']==o['md5']
  delta+=align16(r['size'])-align16(o['size'])
 assert block_delta is not None and block[0]==oldblock[0]+block_delta and block[1]==oldblock[1]+block_delta
 assert index==oldindex+delta and len(raw)==len(oldraw)+delta+word_delta
 cursor=base
 for k in sorted_new:
  r=table[k];start=base+r['offset'];assert start==align16(cursor) and raw[cursor:start]==bytes(start-cursor);cursor=start+r['size']
 assert index==align16(cursor) and raw[cursor:index]==bytes(index-cursor)
 return block,order

def inspect(project,raw,donor,final=False,first=None):
 prior,files,oldraw,base0,t0,e0,scene=donor;source_proof(project);_,_,t,e=parse(raw)
 assert set(e)==set(e0)|ADDS and len(e)==1761,{'missing':sorted((set(e0)|ADDS)-set(e)),'extra':sorted(set(e)-(set(e0)|ADDS))}
 scenes=set(scene);assert len(scenes)==44
 changed={k for k in e0 if e[k]!=e0[k] and k not in scenes};assert changed==CHANGED,sorted(changed)
 old_uid=uid_map(e0[UID]);new_uid=uid_map(e[UID]);delta={}
 for path,record in C['new_uid_source'].items():
  b=(project/path).read_bytes();assert path.endswith(('.gd.uid','.gdshader.uid')) and b==record['uid'].encode()+b'\n' and row(b)==S[path] and str(sidecar(record['uid']))==record['id']
  delta['res://'+record['source']]=int(record['id'])
 assert len(old_uid)==849 and set(old_uid.values())=={int(x) for x in C['reserved_uid_ids']} and len(delta)==0 and set(delta).isdisjoint(old_uid) and set(delta.values()).isdisjoint(old_uid.values()) and new_uid==old_uid and e[UID]==e0[UID] and len(new_uid)==849 and (project/UID).read_bytes()==e[UID]
 old_records=uid_raw_records(e0[UID]);now_records=uid_raw_records(e[UID]);assert all(now_records[k]==v for k,v in old_records.items()) and set(now_records)-set(old_records)==set(delta)
 for path,record in C['prior_last_two_uid_sidecars'].items():
  b=(project/path).read_bytes();assert b==record['uid'].encode()+b'\n' and row(b)==S[path] and str(sidecar(record['uid']))==record['id'] and new_uid['res://'+record['source']]==int(record['id'])
 oldg={k for k in CHANGED if k.endswith('.gdc')};assert len(oldg)==2 and CHANGED==oldg and all(e[k][:4]==b'GDSC' and len(e[k])>16 and e[k]!=e0[k] for k in oldg)
 for k in GDCS:assert e[k][:4]==b'GDSC' and len(e[k])>16 and e[k[:-4]+'.gd.remap']==('[remap]\n\npath="res://'+k+'"\n').encode()
 for k in ADDS:
  if k.endswith('.gdshader'):assert row(e[k])==S[k]
 proof={};ids=[];all_can={};hits=[]
 for k,b in e.items():
  if not k.endswith('.scn'):continue
  if k in scenes:
   c,f=canonical(expand(b)[0]);old=scene[k];assert row(c)==old['canonical'] and all(f[x]==old['field'][x] for x in f if x!='node_ids'),k
   if final:assert b==e0[k] and f==old['field'],k
   all_can[k]=c;ids+=f['node_ids'];proof[k]={'raw':row(b),'canonical':row(c),'field':f}
  else:assert k in e0 and b==e0[k];all_can[k]=expand(b)[0]
 assert len(ids)==len(set(ids))==102 and len(proof)==44 and len(all_can)==46
 block,order=layout(raw,oldraw,base0,t0,e0,t,e,prior)
 if final:
  assert first is not None and all(e[k]==first[k] for k in ADDS|CHANGED)
  for i in ids:
   needle=struct.pack('<I',i)
   for k,b in all_can.items():assert needle not in b,('canonical scene ID reference',k,i)
   for k,b in e.items():
    if k.endswith('.scn'):continue
    hit=b.find(needle)
    if hit<0:continue
    assert k.endswith('.ctex') and k in e0 and b==e0[k],('possible scene ID reference',k,i)
    hits.append({'id':i,'path':k,'offset':hit})
  key=lambda q:(q['id'],q['path'],q['offset']);old_ids={i for v in scene.values() for i in v['field']['node_ids']}
  assert sorted([h for h in hits if h['id'] in old_ids],key=key)==sorted(prior['incidental_exact_texture_hits'],key=key)
  assert {k for k in e0 if e[k]!=e0[k]}==CHANGED
 assert not any('observer' in k.lower() or 'actual.gd' in k or 'actual.gdc' in k or 'web_qa/' in k or '/tests/' in k.lower() for k in e)
 return e,proof,block,order,hits

def apply_old_cache(project,first,donor_path,receipt):
 donor=load_donor(donor_path);old=donor[5];raw=first.read_bytes();f,proof,_,_,_=inspect(project,raw,donor)
 cache=project/'.godot/exported/133200997/file_cache';assert cache.is_file() and not cache.is_symlink();before=row(cache.read_bytes());known=set();scenes=set(proof)
 for line in cache.read_text().splitlines():
  src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and src.endswith('.tscn') and dest.startswith('res://.godot/exported/133200997/')
  src=src.removeprefix('res://');dest=dest.removeprefix('res://');assert src in S and dest in scenes and dest not in known and hashlib.md5((project/src).read_bytes()).hexdigest()==md5 and int((project/src).stat().st_mtime)==int(stamp);known.add(dest)
 exported={k for k in scenes if k.startswith('.godot/exported/')};assert len(exported)==18 and len(scenes-exported)==26 and known==exported
 for k in scenes:
  x=project/k;assert x.is_file() and not x.is_symlink() and x.read_bytes()==f[k]
  want=old[k] if k in old else f[k]
  if x.read_bytes()!=want:x.write_bytes(want)
  assert x.read_bytes()==want
 assert row(cache.read_bytes())==before;source_proof(project)
 receipt.write_text(json.dumps({'first_pack':row(raw),'generated_rows':{k:row(old[k] if k in old else f[k]) for k in sorted(scenes)},'first_changed_and_added_rows':{k:row(f[k]) for k in sorted(ADDS|CHANGED)},'source_manifest_sha256':P['source_manifest_sha256'],'file_cache_unchanged':before,'publish':False},sort_keys=True,indent=2)+'\n')
def final_audit(project,first,second,donor_path,receipt,out):
 donor=load_donor(donor_path);fraw=first.read_bytes();_,_,ft,f=parse(fraw);raw=second.read_bytes();a,proof,block,order,hits=inspect(project,raw,donor,True,f);c=json.loads(receipt.read_bytes())
 _,_,nt,_=parse(raw);N=set(C['notice_order_exact'])
 assert list(nt)==list(ft) and [k for k in sorted(nt,key=lambda k:nt[k]['offset']) if k not in N]==[k for k in sorted(ft,key=lambda k:ft[k]['offset']) if k not in N]
 assert c['first_pack']==row(first.read_bytes()) and c['generated_rows']=={k:row(a[k]) for k in proof} and c['first_changed_and_added_rows']=={k:row(a[k]) for k in sorted(ADDS|CHANGED)}
 for k in proof:assert (project/k).read_bytes()==a[k]
 q={'scope':'actual merged native V3 count/Ash, V281 current outpost masked classifier and native ridge scope; exact bridge+existing helper GDC only, 849 prior UID records and46 scenes/22 notices exact,1759 other old entries exact; browser pending, no publish','pack':row(raw),'prior_pack':donor[0]['pack'],'entry_count':len(a),'added_entries':sorted(ADDS),'changed_old_non_scene':sorted(CHANGED),'exact_other_old_entries':1759,'scene_count':46,'scene_proof':proof,'uid_count':849,'old_uid_exact_plus1':False,'old_uid_exact_unchanged':True,'old_uid_exact_plus2':False,'all_prior_46_scene_raw_exact':True,'all_22_notice_bytes_unchanged':True,'art_credit_exact_unchanged':True,'notice_block_aligned_delta':0,'donor_notice_order_exact':C['notice_order_exact'],'candidate_notice_exact_bounded_semantics':True,'notice_donor_semantic_sha256':C['notice_semantic_order_independent']['donor_semantic_sha256'],'notice_semantic_sha256':C['notice_semantic_order_independent']['candidate_semantic_sha256'],'notice_block_anchored_same_neighbors':True,'outside_offsets_exact_aligned_delta_only':True,'candidate_notice_contiguous_offsets_exact':True,'notice_donor_actual_audit_sha256':C['notice_donor_actual_exact']['actual_donor_audit_sha256'],'old_uid_raw_records_exact':True,'changed_and_added_first_second_raw_exact':True,'incidental_exact_texture_hits':hits,'notice_block':block,'notice_order':order,'entries':{k:row(b) for k,b in a.items()},'publish':False};out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 load_config();cmd=sys.argv[1]
 if cmd=='donor-proof':p,*_=load_donor(Path(sys.argv[2]));print('actual exact donor PASS',p['pack'])
 elif cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='source-proof':source_proof(Path(sys.argv[2]));print('exact source closure PASS')
 elif cmd=='apply-old-cache':apply_old_cache(*map(Path,sys.argv[2:]))
 elif cmd=='final-audit':final_audit(*map(Path,sys.argv[2:]))
 else:raise SystemExit(2)
