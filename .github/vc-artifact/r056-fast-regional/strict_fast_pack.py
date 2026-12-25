"""Future fast Regional official artifact-only proof. No PCK editing.
Requires exact source pin manifest and actual first clean engine export."""
import sys,json,struct,re,base64,zlib,subprocess,hashlib
from pathlib import Path
from fast_donor_proof import load_exact_donor,uid_map,parse,row,H,align16,KNOWN_NOTICE_PATHS,contiguous_notice_block,expand,canonical
D=Path(__file__).resolve().parent
UID='.godot/uid_cache.bin';NOTICES=tuple(sorted(set(KNOWN_NOTICE_PATHS)|{'art/settlement/GUARDED-HALF-TIMBERED-CREDITS.txt'}))
def load_config():
 global P,S,GDCS,ADDS,HELPER
 P=json.loads((D/'pins.json').read_bytes())
 if 'source_parts' in P:data=zlib.decompress(base64.b85decode(b''.join((D/f'source.part-{i:02d}').read_bytes() for i in range(P['source_parts']))))
 else:data=(D/'source-manifest.json').read_bytes()
 assert H(data)==P['source_manifest_sha256'];S=json.loads(data);assert len(S)==1267
 HELPER=P['new_helper'];assert HELPER.endswith('.gd') and HELPER in S and HELPER+'.uid' in S
 GDCS={P['changed_checkpoint'].removesuffix('.gd')+'.gdc'};ADDS={HELPER.removesuffix('.gd')+'.gdc',HELPER+'.remap'}
 assert P['changed_checkpoint'] in S and len(P['source14_closure'])==14 and all(S[k]['sha256']==v for k,v in P['source14_closure'].items())
def sidecar(b):
 assert b.startswith(b'uid://') and b.endswith(b'\n') and b.count(b'\n')==1
 a='abcdefghijklmnopqrstuvwxy012345678';u=0
 for c in b[6:-1].decode():u=u*34+a.index(c)
 assert 0<u<2**63;return u
def safe(k):
 p=Path(k);assert not p.is_absolute() and '..' not in p.parts and '\\' not in k;return p
def source_proof(project):
 actual={x.relative_to(project).as_posix():row(x.read_bytes()) for x in project.rglob('*') if x.is_file() and '.godot' not in x.relative_to(project).parts}
 assert actual==S,{'changed':[k for k in S if k in actual and S[k]!=actual[k]],'missing':sorted(set(S)-set(actual)),'extra':sorted(set(actual)-set(S))}
 for k in S:
  x=project/safe(k);assert not x.is_symlink()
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
  mode,typ,sha=objects['rebuild/'+k];assert mode=='100644' and typ=='blob'
  b=git(repo,'cat-file','blob',sha);assert row(b)==v,k
  x=p/safe(k);x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(b)
 source_proof(p)
def layout(raw,oldraw,t,e,oldbase,oldtable,olde):
 base,index,table,payload=parse(raw);assert base==oldbase and table==t and payload==e
 assert raw[:32]==oldraw[:32] and raw[40:base]==oldraw[40:oldbase]
 assert [k for k in table if k not in ADDS]==list(oldtable)
 assert [k for k in sorted(table,key=lambda k:table[k]['offset']) if k not in NOTICES and k not in ADDS]==[k for k in sorted(oldtable,key=lambda k:oldtable[k]['offset']) if k not in NOTICES]
 cursor=base
 for k in sorted(table,key=lambda k:table[k]['offset']):
  r=table[k];start=base+r['offset'];assert start==align16(cursor) and raw[cursor:start]==bytes(start-cursor);cursor=start+r['size']
 assert index==align16(cursor) and raw[cursor:index]==bytes(index-cursor)
 block,order=contiguous_notice_block(raw,base,table,payload,NOTICES);oldblock,_=contiguous_notice_block(oldraw,oldbase,oldtable,olde,NOTICES)
 assert block[1]-block[0]==oldblock[1]-oldblock[0] and all(payload[k]==olde[k] and row(payload[k])==S[k] for k in NOTICES)
 return block,order
def inspect(project,raw,p,oldraw,base,t0,e0,prior_scene,final=False,first=None,require_cache=True):
 source_proof(project);_,_,t,e=parse(raw);assert set(e)==set(e0)|ADDS and len(e)==1263,{'missing':sorted((set(e0)|ADDS)-set(e)),'extra':sorted(set(e)-(set(e0)|ADDS))}
 scenes=set(prior_scene);assert len(scenes)==38
 changed={k for k in e0 if e[k]!=e0[k] and k not in scenes};assert changed==GDCS|{UID},sorted(changed)
 old_uid=uid_map(e0[UID]);new_uid=uid_map(e[UID]);u=sidecar((project/(HELPER+'.uid')).read_bytes());delta={'res://'+HELPER:u}
 assert len(old_uid)==602 and set(delta).isdisjoint(old_uid) and u not in old_uid.values() and new_uid==old_uid|delta and len(new_uid)==603
 if require_cache:assert (project/UID).read_bytes()==e[UID]
 assert all(e[g][:4]==b'GDSC' and len(e[g])>16 and e[g]!=e0[g] for g in GDCS)
 g=HELPER.removesuffix('.gd')+'.gdc';assert e[g][:4]==b'GDSC' and len(e[g])>16 and e[HELPER+'.remap']==('[remap]\n\npath="res://'+g+'"\n').encode()
 ids=[];all_can={};proof={}
 for k,b in e.items():
  if not k.endswith('.scn'):continue
  if k in scenes:
   c,f=canonical(expand(b)[0]);old=prior_scene[k]
   assert row(c)==old['canonical'] and all(f[x]==old['field'][x] for x in f if x!='node_ids'),k
   if final:assert b==e0[k] and f==old['field'],k
   all_can[k]=c;ids+=f['node_ids'];proof[k]={'raw':row(b),'canonical':row(c),'field':f}
  else:assert b==e0[k];all_can[k]=expand(b)[0]
 assert len(ids)==len(set(ids))==96 and len(proof)==38 and len(all_can)==40
 block,order=layout(raw,oldraw,t,e,base,t0,e0);hits=[]
 if final:
  assert first is not None and first[UID]==e[UID] and all(e[k]==first[k] for k in ADDS|GDCS)
  for i in ids:
   needle=struct.pack('<I',i)
   for k,c in all_can.items():assert needle not in c,('scene id reference',k,i)
   for k,b in e.items():
    if k.endswith('.scn'):continue
    hit=b.find(needle)
    if hit>=0:
     assert k.endswith('.ctex') and k in e0 and b==e0[k],('possible scene id reference',k,i)
     hits.append({'id':i,'path':k,'offset':hit})
  sh=lambda x:(x['id'],x['path'],x['offset']);assert sorted(hits,key=sh)==sorted(p['incidental_exact_texture_hits'],key=sh)
  assert {k for k in e0 if e[k]!=e0[k]}==GDCS|{UID}
 assert not any('observer' in k.lower() or 'actual.gd' in k or 'actual.gdc' in k or 'web_qa/' in k or '/tests/' in k.lower() for k in e)
 return e,proof,hits,block,order
def apply_old_cache(project,first,donor,receipt):
 p,files,oldraw,base,t,e,scene=load_exact_donor(donor);raw=first.read_bytes();f,proof,_,_,_=inspect(project,raw,p,oldraw,base,t,e,scene)
 cache=project/'.godot/exported/133200997/file_cache';assert cache.is_file() and not cache.is_symlink()
 before=row(cache.read_bytes());known=set();scenes=set(proof)
 for line in cache.read_text().splitlines():
  src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and src.endswith('.tscn') and dest.startswith('res://.godot/exported/133200997/')
  src=src.removeprefix('res://');dest=dest.removeprefix('res://')
  assert src in S and dest in scenes and dest not in known
  assert hashlib.md5((project/src).read_bytes()).hexdigest()==md5 and int((project/src).stat().st_mtime)==int(stamp)
  known.add(dest)
 exported={k for k in scenes if k.startswith('.godot/exported/')};assert len(exported)==12 and len(scenes-exported)==26 and known==exported
 for k in scenes:
  x=project/k;assert x.is_file() and not x.is_symlink() and x.read_bytes()==f[k]
  if x.read_bytes()!=e[k]:x.write_bytes(e[k])
  assert x.read_bytes()==e[k]
 assert row(cache.read_bytes())==before;source_proof(project)
 receipt.write_text(json.dumps({'first_pack':row(raw),'generated_rows':{k:row(e[k]) for k in sorted(scenes)},'first_changed_and_added_rows':{k:row(f[k]) for k in sorted(GDCS|ADDS|{UID})},'source_manifest_sha256':P['source_manifest_sha256'],'file_cache_unchanged':before,'publish':False},sort_keys=True,indent=2)+'\n')
def final_audit(project,first,second,donor,receipt,out):
 p,files,oldraw,base,t,e,scene=load_exact_donor(donor);f=parse(first.read_bytes())[-1];raw=second.read_bytes()
 a,proof,hits,block,order=inspect(project,raw,p,oldraw,base,t,e,scene,True,f)
 c=json.loads(receipt.read_bytes());assert c['first_pack']==row(first.read_bytes()) and c['generated_rows']=={k:row(a[k]) for k in proof} and c['first_changed_and_added_rows']=={k:row(a[k]) for k in sorted(GDCS|ADDS|{UID})}
 for k in proof:assert (project/k).read_bytes()==a[k]
 result={'scope':'actual fast Regional two exports; unchanged 40 scenes, save wire unchanged per separately qualified actual tests; no public','pack':row(raw),'prior_pack':p['pack'],'entry_count':len(a),'added_entries':sorted(ADDS),'changed_old_non_scene':sorted(GDCS|{UID}),'exact_other_old_entries':1259,'scene_count':40,'scene_proof':proof,'uid_count':603,'old_uid_exact_plus1':True,'changed_and_added_first_second_raw_exact':True,'incidental_exact_texture_hits':hits,'notice_block':block,'notice_order':order,'entries':{k:row(b) for k,b in a.items()},'publish':False}
 out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='donor-proof':p,*_=load_exact_donor(Path(sys.argv[2]));print('actual exact donor PASS',p['pack'])
 else:
  load_config()
  if cmd=='stage':stage(*map(Path,sys.argv[2:]))
  elif cmd=='source-proof':source_proof(Path(sys.argv[2]));print('exact source closure PASS')
  elif cmd=='apply-old-cache':apply_old_cache(*map(Path,sys.argv[2:]))
  elif cmd=='final-audit':final_audit(*map(Path,sys.argv[2:]))
  else:raise SystemExit(2)
