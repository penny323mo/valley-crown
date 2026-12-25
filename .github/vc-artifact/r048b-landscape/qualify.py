#!/usr/bin/env python3
"""R048b coherent landscape exact current bounded product. Fresh changed title and new licensed imported house; only 34 independently equivalent old generated scenes reused.
Never writes/modifies a PCK, no deployment, no synthetic proof."""
import hashlib,json,struct,sys,base64,zlib,subprocess,zipfile,stat,re,io
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'r025-guarded'))
from notice_container import parse,row,H,align16,KNOWN_NOTICE_PATHS,contiguous_notice_block
from scene_fields import expand,canonical
N=json.loads((D/'pins.json').read_bytes())
data=zlib.decompress(base64.b85decode(b''.join((D/f'source.part-{i:02d}').read_bytes() for i in range(N['source_parts']))))
assert H(data)==N['source_manifest_sha256'];S=json.loads(data);assert len(S)==N['source_count']==1175
ROOTS=N['new_scripts']
SCENE_SOURCE='frontier_v9_pocket_bounded_haul_title.tscn'
SCENE='.godot/exported/133200997/export-'+hashlib.md5(('res://'+SCENE_SOURCE).encode()).hexdigest()+'-frontier_v9_pocket_bounded_haul_title.scn'
OLD_SCRIPT='res://frontier_v9_console_district_d_lens_view.gd'
NEW_SCRIPT='res://frontier_v9_bounded_coherent_landscape_view.gd'
UID='.godot/uid_cache.bin'
SHADER=N['new_shader'];NOTICE=N['new_notice'];CREDITS='art/ASSET-CREDITS.md'
IMPORTS=N['new_imports'];IMPORT_DESTS={r['dest'] for r in IMPORTS.values()}
NEW_HOUSE=next(r['dest'] for r in IMPORTS.values() if r['dest'].endswith('.scn'))
GDC={root+'.gdc' for root in ROOTS}
ADDS={x for root in ROOTS for x in (root+'.gd.remap',root+'.gdc')}|{SHADER,NOTICE}|set(IMPORTS)|IMPORT_DESTS
NOTICES=tuple(sorted(set(KNOWN_NOTICE_PATHS)|{NOTICE}))
assert len(ROOTS)==6 and len(IMPORTS)==12 and len(IMPORT_DESTS)==12 and len(ADDS)==38 and len(NOTICES)==21 and all(root+'.gd' in S and root+'.gd.uid' in S for root in ROOTS)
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
def safe(k):
 p=Path(k);assert not p.is_absolute() and '..' not in p.parts and '\\' not in k;return p
def git(p,*a):return subprocess.check_output(['git','-C',str(p),*a])
def verify_source(p):
 actual={x.relative_to(p).as_posix():row(x.read_bytes()) for x in p.rglob('*') if x.is_file() and '.godot' not in x.relative_to(p).parts}
 assert actual==S,{'changed':[k for k in S if k in actual and S[k]!=actual[k]],'missing':sorted(set(S)-set(actual)),'extra':sorted(set(actual)-set(S))}
 pat=re.compile(rb'\b(?:node_ids|id_paths|unique_id|get_node_by_unique_id|find_node_by_unique_id)\b')
 for k in S:
  x=p/safe(k);assert not x.is_symlink()
  if k.endswith(('.gd','.tscn','.tres')):assert not pat.search(x.read_bytes()),k
 assert (p/SCENE_SOURCE).read_text().count(NEW_SCRIPT)==1 and OLD_SCRIPT not in (p/SCENE_SOURCE).read_text()
def stage(repo,p):
 assert not p.exists() and git(repo,'rev-parse','HEAD').decode().strip()==N['source_commit'] and git(repo,'rev-parse','HEAD^{tree}').decode().strip()==N['source_tree']
 objects={}
 for l in git(repo,'ls-tree','-r','-z','HEAD').split(b'\0'):
  if l:
   t,k=l.split(b'\t',1);objects[k.decode()]=t.decode().split()
 p.mkdir()
 for k,v in sorted(S.items()):
  mode,typ,sha=objects['rebuild/'+k];assert mode=='100644' and typ=='blob'
  b=git(repo,'cat-file','blob',sha);assert row(b)==v,k
  x=p/safe(k);x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(b)
 verify_source(p)
def load_donor(f):
 assert row(f.read_bytes())==N['donor_outer']
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','reference/reference-audit.json','reference/reference.zip']
  audit=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip');cache=z.read('cache-application.json')
 assert row(inner)==N['donor_inner'] and H(audit)==N['donor_audit_sha256'] and H(cache)==N['donor_cache_sha256']
 p=json.loads(audit);c=json.loads(cache)
 assert p['source_commit']==N['donor_source_commit'] and p['source_tree']==N['donor_source_tree'] and p['pack']==N['donor_pack'] and p['entry_count']==1131 and p['uid_count']==539 and not p['release_ready'] and not p['publish']
 assert len(c['generated_rows'])==35 and c['generated_rows']=={k:p['entries'][k] for k in p['scene_proof']}
 assert p['changed_old_non_scene']==['frontier_v9_console_district_d_lens_view.gdc'] and p['added_entries']==[] and p['exact_other_entries']==1130
 assert c['uid']==p['entries'][UID] and c['changed_gdc']=={k:p['entries'][k] for k in p['changed_old_non_scene']}
 with zipfile.ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==56 and len(set(z.namelist()))==56
  files={k:z.read(k) for k in z.namelist()};assert {k:row(b) for k,b in files.items()}==p['files']
 raw=files['index.pck'];assert row(raw)==p['pack']
 base,index,t,e=parse(raw);assert len(e)==1131 and {k:row(v) for k,v in e.items()}==p['entries']
 assert len(p['scene_proof'])==35 and SCENE in p['scene_proof'] and sum(k.endswith('.scn') for k in e)==37
 assert len(uid_map(e[UID]))==539
 return p,files,raw,base,index,t,e
def packed_string(s):
 b=s.encode()+b'\0';return struct.pack('<I',len(b))+b
def changed_scene(b,old_blob,old_uid,new_uid):
 old_full,_=expand(old_blob);old,of=canonical(old_full)
 full,storage=expand(b);actual,nf=canonical(full)
 assert of['node_count']==nf['node_count']==1
 marker1=packed_string(OLD_SCRIPT)+struct.pack('<Q',old_uid[OLD_SCRIPT]);marker2=packed_string(NEW_SCRIPT)+struct.pack('<Q',new_uid[NEW_SCRIPT])
 assert old.count(marker1)==1 and actual.count(marker2)==1
 expected=old.replace(marker1,marker2,1)
 old_label=re.findall(rb'local://PackedScene_[a-z0-9]{5}\x00',expected);new_label=re.findall(rb'local://PackedScene_[a-z0-9]{5}\x00',actual)
 assert len(old_label)==len(new_label)==1 and expected.count(old_label[0])==actual.count(new_label[0])==1
 expected=expected.replace(old_label[0],new_label[0],1)
 at=expected.index(new_label[0])+len(new_label[0]);old_at=old.index(old_label[0])+len(old_label[0])
 off,=struct.unpack_from('<Q',old,old_at);assert off==old_at+8
 new_off,=struct.unpack_from('<Q',actual,at);assert new_off==at+8
 expected=expected[:at]+struct.pack('<Q',new_off)+expected[at+8:]
 assert expected.count(packed_string('PocketTitleHeroPreview'))==actual.count(packed_string('PocketTitleHeroPreview'))==1
 assert expected==actual,{'expected':row(expected),'actual':row(actual)}
 return actual,nf,{'raw':row(b),'expanded':row(full),'canonical':row(actual),'field':nf,'storage':storage,'only_exact_new_script_uid_and_relocated_internal_resource':True}
def layout(raw,oldraw,t,e,oldbase,oldtable,olde):
 base,index,table,payload=parse(raw);assert base==oldbase and table==t and payload==e
 assert raw[:32]==oldraw[:32] and raw[40:base]==oldraw[40:oldbase]
 assert [k for k in table if k not in ADDS]==list(oldtable)
 assert [k for k in sorted(table,key=lambda k:table[k]['offset']) if k not in KNOWN_NOTICE_PATHS and k not in ADDS]==[k for k in sorted(oldtable,key=lambda k:oldtable[k]['offset']) if k not in KNOWN_NOTICE_PATHS]
 cursor=base
 for k in sorted(table,key=lambda k:table[k]['offset']):
  r=table[k];start=base+r['offset'];assert start==align16(cursor) and raw[cursor:start]==bytes(start-cursor);cursor=start+r['size']
 assert index==align16(cursor) and raw[cursor:index]==bytes(index-cursor)
 block,order=contiguous_notice_block(raw,base,table,payload,NOTICES)
 oldblock,oldorder=contiguous_notice_block(oldraw,oldbase,oldtable,olde,KNOWN_NOTICE_PATHS)
 assert all(row(payload[k])==S[k] for k in NOTICES)
 assert all(payload[k]==olde[k] for k in KNOWN_NOTICE_PATHS if k!=CREDITS)
 assert block[1]-block[0]==sum(align16(len(payload[k])) for k in NOTICES)
 assert oldblock[1]-oldblock[0]==sum(align16(len(olde[k])) for k in KNOWN_NOTICE_PATHS)
 return block,order
def inspect(project,raw,p,oldraw,base,t0,e0,final,require_cache=True):
 _,_,t,e=parse(raw);assert set(e)==set(e0)|ADDS and len(e)==N['entry_count']==1169,{'missing':sorted((set(e0)|ADDS)-set(e)),'extra':sorted(set(e)-(set(e0)|ADDS))}
 scenes=set(p['scene_proof']);reuse=scenes-{SCENE};assert len(reuse)==34
 changed={k for k in e0 if e[k]!=e0[k] and k not in scenes};assert changed=={UID,CREDITS},sorted(changed)
 old_uid=uid_map(e0[UID])
 expected=dict(old_uid)
 new_uids={'res://'+root+'.gd':sidecar((project/(root+'.gd.uid')).read_bytes()) for root in ROOTS}
 new_uids['res://'+SHADER]=sidecar((project/(SHADER+'.uid')).read_bytes())
 for r in IMPORTS.values():new_uids['res://'+r['source']]=sidecar((r['uid']+'\n').encode())
 assert len(new_uids)==19 and not (set(expected)&set(new_uids))
 expected.update(new_uids)
 assert len(expected)==N['uid_count']==558 and uid_map(e[UID])==expected
 if require_cache:assert (project/UID).read_bytes()==e[UID]
 assert e[SCENE_SOURCE+'.remap']==e0[SCENE_SOURCE+'.remap']==('[remap]\n\npath="res://'+SCENE+'"\n').encode()
 for root in ROOTS:
  assert e[root+'.gd.remap']==('[remap]\n\npath="res://'+root+'.gdc"\n').encode()
  assert e[root+'.gdc'][:4]==b'GDSC' and len(e[root+'.gdc'])>16
 assert e[SHADER]==(project/SHADER).read_bytes() and row(e[SHADER])==S[SHADER]
 assert e[NOTICE]==(project/NOTICE).read_bytes() and row(e[NOTICE])==S[NOTICE]
 assert e[CREDITS]==(project/CREDITS).read_bytes() and row(e[CREDITS])==S[CREDITS]
 for name,r in IMPORTS.items():
  src=(project/name).read_bytes();prefix=src.split(b'\n[deps]')[0]+b'\0'
  assert row(prefix)==r['packed_import'] and e[name]==prefix,name
  assert r['dest'] in e and (project/r['dest']).read_bytes()==e[r['dest']],r['dest']
  if r['dest'].endswith('.ctex'):assert row(e[r['dest']])==r['payload'],r['dest']
 ids=[];all_can={};proof={}
 for k,b in e.items():
  if not k.endswith('.scn'):continue
  if k==SCENE:
   c,field,record=changed_scene(b,e0[SCENE],old_uid,expected)
   proof[k]=record;all_can[k]=c;ids+=field['node_ids'];continue
  if k==NEW_HOUSE:
   full,storage=expand(b);c,field=canonical(full)
   r=next(v for v in IMPORTS.values() if v['dest']==k)
   assert row(c)==r['canonical'] and {x:v for x,v in field.items() if x!='node_ids'}==r['field'],k
   proof[k]={'raw':row(b),'canonical':row(c),'field':field,'storage':storage,'exact_native_import_canonical':True}
   all_can[k]=c;ids+=field['node_ids'];continue
  if k not in scenes:
   assert b==e0[k];all_can[k]=expand(b)[0];continue
  c,field=canonical(expand(b)[0]);old=p['scene_proof'][k]
  assert row(c)==old['canonical'] and all(field[x]==old['field'][x] for x in field if x!='node_ids'),k
  if final:assert b==e0[k] and field==old['field'],k
  all_can[k]=c;ids+=field['node_ids'];proof[k]={'raw':row(b),'canonical':row(c),'field':field}
 assert len(ids)==94 and len(set(ids))==94 and len(proof)==36 and len(all_can)==38
 block,order=layout(raw,oldraw,t,e,base,t0,e0)
 incidental=[]
 if final:
  pinned_textures={r['dest'] for r in IMPORTS.values() if r['dest'].endswith('.ctex')}
  for i in ids:
   needle=struct.pack('<I',i)
   for k,c in all_can.items():assert needle not in c,('scene id reference',k,i)
   for k,b in e.items():
    if k.endswith('.scn'):continue
    hit=b.find(needle)
    if hit>=0:
     assert k.endswith('.ctex') and ((k in e0 and b==e0[k]) or k in pinned_textures),('possible scene id reference',k,i)
     incidental.append({'id':i,'path':k,'offset':hit})
  new_ids=set(proof[SCENE]['field']['node_ids']+proof[NEW_HOUSE]['field']['node_ids']);old_ids=set(p['scene_proof'][SCENE]['field']['node_ids'])
  order_hit=lambda x:(x['id'],x['path'],x['offset'])
  assert sorted([i for i in incidental if i['id'] not in new_ids and i['path'] in e0],key=order_hit)==sorted([i for i in p['incidental_exact_texture_hits'] if i['id'] not in old_ids],key=order_hit)
  assert {k for k in e0 if e[k]!=e0[k]}=={UID,SCENE,CREDITS}
 return e,t,proof,incidental,block,order

def apply_donor(project,first,donor,receipt):
 verify_source(project);p,files,oldraw,base,index,t,e=load_donor(donor)
 fresh=first.read_bytes();f,_,proof,_,_,_=inspect(project,fresh,p,oldraw,base,t,e,False)
 cache=project/'.godot/exported/133200997/file_cache';assert cache.is_file() and not cache.is_symlink()
 before=row(cache.read_bytes());known=set();scenes=set(p['scene_proof']);reuse=scenes-{SCENE};assert len(reuse)==34
 for line in cache.read_text().splitlines():
  src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and src.endswith('.tscn') and dest.startswith('res://.godot/exported/133200997/')
  src=src.removeprefix('res://');dest=dest.removeprefix('res://')
  assert src in S and dest in scenes and dest not in known
  assert hashlib.md5((project/src).read_bytes()).hexdigest()==md5 and int((project/src).stat().st_mtime)==int(stamp)
  if dest==SCENE:assert src==SCENE_SOURCE
  known.add(dest)
 # Godot export file_cache indexes generated source .tscn rows only.
 # Every imported GLB/GLTF SCN remains independently exact checked above/below.
 exported={k for k in scenes if k.startswith('.godot/exported/')}
 imported=scenes-exported
 assert len(exported)==10 and len(imported)==25 and all(k.startswith('.godot/imported/') for k in imported)
 assert known==exported,{'missing_exported':sorted(exported-known),'unexpected_exported':sorted(known-exported)}
 for k in scenes:
  x=project/safe(k);assert x.is_file() and not x.is_symlink() and x.read_bytes()==f[k]
  if k in reuse:assert row(e[k])==p['entries'][k]
 for k in reuse:
  x=project/safe(k)
  if x.read_bytes()!=e[k]:x.write_bytes(e[k])
  assert x.read_bytes()==e[k]
 assert (project/SCENE).read_bytes()==f[SCENE] and (project/NEW_HOUSE).read_bytes()==f[NEW_HOUSE] and row(cache.read_bytes())==before;verify_source(project)
 receipt.write_text(json.dumps({'scope':'fresh official import and first export, 34 exact unchanged R047 generated scenes; changed bounded title and genuine imported house remain fresh','first_pack':row(fresh),'generated_rows':{k:row(e[k]) for k in sorted(reuse)},'fresh_changed_scene':proof[SCENE],'fresh_house_scene':proof[NEW_HOUSE],'new_uid':row(f[UID]),'added_entries_bytes':{k:row(f[k]) for k in sorted(ADDS)},'prior_artifact':N['donor_artifact_id'],'prior_pack':p['pack'],'file_cache_unchanged':before,'first_scene_canonical_exact':True,'publish':False},sort_keys=True,indent=2)+'\n')
def audit(project,official,donor,cache_receipt,out):
 verify_source(project);p,files,oldraw,base,index,t,e=load_donor(donor)
 raw=(official/'index.pck').read_bytes();a,_,proof,hits,block,order=inspect(project,raw,p,oldraw,base,t,e,True)
 cached=json.loads(cache_receipt.read_bytes());reuse=set(proof)-{SCENE,NEW_HOUSE}
 assert cached['added_entries_bytes']=={k:row(a[k]) for k in sorted(ADDS)} and cached['generated_rows']=={k:row(a[k]) for k in sorted(reuse)} and cached['prior_artifact']==N['donor_artifact_id']
 assert cached['fresh_changed_scene']==proof[SCENE] and cached['fresh_house_scene']==proof[NEW_HOUSE] and cached['new_uid']==row(a[UID]) and (project/SCENE).read_bytes()==a[SCENE] and (project/NEW_HOUSE).read_bytes()==a[NEW_HOUSE]
 for k in proof:assert (project/k).read_bytes()==a[k]
 assert not any('observer' in k.lower() or 'actual.gd' in k or 'actual.gdc' in k or 'web_qa/' in k or '/tests/' in k.lower() for k in a)
 assert not out.exists();out.mkdir();site=out/'site';site.mkdir()
 official_names=set(x.name for x in official.iterdir() if x.is_file());assert official_names==set(N['official_runtime_names'])
 for k in official_names-{'index.html','index.pck'}:assert (official/k).read_bytes()==files[k],k
 pat=re.compile(r'const GODOT_CONFIG = (\{[^\n]*\});')
 txt=(official/'index.html').read_text();cfgs=pat.findall(txt);assert len(cfgs)==1
 cfg=json.loads(cfgs[0]);assert H(pat.sub('const GODOT_CONFIG = CONFIG;',txt).encode())==N['official_shell_normalized_sha256']
 assert cfg==N['official_shell_config']|{'fileSizes':{'index.pck':len(raw),'index.wasm':len(files['index.wasm'])}}
 shells={}
 for k,b in files.items():
  if k=='index.pck':b=raw
  elif k in p['shells']:
   old=b.decode();oc=json.loads(pat.findall(old)[0]);assert oc['persistentPaths']==[] and oc['args']==p['shells'][k]['args']
   nc=oc|{'fileSizes':cfg['fileSizes']};new=pat.sub('const GODOT_CONFIG = '+json.dumps(nc,separators=(',',':'))+';',old)
   assert pat.findall(new)==[json.dumps(nc,separators=(',',':'))] and pat.sub('const GODOT_CONFIG = '+json.dumps(oc,separators=(',',':'))+';',new)==old and H(old.encode())==p['shells'][k]['sha256']
   b=new.encode();shells[k]={'args':oc['args'],'persistentPaths':[],'same_pck_sha256':H(raw),'sha256':H(b)}
  elif k=='licenses/'+CREDITS:b=(project/CREDITS).read_bytes();assert row(b)==S[CREDITS]
  elif k.startswith('licenses/'):assert row(b)==S[k.removeprefix('licenses/')]
  dest=site/safe(k);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 assert len(shells)==12 and set(shells)==set(p['shells'])
 notice_path='licenses/'+NOTICE;dest=site/safe(notice_path);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((project/NOTICE).read_bytes())
 rows={k:row((site/k).read_bytes()) for k in set(files)|{notice_path}};assert len(rows)==57 and row((site/notice_path).read_bytes())==S[NOTICE] and all(rows[k]==p['files'][k] for k in rows if k not in {'index.pck','licenses/'+CREDITS,notice_path} and k not in shells)
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(rows):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,25,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   zz.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert zz.testzip() is None and {k:row(zz.read(k)) for k in zz.namelist()}==rows
 report={'scope':'R048b current bounded coherent landscape only; fresh official import and first export, second official export with 34 exact unchanged R047 generated scene donors; changed existing bounded title and new actual licensed house retained fresh; artifact only','source_commit':N['source_commit'],'source_tree':N['source_tree'],'source_count':1175,'entry_count':1169,'uid_count':558,'pack':row(raw),'prior_pack':p['pack'],'added_entries':sorted(ADDS),'changed_old_non_scene':[UID,CREDITS],'changed_existing_scene_key':SCENE,'new_scene_key':NEW_HOUSE,'new_gdc':{k:row(a[k]) for k in sorted(GDC)},'new_imports':IMPORTS,'exact_other_entries':1128,'scene_proof':proof,'scene_donor_artifact':N['donor_artifact_id'],'scene_cache_receipt_sha256':H(cache_receipt.read_bytes()),'incidental_exact_texture_hits':hits,'notice_block':block,'notice_order':order,'entries':{k:row(b) for k,b in a.items()},'shells':shells,'files':rows,'archive':row(z.read_bytes()),'native_product_proof_index_sha256':N['native_product_proof_index_sha256'],'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print('R048b exact coherent landscape scoped private reference',report['pack'],report['archive'])
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='verify-source':verify_source(Path(sys.argv[2]))
 elif cmd=='apply-donor':apply_donor(*map(Path,sys.argv[2:]))
 elif cmd=='audit':audit(*map(Path,sys.argv[2:]))
 elif cmd=='donor-proof':
  a,_,_,_,_,_,_=load_donor(Path(sys.argv[2]));print('verified exact prior donor',a['pack'])
 else:raise SystemExit(2)
