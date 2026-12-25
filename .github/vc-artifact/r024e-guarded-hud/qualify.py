#!/usr/bin/env python3
"""Fresh official CI reference only; no scene reuse, no publish."""
import hashlib,json,re,struct,subprocess,sys,shutil,zipfile,stat
from pathlib import Path
D=Path(__file__).resolve().parent
OLD=D.parent/'r025-guarded'
H=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':H(b)}
sys.path.insert(0,str(OLD))
from scene_fields import expand,canonical
from notice_container import parse
from first_profile import classify_exact_profile
N=json.loads((D/'pins.json').read_bytes())
raw=b''.join((OLD/('pins.part-%02d'%i)).read_bytes() for i in range(7))
assert H(raw)==N['parent_pins_sha256']=='075efea98a05c8ee01e1e939b61f6c37397bcce639f225c35a50370bad3888a0'
P=json.loads(raw)
assert N['source_count']==1053 and len(P['source'])==1049 and len(N['source_delta'])==5
S=P['source']|N['source_delta']
A='frontier_v9_pocket_guarded_field_hud'
V=A+'_view'
SC='frontier_v9_pocket_guarded_title.tscn'
K='.godot/exported/133200997/export-3c1df6d4c7e0be1f0502209362f72b0f-frontier_v9_pocket_guarded_title.scn'
assert set(N['source_delta'])=={A+'.gd',A+'.gd.uid',V+'.gd',V+'.gd.uid',SC}
assert len(S)==1053
def safe(k):
 p=Path(k);assert not p.is_absolute() and '..' not in p.parts and '\\' not in k
 return p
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
  if not line:continue
  info,path=line.split(b'\t',1);objects[path.decode()]=info.decode().split()
 project.mkdir()
 for k,v in sorted(S.items()):
  mode,typ,sha=objects['rebuild/'+k];assert mode=='100644' and typ=='blob'
  b=git(repo,'cat-file','blob',sha);assert row(b)==v,k
  dst=project/safe(k);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
 verify_source(project)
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
def packed_string(s):
 b=s.encode()+b'\0';return struct.pack('<I',len(b))+b
def changed_scene(old_scene,new_scene,old_uid,new_uid):
 old,of=canonical(expand(old_scene)[0]);act,nf=canonical(expand(new_scene)[0])
 assert of['node_count']==nf['node_count']==1
 one='res://frontier_v9_pocket_guarded_title_view.gd';two='res://'+V+'.gd'
 ma=packed_string(one)+struct.pack('<Q',old_uid[one]);mb=packed_string(two)+struct.pack('<Q',new_uid[two])
 assert old.count(ma)==act.count(mb)==1 and ma not in act
 expected=old.replace(ma,mb,1)
 ol=re.findall(rb'local://PackedScene_[a-z0-9]{5}\x00',expected);nl=re.findall(rb'local://PackedScene_[a-z0-9]{5}\x00',act)
 assert len(ol)==len(nl)==1 and expected.count(ol[0])==act.count(nl[0])==1
 expected=expected.replace(ol[0],nl[0],1)
 at=expected.index(nl[0])+len(nl[0]);old_at=old.index(ol[0])+len(ol[0])
 assert struct.unpack_from('<Q',old,old_at)[0]==old_at+8 and struct.unpack_from('<Q',act,at)[0]==at+8
 expected=expected[:at]+struct.pack('<Q',at+8)+expected[at+8:]
 assert expected==act and act.count(packed_string('PocketTitleHeroPreview'))==1
 return act,nf
def audit(project,official,out):
 verify_source(project);assert not out.exists()
 raw=(official/'index.pck').read_bytes();_,_,_,E=parse(raw);R={k:row(v) for k,v in E.items()}
 old=P['entries'];adds={x for root in (A,V) for x in (root+'.gd.remap',root+'.gdc')}
 assert len(E)==1045 and set(E)==set(old)|adds and set(E)-set(old)==adds
 changes={k for k in old if R[k]!=old[k]};assert K in changes and '.godot/uid_cache.bin' in changes
 assert changes<=set(P['canonical_scenes'])|{'.godot/uid_cache.bin'},sorted(changes)
 for root in (A,V):
  assert E[root+'.gd.remap']==('[remap]\n\npath="res://'+root+'.gdc"\n').encode()
  assert E[root+'.gdc'][:4]==b'GDSC' and len(E[root+'.gdc'])>16
 old_u={k:int(v) for k,v in N['prior_uid_map'].items()};assert len(old_u)==497
 new_u=uid_map(E['.godot/uid_cache.bin'])
 expected=old_u|{'res://'+root+'.gd':sidecar((project/(root+'.gd.uid')).read_bytes()) for root in (A,V)}
 assert len(expected)==499 and new_u==expected and E['.godot/uid_cache.bin']==(project/'.godot/uid_cache.bin').read_bytes()
 oldscene=OLD/Path(P['scene_cache_rows'][K]['repo_path']).name # resolved below via exact existing committed path
 oldscene=OLD/'generated-scene-cache'/Path(P['scene_cache_rows'][K]['repo_path']).name
 oldbytes=oldscene.read_bytes();assert row(oldbytes)==old[K]
 # Known two whole canonical profiles from prior actual (no numeric tolerances).
 # Replace only intended new scene in profile comparison with old pinned raw
 # in memory, then separately prove every byte of actual changed one-node scene.
 profile,profile_rows=classify_exact_profile(E|{K:oldbytes},P)
 newcan,newf=changed_scene(oldbytes,E[K],old_u,new_u)
 ids=[];can={};scene_proof={}
 for k,b in E.items():
  if not k.endswith('.scn'):continue
  full,storage=expand(b)
  if k not in P['canonical_scenes']:
   assert R[k]==old[k];can[k]=full;continue
  c,f=canonical(full);can[k]=c;ids.extend(f['node_ids'])
  if k==K:assert c==newcan and f==newf
  else:
   pin=P['canonical_scenes'][k];expected_c=profile_rows.get(k,pin['canonical'])
   assert row(c)==expected_c and all(f[q]==pin['previous_field'][q] for q in f if q!='node_ids'),k
  scene_proof[k]={'raw':row(b),'expanded':row(full),'canonical':row(c),'field':f,'storage':storage}
 assert len(can)==34 and len(scene_proof)==32 and len(ids)==len(set(ids))==82
 incidental=[]
 for i in ids:
  needle=struct.pack('<I',i)
  for k,c in can.items():assert needle not in c,('scene id external',k,i)
  for k,b in E.items():
   if k.endswith('.scn'):continue
   pos=b.find(needle)
   if pos>=0:
    assert k.endswith('.ctex') and R[k]==old.get(k),('possible id reference',k,i)
    incidental.append({'id':i,'path':k,'offset':pos})
 assert not any('observer' in k.lower() or 'actual.gd' in k or 'web_qa/' in k for k in E)
 files=set(p.name for p in official.iterdir() if p.is_file());assert files==set(P['official_runtime'])
 for k,pin in P['official_runtime'].items():
  if k not in ('index.html','index.pck'):assert row((official/k).read_bytes())==pin,k
 txt=(official/'index.html').read_text();pat=re.compile(r'const GODOT_CONFIG = (\{[^\n]*\});')
 match=pat.findall(txt);assert len(match)==1;cfg=json.loads(match[0]);norm=pat.sub('const GODOT_CONFIG = CONFIG;',txt)
 assert H(norm.encode())==P['official_shell_normalized_sha256'] and 'const GODOT_THREADS_ENABLED = false;' in txt
 assert cfg['args']==[] and cfg['fileSizes']=={'index.pck':len(raw),'index.wasm':P['official_runtime']['index.wasm']['bytes']}
 assert cfg|{'fileSizes':P['official_shell_config']['fileSizes']}==P['official_shell_config']
 out.mkdir();site=out/'site';site.mkdir()
 for k in files-{'index.html'}:shutil.copyfile(official/k,site/k)
 shells={}
 for name,prev in P['prior_shells'].items():
  oldcfg=P['official_shell_config']|{'args':prev['args'],'persistentPaths':[]}
  prior=pat.sub('const GODOT_CONFIG = '+json.dumps(oldcfg,separators=(',',':'))+';',txt)
  assert H(prior.encode())==prev['sha256'],name
  newcfg=oldcfg|{'fileSizes':cfg['fileSizes']}
  new=pat.sub('const GODOT_CONFIG = '+json.dumps(newcfg,separators=(',',':'))+';',txt)
  assert json.loads(pat.findall(new)[0])==newcfg
  (site/name).write_text(new);shells[name]={'args':prev['args'],'sha256':H(new.encode()),'same_pck_sha256':H(raw),'persistentPaths':[]}
 assert len(shells)==9 and shells['index-openlands-guarded.html']['args']==['--','--pocket-guarded-save-r018']
 for k,pin in P['licenses'].items():
  b=(project/k.removeprefix('licenses/')).read_bytes();assert row(b)==pin
  f=site/safe(k);f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 site_rows={p.relative_to(site).as_posix():row(p.read_bytes()) for p in site.rglob('*') if p.is_file()};assert len(site_rows)==53 and sum(v['bytes'] for v in site_rows.values())<100000000
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(site_rows):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,24,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   zz.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert {k:row(zz.read(k)) for k in zz.namelist()}==site_rows
 report={'scope':'fresh official HUD CI reference only, intended new two compiled scripts and exact changed scene/UID; no exact new compiled byte pin until this result, no cache reuse, no browser or publication','source_commit':N['source_commit'],'source_tree':N['source_tree'],'source_count':1053,'old_entries':1041,'new_entries':1045,'added':sorted(adds),'changed_old':sorted(changes),'uid_count':499,'prior_canonical_profile':profile,'scene_proof':scene_proof,'incidental_exact_texture_hits':incidental,'pack':row(raw),'entries':R,'shells':shells,'files':site_rows,'archive':row(z.read_bytes()),'native_full_receipt':N['native_full_receipt'],'native_matched_receipt':N['native_matched_receipt'],'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print('FRESH_HUD_REFERENCE_ONLY',report['pack'],report['archive'])
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='verify-source':verify_source(Path(sys.argv[2]))
 elif cmd=='audit':audit(*map(Path,sys.argv[2:]))
 else:raise SystemExit(2)
