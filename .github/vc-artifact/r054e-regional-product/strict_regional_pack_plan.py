"""Source-only reusable verifier for future actual official Regional Product export.
No engine, no remote, no PCK rewriting. First real export must exist before
apply-old-cache; new scenes remain genuine first exporter bytes, not synthesized.
"""
import hashlib,json,struct,sys,re,subprocess,base64,zlib
from pathlib import Path
D=Path(__file__).resolve().parent;W=D.parent
sys.path.insert(0,str(D.parent/'r025-guarded'))
from notice_container import parse,row,H,align16,KNOWN_NOTICE_PATHS,contiguous_notice_block
from scene_fields import expand,canonical
from new_scene_semantic import prove_new_scene,expected_scene_text
from zipfile import ZipFile
import io
P=json.loads((D/'candidate-closure-plan.json').read_bytes())
data=zlib.decompress(base64.b85decode(b''.join((D/f'source.part-{i:02d}').read_bytes() for i in range(P['source_parts']))))
S=json.loads(data)
assert H(data)==P['source_manifest_sha256'] and len(S)==1265
assert H((D/'native-proof.json').read_bytes())==P['native_scope_pin_sha256']
assert json.loads((D/'native-proof.json').read_bytes())['actual_native_proof_sha256']==P['native_proof_sha256']
UID='.godot/uid_cache.bin';GDCS=set(P['changed_old_gdc']);ADDS=set(P['expected_pack_additions'])
assert len(GDCS)==3 and len(ADDS)==86
NOTICES=tuple(sorted(set(KNOWN_NOTICE_PATHS)|{'art/settlement/GUARDED-HALF-TIMBERED-CREDITS.txt'}))
old_root='PocketTitleHeroPreview';old_script='res://frontier_v9_bounded_coherent_landscape_view.gd'
old_template='.godot/exported/133200997/export-cf54a717864252dfc1d388fcbe1dec7a-frontier_v9_pocket_bounded_haul_title.scn'
new_scenes={'frontier_v10_regional_title.tscn':('RegionalTitleHeroPreview','res://frontier_v10_regional_landscape_view.gd'),'frontier_v10_regional_product_title.tscn':('RegionalProductTitleHeroPreview','res://frontier_v10_regional_product_landscape_view.gd')}
def export_key(k):
 return '.godot/exported/133200997/export-'+hashlib.md5(('res://'+k).encode()).hexdigest()+'-'+Path(k).stem+'.scn'
def uid_map(b):
 n,=struct.unpack_from('<I',b);o=4;d={}
 for _ in range(n):
  u,l=struct.unpack_from('<QI',b,o);o+=12;assert 0<u<2**63 and 0<l<=len(b)-o
  k=b[o:o+l].decode();o+=l;assert k.startswith('res://') and k not in d;d[k]=u
 assert o==len(b) and n==len(set(d.values()));return d
def sidecar(b):
 assert b.startswith(b'uid://') and b.endswith(b'\n') and b.count(b'\n')==1
 a='abcdefghijklmnopqrstuvwxy012345678';u=0
 for c in b[6:-1].decode():u=u*34+a.index(c)
 assert 0<u<2**63;return u
def source_proof(project):
 actual={x.relative_to(project).as_posix():row(x.read_bytes()) for x in project.rglob('*') if x.is_file() and '.godot' not in x.relative_to(project).parts}
 assert actual==S,{'changed':[k for k in S if k in actual and S[k]!=actual[k]],'missing':sorted(set(S)-set(actual)),'extra':sorted(set(actual)-set(S))}
 for k in S:
  x=project/k;assert not x.is_symlink()
  if k.endswith(('.gd','.tscn','.tres')):assert not re.search(rb'\b(?:node_ids|id_paths|unique_id|get_node_by_unique_id|find_node_by_unique_id)\b',x.read_bytes()),k
 for k,(name,script) in new_scenes.items():assert (project/k).read_bytes()==expected_scene_text(name,script)
 return True
def load_exact_donor(outer):
 raw=outer.read_bytes();assert row(raw)=={'bytes':63257007,'sha256':'4fdb1f675f1365a247c73577b97a581143acbcb0e4cc8604c6da63e07df6b7fb'}
 with ZipFile(io.BytesIO(raw)) as z:
  assert sorted(z.namelist())==['cache-application.json','reference/reference-audit.json','reference/reference.zip'] and z.testzip() is None
  audit=z.read('reference/reference-audit.json');cache=z.read('cache-application.json');inner=z.read('reference/reference.zip')
 assert H(audit)=='6d3be0be37ab03ab35f6133e0a9140ce29bd413583bc1185a1b1846ecdb059f9' and H(cache)=='96609482a15cd5715caac8ed4e0bbeb46e8a83127efc66668cce76f3f99546c4' and row(inner)=={'bytes':63003076,'sha256':'f6d65ca8dcec8488c75ae070a6a51ad9ba767f8647d8b566ca5641beaa439921'}
 p=json.loads(audit);c=json.loads(cache)
 assert p['source_commit']=='bf74910dd2d521f19d05e86e43055ac3aa2efbea' and p['source_tree']=='cdcab9fd3733479eb9ebcf8e826b56a728265d35' and p['archive']==row(inner)
 assert p['entry_count']==1175 and p['uid_count']==561 and p['exact_other_entries']==1173 and p['uid_raw_exact'] and not p['release_ready'] and not p['publish']
 with ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==57
  files={k:z.read(k) for k in z.namelist()};assert {k:row(v) for k,v in files.items()}==p['files']
 pack=files['index.pck'];assert row(pack)==p['pack']=={'bytes':53996072,'sha256':'06c74f4ef3d18f553798f39b0315c7a98c4ac0fb6c8a4d3524f1e788f337cc79'}
 base,index,t,e=parse(pack);assert len(e)==1175 and {k:row(v) for k,v in e.items()}==p['entries'] and len(uid_map(e[UID]))==561 and sum(k.endswith('.scn') for k in e)==38
 assert len(p['scene_proof'])==36 and c['generated_rows']=={k:p['entries'][k] for k in p['scene_proof']}
 return p,files,pack,base,t,e
def layout(raw,oldraw,t,e,oldbase,oldtable,olde):
 base,index,table,payload=parse(raw);assert base==oldbase and table==t and payload==e
 assert raw[:32]==oldraw[:32] and raw[40:base]==oldraw[40:oldbase]
 assert [k for k in table if k not in ADDS]==list(oldtable)
 assert [k for k in sorted(table,key=lambda k:table[k]['offset']) if k not in NOTICES and k not in ADDS]==[k for k in sorted(oldtable,key=lambda k:oldtable[k]['offset']) if k not in NOTICES]
 cursor=base
 for k in sorted(table,key=lambda k:table[k]['offset']):
  r=table[k];start=base+r['offset'];assert start==align16(cursor) and raw[cursor:start]==bytes(start-cursor);cursor=start+r['size']
 assert index==align16(cursor) and raw[cursor:index]==bytes(index-cursor)
 block,order=contiguous_notice_block(raw,base,table,payload,NOTICES)
 oldblock,oldorder=contiguous_notice_block(oldraw,oldbase,oldtable,olde,NOTICES)
 assert block[1]-block[0]==oldblock[1]-oldblock[0] and all(payload[k]==olde[k] and row(payload[k])==S[k] for k in NOTICES)
 return block,order
def inspect(project,raw,p,oldraw,base,t0,e0,final=False,first=None,require_cache=True):
 source_proof(project);_,_,t,e=parse(raw)
 assert set(e)==set(e0)|ADDS and len(e)==1261,{'missing':sorted((set(e0)|ADDS)-set(e)),'extra':sorted(set(e)-(set(e0)|ADDS))}
 scenes=set(p['scene_proof']);assert len(scenes)==36
 changed={k for k in e0 if e[k]!=e0[k] and k not in scenes};assert changed==GDCS|{UID},sorted(changed)
 old_uid=uid_map(e0[UID]);new_uid=uid_map(e[UID]);delta={'res://'+k:sidecar((project/(k+'.uid')).read_bytes()) for k in P['new_scripts']}
 assert len(old_uid)==561 and len(delta)==41 and set(delta).isdisjoint(old_uid) and set(delta.values()).isdisjoint(old_uid.values()) and len(set(delta.values()))==41 and new_uid==old_uid|delta and len(new_uid)==602
 if require_cache:assert (project/UID).read_bytes()==e[UID]
 assert all(e[g][:4]==b'GDSC' and len(e[g])>16 and e[g]!=e0[g] for g in GDCS)
 for k in P['new_scripts']:
  g=k[:-3]+'.gdc';assert e[g][:4]==b'GDSC' and len(e[g])>16
  assert e[k+'.remap']==('[remap]\n\npath="res://'+g+'"\n').encode()
 ids=[];all_can={};proof={};newproof={}
 for k,b in e.items():
  if not k.endswith('.scn'):continue
  if k in scenes:
   c,f=canonical(expand(b)[0]);old=p['scene_proof'][k]
   assert row(c)==old['canonical'] and all(f[x]==old['field'][x] for x in f if x!='node_ids'),k
   if final:assert b==e0[k] and f==old['field'],k
   all_can[k]=c;ids+=f['node_ids'];proof[k]={'raw':row(b),'canonical':row(c),'field':f}
  elif k in {export_key(s) for s in new_scenes}:
   src=next(s for s in new_scenes if export_key(s)==k);name,script=new_scenes[src]
   c,f,np=prove_new_scene(e0[old_template],b,old_uid,new_uid,old_root,old_script,name,script,(project/src).read_bytes())
   assert e[src+'.remap']==('[remap]\n\npath="res://'+k+'"\n').encode()
   all_can[k]=c;ids+=f['node_ids'];newproof[k]=np
  else:
   assert b==e0[k];all_can[k]=expand(b)[0]
 assert len(ids)==96 and len(set(ids))==96 and len(proof)==36 and len(newproof)==2 and len(all_can)==40
 block,order=layout(raw,oldraw,t,e,base,t0,e0)
 hits=[]
 if final:
  assert first is not None
  assert first[UID]==e[UID] and all(e[k]==first[k] for k in ADDS|GDCS)
  for i in ids:
   needle=struct.pack('<I',i)
   for k,c in all_can.items():assert needle not in c,('scene id reference',k,i)
   for k,b in e.items():
    if k.endswith('.scn'):continue
    hit=b.find(needle)
    if hit>=0:
     assert k.endswith('.ctex') and k in e0 and b==e0[k],('possible scene id reference',k,i)
     hits.append({'id':i,'path':k,'offset':hit})
  old_ids={i for k in scenes for i in proof[k]['field']['node_ids']}
  sort_hit=lambda x:(x['id'],x['path'],x['offset'])
  assert sorted((x for x in hits if x['id'] in old_ids),key=sort_hit)==sorted(p['incidental_exact_texture_hits'],key=sort_hit)
  assert {k for k in e0 if e[k]!=e0[k]}==GDCS|{UID} and sum(k.endswith('.scn') for k in e)==40
 return e,proof,newproof,hits,block,order
def apply_old_cache(project,first,donor,receipt):
 p,files,oldraw,base,t,e=load_exact_donor(donor);raw=first.read_bytes();f,proof,newproof,_,_,_=inspect(project,raw,p,oldraw,base,t,e)
 cache=project/'.godot/exported/133200997/file_cache';assert cache.is_file() and not cache.is_symlink()
 before=row(cache.read_bytes());known=set();scenes=set(proof);newset=set(newproof)
 for line in cache.read_text().splitlines():
  src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and src.endswith('.tscn') and dest.startswith('res://.godot/exported/133200997/')
  src=src.removeprefix('res://');dest=dest.removeprefix('res://')
  assert src in S and dest in scenes|newset and dest not in known
  assert hashlib.md5((project/src).read_bytes()).hexdigest()==md5 and int((project/src).stat().st_mtime)==int(stamp)
  known.add(dest)
 exported={k for k in scenes if k.startswith('.godot/exported/')};imported=scenes-exported
 assert len(exported)==10 and len(imported)==26 and known==exported|newset
 for k in scenes|newset:
  x=project/k;assert x.is_file() and not x.is_symlink() and x.read_bytes()==f[k]
 for k in scenes:
  x=project/k
  if x.read_bytes()!=e[k]:x.write_bytes(e[k])
  assert x.read_bytes()==e[k]
 for k in newset:assert (project/k).read_bytes()==f[k] # new genuine first exporter bytes; never overwrite
 assert row(cache.read_bytes())==before;source_proof(project)
 receipt.write_text(json.dumps({'first_pack':row(raw),'old_generated_rows':{k:row(e[k]) for k in sorted(scenes)},'new_generated_rows':{k:row(f[k]) for k in sorted(newset)},'new_scene_proof':newproof,'uid':row(f[UID]),'source_manifest_sha256':P['source_manifest_sha256'],'file_cache_unchanged':before,'cross_run_new_scene_raw_identity_claim':False,'publish':False},sort_keys=True,indent=2)+'\n')
def final_audit(project,first,second,donor,receipt,out):
 p,files,oldraw,base,t,e=load_exact_donor(donor);f=parse(first.read_bytes())[-1];raw=second.read_bytes()
 a,proof,newproof,hits,block,order=inspect(project,raw,p,oldraw,base,t,e,True,f)
 c=json.loads(receipt.read_bytes());assert c['first_pack']==row(first.read_bytes()) and c['old_generated_rows']=={k:row(a[k]) for k in proof} and c['new_generated_rows']=={k:row(a[k]) for k in newproof} and c['new_scene_proof']==newproof and c['uid']==row(a[UID])
 for k in set(proof)|set(newproof):assert (project/k).read_bytes()==a[k]
 assert not any('observer' in k.lower() or 'actual.gd' in k or 'actual.gdc' in k or 'web_qa/' in k or '/tests/' in k.lower() for k in a)
 result={'scope':'actual official Regional Product two exports only; old generated caches byte exact, new genuine first-export raw retained; no public','pack':row(raw),'prior_pack':p['pack'],'entry_count':len(a),'added_entries':sorted(ADDS),'changed_old_non_scene':sorted(GDCS|{UID}),'exact_other_old_entries':1171,'old_scene_count':38,'new_scene_count':2,'old_scene_proof':proof,'new_scene_proof':newproof,'uid_count':602,'old_uid_exact_plus41':True,'new_scene_first_second_raw_exact':True,'new_scene_cross_run_raw_exact':False,'incidental_exact_texture_hits':hits,'notice_block':block,'notice_order':order,'entries':{k:row(b) for k,b in a.items()},'publish':False}
 out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
def safe(k):
 p=Path(k);assert not p.is_absolute() and '..' not in p.parts and '\\' not in k;return p
def git(p,*a):return subprocess.check_output(['git','-C',str(p),*a])
def stage(repo,p):
 assert not p.exists() and git(repo,'rev-parse','HEAD').decode().strip()==P['source_commit'] and git(repo,'rev-parse','HEAD^{tree}').decode().strip()==P['source_tree']
 objects={}
 for l in git(repo,'ls-tree','-r','-z','HEAD').split(b'\0'):
  if l:
   t,k=l.split(b'\t',1);objects[k.decode()]=t.decode().split()
 p.mkdir()
 for k,v in sorted(S.items()):
  mode,typ,sha=objects['rebuild/'+k];assert mode=='100644' and typ=='blob'
  b=git(repo,'cat-file','blob',sha);assert row(b)==v,k
  x=p/safe(k);x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(b)
 source_proof(p)

if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='donor-proof':p,*_=load_exact_donor(Path(sys.argv[2]));print('actual exact donor PASS',p['pack'])
 elif cmd=='source-proof':source_proof(Path(sys.argv[2]));print('exact runtime source closure PASS')
 elif cmd=='apply-old-cache':apply_old_cache(*map(Path,sys.argv[2:]))
 elif cmd=='final-audit':final_audit(*map(Path,sys.argv[2:]))
 else:raise SystemExit(2)
