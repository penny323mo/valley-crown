#!/usr/bin/env python3
"""Fresh official R031 bounded-haul reference only. No deployment or pack rewrite."""
import hashlib,json,re,struct,subprocess,sys,shutil,zipfile,stat,zlib,base64
from pathlib import Path
D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':H(b)}
sys.path.insert(0,str(D.parent/'r025-guarded'))
from scene_fields import expand,canonical
from notice_container import parse,KNOWN_NOTICE_PATHS,contiguous_notice_block,align16
N=json.loads((D/'pins.json').read_bytes())
r=zlib.decompress(base64.b85decode(b''.join((D/f'reference.part-{i:02d}').read_bytes() for i in range(N['payload_parts']))))
assert H(r)==N['payload_sha256'];P=json.loads(r);R=P['prior'];S=P['source']
assert R['pack']==N['prior_pack']=={'bytes':51495068,'sha256':'761aec1172b1cc28c376d2ef9ec98d958d5377c5663794e4351e9e969e758636'} and R['entry_count']==1049 and R['uid_count']==501 and len(S)==1078 and not R['release_ready'] and not R['publish']
ROOTS=['bounded_haul_checkpoint_base','bounded_haul_typed_session_checkpoint','guard_bounded_second_haul_ai']+['frontier_v9_pocket_bounded_haul_'+x for x in ['field_hud_view','player_view','preview_view','save_scope','slot','title_view','view_checkpoint']]
SCENE='frontier_v9_pocket_bounded_haul_title'
OLD_SCENE='frontier_v9_pocket_guarded_title'
def scene_key(x):return '.godot/exported/133200997/export-'+hashlib.md5(('res://'+x+'.tscn').encode()).hexdigest()+'-'+x+'.scn'
NEW_SCENE_KEY=scene_key(SCENE);OLD_SCENE_KEY=scene_key(OLD_SCENE)
ADDS={x for root in ROOTS for x in (root+'.gd.remap',root+'.gdc')}|{SCENE+'.tscn.remap',NEW_SCENE_KEY}
assert len(ROOTS)==10 and len(ADDS)==22 and OLD_SCENE_KEY in R['entries']
assert all(i+'.gd' in S and i+'.gd.uid' in S for i in ROOTS)
assert 'frontier_realm_launch.gd' in S and SCENE+'.tscn' in S
def uid_map(b):
 n,=struct.unpack_from('<I',b);i=4;d={}
 for _ in range(n):
  u,l=struct.unpack_from('<QI',b,i);i+=12;assert 0<u<2**63 and 0<l<=len(b)-i
  k=b[i:i+l].decode();i+=l;assert k.startswith('res://') and k not in d;d[k]=u
 assert i==len(b) and n==len(set(d.values()))
 return d
def sidecar(b):
 assert b.startswith(b'uid://') and b.endswith(b'\n') and b.count(b'\n')==1
 a='abcdefghijklmnopqrstuvwxy012345678';u=0
 for c in b[6:-1].decode():u=u*34+a.index(c)
 assert 0<u<2**63
 return u
def safe(k):
 p=Path(k);assert not p.is_absolute() and '..' not in p.parts and '\\' not in k;return p
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args])
def verify_source(project):
 actual={p.relative_to(project).as_posix():row(p.read_bytes()) for p in project.rglob('*') if p.is_file() and '.godot' not in p.relative_to(project).parts}
 assert actual==S,{'missing':sorted(set(S)-set(actual)),'unexpected':sorted(set(actual)-set(S)),'changed':[k for k in S if k in actual and actual[k]!=S[k]]}
 pat=re.compile(rb'\b(?:node_ids|id_paths|unique_id|get_node_by_unique_id|find_node_by_unique_id)\b')
 for k in S:
  p=project/safe(k);assert not p.is_symlink()
  if k.endswith(('.gd','.tscn','.tres')):assert not pat.search(p.read_bytes()),k
def stage(repo,project):
 assert not project.exists()
 assert git(repo,'rev-parse','HEAD').decode().strip()==N['source_commit'] and git(repo,'rev-parse','HEAD^{tree}').decode().strip()==N['source_tree']
 objects={}
 for line in git(repo,'ls-tree','-r','-z','HEAD').split(b'\0'):
  if line:
   info,path=line.split(b'\t',1);objects[path.decode()]=info.decode().split()
 project.mkdir()
 for k,v in sorted(S.items()):
  mode,typ,sha=objects['rebuild/'+k];assert mode=='100644' and typ=='blob'
  b=git(repo,'cat-file','blob',sha);assert row(b)==v,k
  dst=project/safe(k);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
 verify_source(project)
def packed_string(s):
 b=s.encode()+b'\0';return struct.pack('<I',len(b))+b
def new_scene(b,old_uid,new_uid):
 old=base64.b64decode(P['old_scene_canonical']);old_fields=P['old_scene_fields']
 full,storage=expand(b);actual,nf=canonical(full)
 assert old_fields['node_count']==nf['node_count']==1
 p1='res://frontier_v9_pocket_guarded_field_hud_view.gd';p2='res://frontier_v9_pocket_bounded_haul_field_hud_view.gd'
 marker1=packed_string(p1)+struct.pack('<Q',old_uid[p1]);marker2=packed_string(p2)+struct.pack('<Q',new_uid[p2])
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
def packed_audit(raw,project):
 base,index,table,E=parse(raw);actual={k:row(v) for k,v in E.items()};prior=R['entries']
 assert len(E)==N['entries_expected']==1071 and set(E)==set(prior)|ADDS and set(E)-set(prior)==ADDS
 changed={k for k in prior if actual[k]!=prior[k] and not k.endswith('.scn')}
 assert changed=={'frontier_realm_launch.gdc','.godot/uid_cache.bin'},sorted(changed)
 assert E['frontier_realm_launch.gdc'][:4]==b'GDSC'
 for root in ROOTS:
  assert E[root+'.gd.remap']==('[remap]\n\npath="res://'+root+'.gdc"\n').encode()
  assert E[root+'.gdc'][:4]==b'GDSC' and len(E[root+'.gdc'])>16
 assert E[SCENE+'.tscn.remap']==('[remap]\n\npath="res://'+NEW_SCENE_KEY+'"\n').encode()
 old_uid={k:int(v) for k,v in P['old_uids'].items()};assert len(old_uid)==501
 expected=old_uid|{'res://'+root+'.gd':sidecar((project/(root+'.gd.uid')).read_bytes()) for root in ROOTS}
 assert len(expected)==N['uid_expected']==511 and len(set(expected.values()))==511 and uid_map(E['.godot/uid_cache.bin'])==expected
 assert E['.godot/uid_cache.bin']==(project/'.godot/uid_cache.bin').read_bytes()
 assert H(raw[40:base])==P['prior_header_reserved_sha256']
 cursor=base
 for k in sorted(table,key=lambda k:table[k]['offset']):
  t=table[k];start=base+t['offset'];assert start==align16(cursor) and raw[cursor:start]==bytes(start-cursor),k;cursor=start+t['size']
 assert index==align16(cursor) and raw[cursor:index]==bytes(index-cursor)
 ids=[];can={};scene_proof={}
 for k,b in E.items():
  if not k.endswith('.scn'):continue
  if k==NEW_SCENE_KEY:
   c,f,proof=new_scene(b,old_uid,expected);scene_proof[k]=proof;can[k]=c;ids.extend(f['node_ids']);continue
  full,storage=expand(b)
  if k not in R['scene_proof']:
   assert actual[k]==prior[k];can[k]=full;continue
  c,f=canonical(full);can[k]=c;ids.extend(f['node_ids']);pin=R['scene_proof'][k]
  assert row(c)==pin['canonical'] and all(f[q]==pin['field'][q] for q in f if q!='node_ids'),k
  scene_proof[k]={'raw':row(b),'expanded':row(full),'canonical':row(c),'field':f,'storage':storage}
 assert len(can)==35 and len(scene_proof)==33 and len(ids)==len(set(ids))==83
 incidental=[]
 for i in ids:
  needle=struct.pack('<I',i)
  for k,c in can.items():assert needle not in c,('scene id reference',k,i)
  for k,b in E.items():
   if k.endswith('.scn'):continue
   pos=b.find(needle)
   if pos>=0:
    assert k.endswith('.ctex') and actual[k]==prior.get(k),('possible scene id reference',k,i)
    incidental.append({'id':i,'path':k,'offset':pos})
 assert not any('observer' in k.lower() or 'actual.gd' in k or 'actual.gdc' in k or 'web_qa/' in k or '/tests/' in k.lower() for k in E)
 for k in KNOWN_NOTICE_PATHS:assert actual[k]==prior[k]==S[k]
 block,order=contiguous_notice_block(raw,base,table,E,KNOWN_NOTICE_PATHS)
 assert block[1]-block[0]==P['prior_notice_block'][1]-P['prior_notice_block'][0]
 assert [k for k in table if k not in ADDS]==P['prior_directory_order']
 assert [k for k in sorted(table,key=lambda k:table[k]['offset']) if k not in KNOWN_NOTICE_PATHS and k not in ADDS]==P['prior_non_notice_physical_order']
 return E,actual,scene_proof,incidental,block,order,sorted(ADDS),sorted(changed)
def audit(project,official,out):
 verify_source(project);assert not out.exists()
 raw=(official/'index.pck').read_bytes();E,rows,scenes,incidental,block,order,adds,changed=packed_audit(raw,project)
 files=set(p.name for p in official.iterdir() if p.is_file());assert files==set(P['official_runtime'])
 for k in files-{'index.html','index.pck'}:assert row((official/k).read_bytes())==P['official_runtime'][k]==R['files'][k],k
 txt=(official/'index.html').read_text();pat=re.compile(r'const GODOT_CONFIG = (\{[^\n]*\});')
 match=pat.findall(txt);assert len(match)==1;cfg=json.loads(match[0]);norm=pat.sub('const GODOT_CONFIG = CONFIG;',txt)
 assert H(norm.encode())==P['official_shell_normalized_sha256'] and 'const GODOT_THREADS_ENABLED = false;' in txt
 assert cfg['args']==[] and cfg['fileSizes']=={'index.pck':len(raw),'index.wasm':P['official_runtime']['index.wasm']['bytes']}
 assert cfg|{'fileSizes':P['official_shell_config']['fileSizes']}==P['official_shell_config']
 out.mkdir();site=out/'site';site.mkdir()
 for k in files-{'index.html'}:shutil.copyfile(official/k,site/k)
 shells={}
 for name,prev in R['shells'].items():
  oldcfg=P['official_shell_config']|{'args':prev['args'],'persistentPaths':[],'fileSizes':{'index.pck':R['pack']['bytes'],'index.wasm':cfg['fileSizes']['index.wasm']}}
  prior=pat.sub('const GODOT_CONFIG = '+json.dumps(oldcfg,separators=(',',':'))+';',txt)
  assert H(prior.encode())==prev['sha256'],name
  newcfg=oldcfg|{'fileSizes':cfg['fileSizes']}
  new=pat.sub('const GODOT_CONFIG = '+json.dumps(newcfg,separators=(',',':'))+';',txt)
  assert json.loads(pat.findall(new)[0])==newcfg and pat.sub('const GODOT_CONFIG = '+json.dumps(oldcfg,separators=(',',':'))+';',new)==prior
  (site/name).write_text(new);shells[name]={'args':prev['args'],'sha256':H(new.encode()),'same_pck_sha256':H(raw),'persistentPaths':[]}
 assert len(shells)==9 and shells['index-openlands-guarded.html']['args']==['--','--pocket-guarded-save-r018']
 name='index-openlands-bounded-haul.html';newcfg=cfg|{'args':['--','--pocket-bounded-haul-save-v1'],'persistentPaths':[]}
 text=pat.sub('const GODOT_CONFIG = '+json.dumps(newcfg,separators=(',',':'))+';',txt)
 assert json.loads(pat.findall(text)[0])==newcfg
 (site/name).write_text(text);shells[name]={'args':newcfg['args'],'sha256':H(text.encode()),'same_pck_sha256':H(raw),'persistentPaths':[]}
 for k,pin in R['files'].items():
  if not k.startswith('licenses/'):continue
  b=(project/k.removeprefix('licenses/')).read_bytes();assert row(b)==pin
  f=site/safe(k);f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 site_rows={p.relative_to(site).as_posix():row(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
 assert len(site_rows)==54 and set(site_rows)==set(R['files'])|{name} and sum(v['bytes'] for v in site_rows.values())<100000000
 assert all(site_rows[k]==R['files'][k] for k in site_rows if k!='index.pck' and k not in shells)
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(site_rows):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,25,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   zz.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert {k:row(zz.read(k)) for k in zz.namelist()}==site_rows
 report={'scope':'fresh official R031 bounded-haul reference only, no publication/browser','source_commit':N['source_commit'],'source_tree':N['source_tree'],'source_count':1078,'entry_count':1071,'uid_count':511,'added_entries':adds,'changed_old_non_scene':changed,'new_gdc':{k:rows[k] for k in adds if k.endswith('.gdc')},'scene_proof':scenes,'incidental_exact_texture_hits':incidental,'notice_block':block,'notice_order':order,'pack':row(raw),'prior_pack':N['prior_pack'],'entries':rows,'shells':shells,'files':site_rows,'archive':row(z.read_bytes()),'native_receipt_sha256':N['native_receipt_sha256'],'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print('FRESH R031 BOUNDED HAUL REFERENCE ONLY',report['pack'],report['archive'])
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='verify-source':verify_source(Path(sys.argv[2]))
 elif cmd=='audit':audit(*map(Path,sys.argv[2:]))
 else:raise SystemExit(2)
