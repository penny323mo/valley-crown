#!/usr/bin/env python3
"""Outer Settlement exact additive economy. Official first export and unchanged generated scene donors only.
Never writes/modifies a PCK, no deployment, no synthetic proof."""
import hashlib,json,struct,sys,base64,zlib,subprocess,zipfile,stat,re,io
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'r025-guarded'))
from notice_container import parse,row,H,align16,KNOWN_NOTICE_PATHS,contiguous_notice_block
from scene_fields import expand,canonical
N=json.loads((D/'pins.json').read_bytes())
data=zlib.decompress(base64.b85decode(b''.join((D/f'source.part-{i:02d}').read_bytes() for i in range(N['source_parts']))))
assert H(data)==N['source_manifest_sha256'];S=json.loads(data);assert len(S)==N['source_count']==1136
ROOTS=['frontier_outer_settlement_'+x for x in ['ai','camera_frame','field_hud_view','match','match_checkpoint','player_view','preview_view','save_scope','session_checkpoint','slot','tactical_console_view','title_view','view_checkpoint']]
SCENE_SOURCE='frontier_outer_settlement_title.tscn'
OLD_SCENE='.godot/exported/133200997/export-'+hashlib.md5(b'res://frontier_v9_pocket_opening_ready_title.tscn').hexdigest()+'-frontier_v9_pocket_opening_ready_title.scn'
SCENE='.godot/exported/133200997/export-'+hashlib.md5(('res://'+SCENE_SOURCE).encode()).hexdigest()+'-frontier_outer_settlement_title.scn'
OLD_SCRIPT='res://frontier_v9_pocket_opening_ready_tactical_console_view.gd'
NEW_SCRIPT='res://frontier_outer_settlement_tactical_console_view.gd'
UID='.godot/uid_cache.bin'
ADDS={x for root in ROOTS for x in (root+'.gd.remap',root+'.gdc')}|{SCENE,SCENE_SOURCE+'.remap'}
assert len(ROOTS)==13 and len(ADDS)==28 and all(root+'.gd' in S and root+'.gd.uid' in S for root in ROOTS)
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
 assert p['source_commit']==N['donor_source_commit'] and p['source_tree']==N['donor_source_tree'] and p['pack']==N['donor_pack'] and p['entry_count']==1103 and p['uid_count']==526 and not p['release_ready'] and not p['publish']
 assert c['generated_rows']=={k:p['entries'][k] for k in p['scene_proof']}
 assert p['changed_existing_scene_key'] is None and p['changed_old_non_scene']==['frontier_v9_pocket_tactical_console_view.gdc']
 assert c['changed_gdc']==p['changed_gdc']
 with zipfile.ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==55 and len(set(z.namelist()))==55
  files={k:z.read(k) for k in z.namelist()};assert {k:row(b) for k,b in files.items()}==p['files']
 raw=files['index.pck'];assert row(raw)==p['pack']
 base,index,t,e=parse(raw);assert len(e)==1103 and {k:row(v) for k,v in e.items()}==p['entries']
 assert len(p['scene_proof'])==34 and OLD_SCENE in p['scene_proof'] and SCENE not in e and sum(k.endswith('.scn') for k in e)==36
 assert len(uid_map(e[UID]))==526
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
 old_name=packed_string("PocketTitleHeroPreview");new_name=packed_string("OuterSettlementTitle")
 assert expected.count(old_name)==1 and actual.count(new_name)==1
 expected=expected.replace(old_name,new_name,1)
 old_label=re.findall(rb'local://PackedScene_[a-z0-9]{5}\x00',expected);new_label=re.findall(rb'local://PackedScene_[a-z0-9]{5}\x00',actual)
 assert len(old_label)==len(new_label)==1 and expected.count(old_label[0])==actual.count(new_label[0])==1
 expected=expected.replace(old_label[0],new_label[0],1)
 at=expected.index(new_label[0])+len(new_label[0]);old_at=old.index(old_label[0])+len(old_label[0])
 off,=struct.unpack_from('<Q',old,old_at);assert off==old_at+8
 new_off,=struct.unpack_from('<Q',actual,at);assert new_off==at+8
 expected=expected[:at]+struct.pack('<Q',new_off)+expected[at+8:]
 assert expected.count(new_name)==actual.count(new_name)==1
 assert expected==actual,{'expected':row(expected),'actual':row(actual)}
 return actual,nf,{'raw':row(b),'expanded':row(full),'canonical':row(actual),'field':nf,'storage':storage,'only_exact_new_script_uid_root_name_and_relocated_internal_resource':True}
def layout(raw,oldraw,t,e,oldbase,oldtable,olde):
 base,index,table,payload=parse(raw);assert base==oldbase and table==t and payload==e
 assert raw[:32]==oldraw[:32] and raw[40:base]==oldraw[40:oldbase]
 assert [k for k in table if k not in ADDS]==list(oldtable)
 assert [k for k in sorted(table,key=lambda k:table[k]['offset']) if k not in KNOWN_NOTICE_PATHS and k not in ADDS]==[k for k in sorted(oldtable,key=lambda k:oldtable[k]['offset']) if k not in KNOWN_NOTICE_PATHS]
 cursor=base
 for k in sorted(table,key=lambda k:table[k]['offset']):
  r=table[k];start=base+r['offset'];assert start==align16(cursor) and raw[cursor:start]==bytes(start-cursor);cursor=start+r['size']
 assert index==align16(cursor) and raw[cursor:index]==bytes(index-cursor)
 block,order=contiguous_notice_block(raw,base,table,payload,KNOWN_NOTICE_PATHS)
 oldblock,oldorder=contiguous_notice_block(oldraw,oldbase,oldtable,olde,KNOWN_NOTICE_PATHS)
 assert block[1]-block[0]==oldblock[1]-oldblock[0] and all(payload[k]==olde[k] and row(payload[k])==S[k] for k in KNOWN_NOTICE_PATHS)
 return block,order
def inspect(project,raw,p,oldraw,base,t0,e0,final,require_cache=True):
 _,_,t,e=parse(raw);assert set(e)==set(e0)|ADDS and len(e)==N['entry_count']==1131
 scenes=set(p['scene_proof']);reuse=scenes;assert len(reuse)==34
 changed={k for k in e0 if e[k]!=e0[k] and k not in scenes};assert changed=={UID,'frontier_realm_launch.gdc'},sorted(changed)
 assert e['frontier_realm_launch.gdc'][:4]==b'GDSC'
 old_uid=uid_map(e0[UID]);expected=old_uid|{'res://'+root+'.gd':sidecar((project/(root+'.gd.uid')).read_bytes()) for root in ROOTS}
 assert len(expected)==N['uid_count']==539 and uid_map(e[UID])==expected
 if require_cache:assert (project/UID).read_bytes()==e[UID]
 assert e[SCENE_SOURCE+'.remap']==('[remap]\n\npath="res://'+SCENE+'"\n').encode()
 for root in ROOTS:
  assert e[root+'.gd.remap']==('[remap]\n\npath="res://'+root+'.gdc"\n').encode()
  assert e[root+'.gdc'][:4]==b'GDSC' and len(e[root+'.gdc'])>16
 ids=[];all_can={};proof={}
 for k,b in e.items():
  if not k.endswith('.scn'):continue
  if k==SCENE:
   c,field,record=changed_scene(b,e0[OLD_SCENE],old_uid,expected)
   proof[k]=record;all_can[k]=c;ids+=field['node_ids'];continue
  if k not in scenes:
   assert b==e0[k];all_can[k]=expand(b)[0];continue
  c,field=canonical(expand(b)[0]);old=p['scene_proof'][k]
  assert row(c)==old['canonical'] and all(field[x]==old['field'][x] for x in field if x!='node_ids'),k
  if final:assert b==e0[k] and field==old['field'],k
  all_can[k]=c;ids+=field['node_ids'];proof[k]={'raw':row(b),'canonical':row(c),'field':field}
 assert len(ids)==85 and len(set(ids))==85 and len(proof)==35 and len(all_can)==37
 block,order=layout(raw,oldraw,t,e,base,t0,e0)
 incidental=[]
 if final:
  for i in ids:
   needle=struct.pack('<I',i)
   for k,c in all_can.items():assert needle not in c,('scene id reference',k,i)
   for k,b in e.items():
    if k.endswith('.scn'):continue
    hit=b.find(needle)
    if hit>=0:
     assert k.endswith('.ctex') and b==e0[k],('possible scene id reference',k,i)
     incidental.append({'id':i,'path':k,'offset':hit})
  new_id=proof[SCENE]['field']['node_ids'][0]
  order_hit=lambda x:(x['id'],x['path'],x['offset'])
  assert sorted([i for i in incidental if i['id']!=new_id],key=order_hit)==sorted(p['incidental_exact_texture_hits'],key=order_hit)
  assert {k for k in e0 if e[k]!=e0[k]}=={UID,'frontier_realm_launch.gdc'}
 return e,t,proof,incidental,block,order
def apply_donor(project,first,donor,receipt):
 verify_source(project);p,files,oldraw,base,index,t,e=load_donor(donor)
 fresh=first.read_bytes();f,_,proof,_,_,_=inspect(project,fresh,p,oldraw,base,t,e,False)
 cache=project/'.godot/exported/133200997/file_cache';assert cache.is_file() and not cache.is_symlink()
 before=row(cache.read_bytes());known=set()
 for line in cache.read_text().splitlines():
  src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and src.endswith('.tscn') and dest.startswith('res://.godot/exported/133200997/')
  src=src.removeprefix('res://');dest=dest.removeprefix('res://')
  assert src in S and dest in (set(p['scene_proof'])|{SCENE}) and dest not in known
  assert hashlib.md5((project/src).read_bytes()).hexdigest()==md5 and int((project/src).stat().st_mtime)==int(stamp)
  if dest==SCENE:assert src==SCENE_SOURCE
  known.add(dest)
 assert known=={k for k in (set(p['scene_proof'])|{SCENE}) if k.startswith('.godot/exported/')}
 reuse=set(p['scene_proof']);assert len(reuse)==34
 for k in set(p['scene_proof'])|{SCENE}:
  x=project/safe(k);assert x.is_file() and not x.is_symlink() and x.read_bytes()==f[k]
  if k in reuse:assert row(e[k])==p['entries'][k]
 for k in reuse:
  x=project/safe(k)
  if x.read_bytes()!=e[k]:x.write_bytes(e[k])
  assert x.read_bytes()==e[k]
 assert (project/SCENE).read_bytes()==f[SCENE] and row(cache.read_bytes())==before;verify_source(project)
 receipt.write_text(json.dumps({'scope':'fresh first official export + 34 exact unchanged R040g generated scenes, one new Outer Settlement scene retained fresh, not fresh-all','first_pack':row(fresh),'generated_rows':{k:row(e[k]) for k in sorted(reuse)},'fresh_new_scene':proof[SCENE],'new_uid':row(f[UID]),'new_gdc':{k:row(f[k]) for k in sorted(ADDS)},'prior_artifact':N['donor_artifact_id'],'prior_pack':p['pack'],'file_cache_unchanged':before,'first_scene_canonical_exact':True,'publish':False},sort_keys=True,indent=2)+'\n')
def audit(project,official,donor,cache_receipt,out):
 verify_source(project);p,files,oldraw,base,index,t,e=load_donor(donor)
 raw=(official/'index.pck').read_bytes();a,_,proof,hits,block,order=inspect(project,raw,p,oldraw,base,t,e,True)
 cached=json.loads(cache_receipt.read_bytes());reuse=set(proof)-{SCENE}
 assert cached['new_gdc']=={k:row(a[k]) for k in sorted(ADDS)} and cached['generated_rows']=={k:row(a[k]) for k in sorted(reuse)} and cached['prior_artifact']==N['donor_artifact_id']
 assert cached['fresh_new_scene']==proof[SCENE] and cached['new_uid']==row(a[UID]) and (project/SCENE).read_bytes()==a[SCENE]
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
  elif k.startswith('licenses/'):assert row(b)==S[k.removeprefix('licenses/')]
  dest=site/safe(k);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 assert len(shells)==11
 name='index-openlands-outer-settlement.html'
 new_cfg=cfg|{'args':['--','--pocket-outer-settlement-save-v1'],'persistentPaths':[]}
 new=pat.sub('const GODOT_CONFIG = '+json.dumps(new_cfg,separators=(',',':'))+';',txt)
 assert json.loads(pat.findall(new)[0])==new_cfg
 (site/name).write_text(new);shells[name]={'args':new_cfg['args'],'persistentPaths':[],'same_pck_sha256':H(raw),'sha256':H(new.encode())}
 rows={k:row((site/k).read_bytes()) for k in set(files)|{name}};assert len(rows)==56 and all(rows[k]==p['files'][k] for k in rows if k!='index.pck' and k not in shells)
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(rows):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,25,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   zz.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert zz.testzip() is None and {k:row(zz.read(k)) for k in zz.namelist()}==rows
 report={'scope':'Outer Settlement distinct paid forward economy; fresh official import and first export; second official export with explicit 34 unchanged exact R040g generated scene donors and fresh one new scene, not fresh-all; artifact only','source_commit':N['source_commit'],'source_tree':N['source_tree'],'source_count':1136,'entry_count':1131,'uid_count':539,'pack':row(raw),'prior_pack':p['pack'],'added_entries':sorted(ADDS),'changed_old_non_scene':[UID,'frontier_realm_launch.gdc'],'new_scene_key':SCENE,'new_gdc':{k:row(a[k]) for k in sorted(ADDS) if k.endswith('.gdc')},'exact_other_entries':1101,'scene_proof':proof,'scene_donor_artifact':N['donor_artifact_id'],'scene_cache_receipt_sha256':H(cache_receipt.read_bytes()),'incidental_exact_texture_hits':hits,'notice_block':block,'notice_order':order,'entries':{k:row(b) for k,b in a.items()},'shells':shells,'files':rows,'archive':row(z.read_bytes()),'native_receipt_sha256':N['native_receipt_sha256'],'integrated_headless_sha256':N['integrated_headless_sha256'],'typed_cold_sha256':N['typed_cold_sha256'],'natural_ai_adoption':False,'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print('Outer Settlement exact 13 new GDC and one new scene private reference',report['pack'],report['archive'])
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='verify-source':verify_source(Path(sys.argv[2]))
 elif cmd=='apply-donor':apply_donor(*map(Path,sys.argv[2:]))
 elif cmd=='audit':audit(*map(Path,sys.argv[2:]))
 elif cmd=='donor-proof':
  a,_,_,_,_,_,_=load_donor(Path(sys.argv[2]));print('verified exact prior donor',a['pack'])
 else:raise SystemExit(2)
