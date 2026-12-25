"""Exact Civic optional ordinary 2/4/6 official PCK proof; dormant unless actual donor pins installed.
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
UID='.godot/uid_cache.bin';CREDIT='ui/REALM-COMMAND-PORTRAIT-CREDITS.md'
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
 global P,S,C,ADDS,CHANGED,GDCS,DONOR,NEW_SCENE
 P=json.loads((D/'pins.json').read_bytes());raw=(D/'pack-contract.json').read_bytes();assert H(raw)==P['pack_contract_sha256'];C=json.loads(raw);DONOR=C['donor_actual_artifact'];assert DONOR is not None and DONOR['actual_independent_artifact_pass'] is True
 src=zlib.decompress(base64.b85decode(b''.join((D/f'source.part-{i:02d}').read_bytes() for i in range(P['source_parts']))));assert H(src)==P['source_manifest_sha256']==C['source_manifest_sha256'];S=json.loads(src);assert len(S)==C['source_count']==1619
 assert P['source_commit']==C['source_commit'] and P['source_tree']==C['source_tree'];ADDS=set(C['expected_additions']);CHANGED=set(C['expected_changed_old']);NEW_SCENE=C['new_scene']
 assert len(ADDS)==62 and CHANGED=={UID,'frontier_compact_v5_title.gdc','frontier_realm_launch.gdc'} and CREDIT not in CHANGED
 GDCS={k for k in ADDS if k.endswith('.gdc')};assert len(GDCS)==29 and {k[:-4]+'.gd.remap' for k in GDCS}==ADDS-GDCS-{NEW_SCENE,C['new_scene_source']+'.remap','frontier_v14_civic_product_ground.gdshader','frontier_v14_civic_product_district_ground.gdshader'}
 assert C['expected_pck_count']==1614 and C['expected_uid_count']==775 and C['expected_scene_count']==45 and C['expected_site_files']==60 and C['expected_shell_count']==14 and len(C['new_uid_source'])==31
 assert NEW_SCENE=='.godot/exported/133200997/export-'+hashlib.md5(('res://'+C['new_scene_source']).encode()).hexdigest()+'-'+C['new_scene_source'].removesuffix('.tscn')+'.scn'


def source_proof(project):
 actual={x.relative_to(project).as_posix():row(x.read_bytes()) for x in project.rglob('*') if x.is_file() and '.godot' not in x.relative_to(project).parts}
 assert actual==S,{'changed':[k for k in S if k in actual and S[k]!=actual[k]],'missing':sorted(set(S)-set(actual)),'extra':sorted(set(actual)-set(S))}
 for k in S:
  x=project/k;assert not x.is_symlink() and not Path(k).is_absolute() and '..' not in Path(k).parts
  if k.endswith(('.gd','.tscn','.tres')):assert not re.search(rb'\b(?:node_ids|id_paths|unique_id|get_node_by_unique_id|find_node_by_unique_id)\b',x.read_bytes()),k
 return True
def git(p,*a):return subprocess.check_output(['git','-C',str(p),*a])
def stage(repo,p):
 assert not p.exists() and git(repo,'rev-parse','HEAD').decode().strip()==P['source_commit'] and git(repo,'rev-parse','HEAD^{tree}').decode().strip()==P['source_tree']
 objects={}
 for l in git(repo,'ls-tree','-r','-z','HEAD').split(b'\0'):
  if l:
   t,k=l.split(b'\t',1);objects[k.decode()]=t.decode().split()
 p.mkdir()
 for k,v in sorted(S.items()):
  mode,typ,sha=objects['rebuild/'+k];assert mode=='100644' and typ=='blob';b=git(repo,'cat-file','blob',sha);assert row(b)==v,k
  x=p/k;x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(b)
 source_proof(p)
def load_donor(path):
 outer=path.read_bytes();assert row(outer)==DONOR['outer']
 with ZipFile(io.BytesIO(outer)) as z:
  assert sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'] and z.testzip() is None
  ab=z.read('reference/reference-audit.json');cb=z.read('cache-application.json');pb=z.read('pack-audit.json');inner=z.read('reference/reference.zip')
 assert H(ab)==DONOR['reference_audit_sha256'] and H(cb)==DONOR['cache_application_sha256'] and H(pb)==DONOR['pack_audit_sha256'] and row(inner)==DONOR['inner']
 p=json.loads(ab);c=json.loads(cb);a=json.loads(pb);assert all(p[k]==v for k,v in a.items()) and p['source_commit']==C['prospective_donor_source_commit'] and p['source_tree']==C['prospective_donor_source_tree'] and p['entry_count']==1552 and p['uid_count']==744 and p['scene_count']==44 and p['source_count']==1556 and not p['publish'] and not p['release_ready']
 assert p['archive']==row(inner)
 with ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  files={k:z.read(k) for k in z.namelist()}
 return prove_donor_materialized(p,c,a,files)

def prove_donor_materialized(p,c,a,files):
 assert all(p[k]==v for k,v in a.items()) and p['source_commit']==C['prospective_donor_source_commit'] and p['source_tree']==C['prospective_donor_source_tree'] and p['entry_count']==1552 and p['uid_count']==744 and p['scene_count']==44 and p['source_count']==1556 and not p['publish'] and not p['release_ready']
 assert {k:row(v) for k,v in files.items()}==p['files']
 pack=files['index.pck'];assert row(pack)==p['pack']==DONOR['pack'];base,index,t,e=parse(pack);assert len(e)==1552 and {k:row(v) for k,v in e.items()}==p['entries'] and len(uid_map(e[UID]))==744 and sum(k.endswith('.scn') for k in e)==44
 scene=p['scene_proof'];assert len(scene)==42 and c['generated_rows']=={k:p['entries'][k] for k in scene}
 for k,v in scene.items():
  assert row(e[k])==v['raw'];can,f=canonical(expand(e[k])[0]);assert row(can)==v['canonical'] and f==v['field']
 assert sum(k.startswith('.godot/exported/') for k in scene)==16
 return p,files,pack,base,t,e,scene

def layout(raw,oldraw,base0,t0,e0,t,e,prior):
 base,index,table,payload=parse(raw);assert base==base0 and table==t and payload==e
 assert raw[:32]==oldraw[:32] and raw[40:base]==oldraw[40:base0]
 NOTICES=set(prior['notice_order']);assert NOTICES==set(C['unchanged_notice_files']) and CREDIT in NOTICES
 assert [k for k in table if k not in ADDS]==list(t0)
 assert [k for k in sorted(table,key=lambda k:table[k]['offset']) if k not in NOTICES and k not in ADDS]==[k for k in sorted(t0,key=lambda k:t0[k]['offset']) if k not in NOTICES]
 cursor=base
 for k in sorted(table,key=lambda k:table[k]['offset']):
  r=table[k];start=base+r['offset'];assert start==align16(cursor) and raw[cursor:start]==bytes(start-cursor);cursor=start+r['size']
 assert index==align16(cursor) and raw[cursor:index]==bytes(index-cursor)
 block,order=contiguous_notice_block(raw,base,table,payload,NOTICES);oldblock,_=contiguous_notice_block(oldraw,base0,t0,e0,NOTICES)
 assert block[1]-block[0]==oldblock[1]-oldblock[0]
 assert all(row(payload[k])==S[k] and payload[k]==e0[k] for k in NOTICES)
 return block,order

def inspect(project,raw,donor,final=False,first=None):
 prior,files,oldraw,base0,t0,e0,scene=donor;source_proof(project);_,_,t,e=parse(raw)
 assert set(e)==set(e0)|ADDS and len(e)==1614,{'missing':sorted((set(e0)|ADDS)-set(e)),'extra':sorted(set(e)-(set(e0)|ADDS))}
 scenes=set(scene);assert len(scenes)==42
 changed={k for k in e0 if e[k]!=e0[k] and k not in scenes};assert changed==CHANGED,sorted(changed)
 old_uid=uid_map(e0[UID]);new_uid=uid_map(e[UID]);delta={}
 for key,k in C['new_uid_source'].items():
  b=(project/k).read_bytes();assert k.endswith(('.gd.uid','.gdshader.uid')) and b==key.encode()+b'\n' and row(b)==S[k];delta['res://'+k[:-4]]=sidecar(key)
 assert len(old_uid)==744 and len(delta)==31 and set(delta).isdisjoint(old_uid) and set(delta.values()).isdisjoint(old_uid.values()) and new_uid==old_uid|delta and len(new_uid)==775 and (project/UID).read_bytes()==e[UID]
 old_raw=uid_raw_records(e0[UID]);new_raw=uid_raw_records(e[UID]);assert all(new_raw[k]==v for k,v in old_raw.items()) and set(new_raw)-set(old_raw)==set(delta)
 oldg={k for k in CHANGED if k.endswith('.gdc')};assert len(oldg)==2 and all(e[k][:4]==b'GDSC' and e[k]!=e0[k] for k in oldg)
 for k in GDCS:assert e[k][:4]==b'GDSC' and len(e[k])>16 and e[k[:-4]+'.gd.remap']==('[remap]\n\npath="res://'+k+'"\n').encode()
 for shader in ('frontier_v14_civic_product_ground.gdshader','frontier_v14_civic_product_district_ground.gdshader'):assert e[shader]==(project/shader).read_bytes() and row(e[shader])==S[shader]
 assert e[C['new_scene_source']+'.remap']==('[remap]\n\npath="res://'+NEW_SCENE+'"\n').encode()
 proof={};ids=[];all_can={};hits=[]
 for k,b in e.items():
  if not k.endswith('.scn'):continue
  if k in scenes:
   c,f=canonical(expand(b)[0]);old=scene[k];assert row(c)==old['canonical'] and all(f[x]==old['field'][x] for x in f if x!='node_ids'),k
   if final:assert b==e0[k] and f==old['field'],k
   all_can[k]=c;ids+=f['node_ids'];proof[k]={'raw':row(b),'canonical':row(c),'field':f}
  elif k==NEW_SCENE:
   c,f=canonical(expand(b)[0]);assert f['node_count']==1
   assert b'frontier_v14_civic_product_landscape_view.gd' in c
   all_can[k]=c;ids+=f['node_ids'];proof[k]={'raw':row(b),'canonical':row(c),'field':f}
   if final:assert first is not None and b==first[k]
  else:assert b==e0[k];all_can[k]=expand(b)[0]
 assert len(ids)==len(set(ids))==101 and len(proof)==43 and len(all_can)==45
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
  key=lambda q:(q['id'],q['path'],q['offset']);old_ids={i for x in scene.values() for i in x['field']['node_ids']};assert sorted([x for x in hits if x['id'] in old_ids],key=key)==sorted(prior['incidental_exact_texture_hits'],key=key)
  assert {k for k in e0 if e[k]!=e0[k]}==CHANGED
 assert not any('observer' in k.lower() or 'actual.gd' in k or 'actual.gdc' in k or 'web_qa/' in k or '/tests/' in k.lower() for k in e)
 return e,proof,block,order,hits

def apply_old_cache(project,first,donor_path,receipt):
 donor=load_donor(donor_path);old=donor[5];raw=first.read_bytes();f,proof,_,_,_=inspect(project,raw,donor)
 cache=project/'.godot/exported/133200997/file_cache';assert cache.is_file() and not cache.is_symlink();before=row(cache.read_bytes());known=set();scenes=set(proof)
 for line in cache.read_text().splitlines():
  src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and src.endswith('.tscn') and dest.startswith('res://.godot/exported/133200997/')
  src=src.removeprefix('res://');dest=dest.removeprefix('res://');assert src in S and dest in scenes and dest not in known and hashlib.md5((project/src).read_bytes()).hexdigest()==md5 and int((project/src).stat().st_mtime)==int(stamp);known.add(dest)
 exported={k for k in scenes if k.startswith('.godot/exported/')};assert len(exported)==17 and len(scenes-exported)==26 and known==exported
 for k in scenes:
  x=project/k;assert x.is_file() and not x.is_symlink() and x.read_bytes()==f[k]
  if k in old:
   if x.read_bytes()!=old[k]:x.write_bytes(old[k])
   assert x.read_bytes()==old[k]
  else:assert k==NEW_SCENE and x.read_bytes()==f[k]
 assert row(cache.read_bytes())==before;source_proof(project)
 receipt.write_text(json.dumps({'first_pack':row(raw),'generated_rows':{k:row(old[k] if k in old else f[k]) for k in sorted(scenes)},'first_changed_and_added_rows':{k:row(f[k]) for k in sorted(ADDS|CHANGED)},'source_manifest_sha256':P['source_manifest_sha256'],'file_cache_unchanged':before,'publish':False},sort_keys=True,indent=2)+'\n')
def final_audit(project,first,second,donor_path,receipt,out):
 donor=load_donor(donor_path);f=parse(first.read_bytes())[-1];raw=second.read_bytes();a,proof,block,order,hits=inspect(project,raw,donor,True,f);c=json.loads(receipt.read_bytes())
 assert c['first_pack']==row(first.read_bytes()) and c['generated_rows']=={k:row(a[k]) for k in proof} and c['first_changed_and_added_rows']=={k:row(a[k]) for k in sorted(ADDS|CHANGED)}
 for k in proof:assert (project/k).read_bytes()==a[k]
 q={'scope':'actual Civic ordinary optional 2/4/6 title two official exports; exact prior44 scenes and one new same first-second scene, 1549 other old payloads unchanged; no publish','pack':row(raw),'prior_pack':donor[0]['pack'],'entry_count':len(a),'added_entries':sorted(ADDS),'changed_old_non_scene':sorted(CHANGED),'exact_other_old_entries':1549,'scene_count':45,'scene_proof':proof,'uid_count':775,'old_uid_exact_plus31':True,'old_uid_raw_records_exact':True,'new_scene_raw_first_second_match':True,'changed_and_added_first_second_raw_exact':True,'incidental_exact_texture_hits':hits,'notice_block':block,'notice_order':order,'entries':{k:row(b) for k,b in a.items()},'publish':False};out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 load_config();cmd=sys.argv[1]
 if cmd=='donor-proof':p,*_=load_donor(Path(sys.argv[2]));print('actual exact donor PASS',p['pack'])
 elif cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='source-proof':source_proof(Path(sys.argv[2]));print('exact source closure PASS')
 elif cmd=='apply-old-cache':apply_old_cache(*map(Path,sys.argv[2:]))
 elif cmd=='final-audit':final_audit(*map(Path,sys.argv[2:]))
 else:raise SystemExit(2)
