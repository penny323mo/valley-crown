#!/usr/bin/env python3
"""Fresh official combined R024e/R028/R030 reference only; no pack rewriting/publish."""
import hashlib,json,re,struct,subprocess,sys,shutil,zipfile,stat,zlib,base64
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/'r025-guarded';HUD=D.parent/'r024e-guarded-hud';ATLAS=D.parent/'r028-atlas'
H=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':H(b)}
sys.path.insert(0,str(OLD))
from scene_fields import expand,canonical
from notice_container import parse,KNOWN_NOTICE_PATHS,contiguous_notice_block,align16
N=json.loads((D/'pins.json').read_bytes())
o=zlib.decompress(base64.b85decode((D/'prior-order.b85').read_bytes()))
assert H(o)==N['prior_order_sha256'];N.update(json.loads(o))
r=zlib.decompress(base64.b85decode(b''.join((D/f'prior-reference.part-{i:02d}').read_bytes() for i in range(N['prior_reference_parts']))))
assert H(r)==N['prior_reference_sha256']=='da19a325779fe430fa5ec8f7094b2669f56b7b3292f0117a34fb6655ad049546'
R=json.loads(r)
assert R['pack']==N['prior_reference_pack'] and R['source_count']==1053 and R['entry_count']==1045 and R['uid_count']==499 and R['source_commit']==N['prior_source_commit'] and R['source_tree']==N['prior_source_tree'] and not R['release_ready'] and not R['publish']
h=(HUD/'pins.json').read_bytes();assert H(h)==N['prior_r024e_pins_sha256'];HP=json.loads(h)
p=b''.join((OLD/f'pins.part-{i:02d}').read_bytes() for i in range(7))
assert H(p)==HP['parent_pins_sha256'];P=json.loads(p)
a=(ATLAS/'pins.json').read_bytes();assert H(a)==N['prior_r028_pins_sha256'];AP=json.loads(a)
assert AP['source_commit']==R['source_commit'] and AP['source_tree']==R['source_tree']
A='frontier_v9_pocket_civic_mass';O='frontier_v9_pocket_outer_keep';V='frontier_v9_pocket_guarded_player_view';K=V+'.gdc';C=N['credit_path']
assert C=='art/strongholds/stone-keep-ensemble-credits.txt'
assert set(N['source_delta'])=={A+'.gd',A+'.gd.uid',O+'.gd',O+'.gd.uid',V+'.gd',C}
PRIOR_S=P['source']|HP['source_delta']|AP['source_delta'];assert len(PRIOR_S)==1053
assert PRIOR_S[V+'.gd']['sha256']=='767887c4bee432142ef8be0fb291d37bfa63949addeb7c9dae2898d4be9383d1'
assert PRIOR_S[C]==R['entries'][C]
S=PRIOR_S|N['source_delta'];assert len(S)==1057 and len(set(S)-set(PRIOR_S))==4
assert set(PRIOR_S)==set(S)-{A+'.gd',A+'.gd.uid',O+'.gd',O+'.gd.uid'}
assert {k for k in PRIOR_S if PRIOR_S[k]!=S[k]}=={V+'.gd',C}
assert S[V+'.gd']['sha256']=='93ec4e821e8909479fd7765725bb4fa7c1532c1071f0f0e15b89d095b7b0907b'
assert all(S[k]==PRIOR_S[k] for k in ['frontier_v9_pocket_guarded_title.tscn','frontier_v9_pocket_guarded_field_hud_view.gd','frontier_v9_pocket_guarded_field_hud.gd','frontier_spacious_civic_atlas.gd'])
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
def packed_audit(raw,project):
 base,index,table,E=parse(raw);actual={k:row(v) for k,v in E.items()};prior=R['entries']
 adds={x for root in (A,O) for x in (root+'.gd.remap',root+'.gdc')}
 assert len(E)==1049 and set(E)==set(prior)|adds and set(E)-set(prior)==adds
 changed={k for k in prior if actual[k]!=prior[k] and not k.endswith('.scn')}
 assert changed=={K,'.godot/uid_cache.bin',C},sorted(changed)
 assert E[K][:4]==b'GDSC' and actual[K]!=prior[K]
 for root in (A,O):
  assert E[root+'.gd.remap']==('[remap]\n\npath="res://'+root+'.gdc"\n').encode()
  assert E[root+'.gdc'][:4]==b'GDSC' and len(E[root+'.gdc'])>16
 old_u={k:int(v) for k,v in N['prior_uid_map'].items()};assert len(old_u)==499
 expected=old_u|{'res://'+root+'.gd':sidecar((project/(root+'.gd.uid')).read_bytes()) for root in (A,O)}
 assert len(expected)==501 and len(set(expected.values()))==501 and uid_map(E['.godot/uid_cache.bin'])==expected
 assert E['.godot/uid_cache.bin']==(project/'.godot/uid_cache.bin').read_bytes()
 assert actual[C]==S[C] and E[C]==(project/C).read_bytes()
 # Complete 16-aligned GDPC residual proof. New expected compiled bytes
 # are first reference only, not exact byte pin until CI result.
 assert H(raw[40:base])==N['prior_header_reserved_sha256']
 cursor=base
 for k in sorted(table,key=lambda k:table[k]['offset']):
  t=table[k];start=base+t['offset']
  assert start==align16(cursor) and raw[cursor:start]==bytes(start-cursor),k
  cursor=start+t['size']
 assert index==align16(cursor) and raw[cursor:index]==bytes(index-cursor)
 ids=[];can={};scene_proof={}
 for k,b in E.items():
  if not k.endswith('.scn'):continue
  full,storage=expand(b)
  if k not in R['scene_proof']:
   assert actual[k]==prior[k];can[k]=full;continue
  c,f=canonical(full);can[k]=c;ids.extend(f['node_ids']);pin=R['scene_proof'][k]
  assert row(c)==pin['canonical'] and all(f[q]==pin['field'][q] for q in f if q!='node_ids'),k
  scene_proof[k]={'raw':row(b),'expanded':row(full),'canonical':row(c),'field':f,'storage':storage}
 assert len(can)==34 and len(scene_proof)==32 and len(ids)==len(set(ids))==82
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
 # Exact old payloads and static source notice rows; no hidden text loss.
 assert set(KNOWN_NOTICE_PATHS)==set(N['prior_notice_paths'])
 for k in KNOWN_NOTICE_PATHS:
  if k==C:assert actual[k]==S[k] and actual[k]!=prior[k]
  else:assert actual[k]==prior[k]==S[k]
 block,order=contiguous_notice_block(raw,base,table,E,KNOWN_NOTICE_PATHS)
 assert block[1]-block[0]==N['new_notice_block_size']==N['prior_notice_block_size']+align16(S[C]['bytes'])-align16(prior[C]['bytes'])
 # Four explicitly new entries may insert; all old order is otherwise
 # exact (twenty named notices may reorder only within their one block).
 assert [k for k in table if k not in adds]==N['prior_directory_order']
 assert [k for k in sorted(table,key=lambda k:table[k]['offset']) if k not in KNOWN_NOTICE_PATHS and k not in adds]==N['prior_non_notice_physical_order']
 return E,actual,scene_proof,incidental,block,order,sorted(adds),sorted(changed)
def audit(project,official,out):
 verify_source(project);assert not out.exists()
 raw=(official/'index.pck').read_bytes()
 E,rows,scenes,incidental,block,order,adds,changed=packed_audit(raw,project)
 assert E['.godot/uid_cache.bin']==(project/'.godot/uid_cache.bin').read_bytes()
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
  assert json.loads(pat.findall(new)[0])==newcfg
  assert pat.sub('const GODOT_CONFIG = '+json.dumps(oldcfg,separators=(',',':'))+';',new)==prior
  (site/name).write_text(new);shells[name]={'args':prev['args'],'sha256':H(new.encode()),'same_pck_sha256':H(raw),'persistentPaths':[]}
 assert len(shells)==9 and shells['index-openlands-guarded.html']['args']==['--','--pocket-guarded-save-r018']
 credit_site='licenses/'+C
 for k,pin in P['licenses'].items():
  b=(project/k.removeprefix('licenses/')).read_bytes()
  if k==credit_site:assert row(b)==S[C] and row(b)!=pin and pin==R['files'][k]
  else:assert row(b)==pin==R['files'][k]
  f=site/safe(k);f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 site_rows={p.relative_to(site).as_posix():row(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
 assert len(site_rows)==53 and set(site_rows)==set(R['files']) and sum(v['bytes'] for v in site_rows.values())<100000000
 assert all(site_rows[k]==R['files'][k] for k in site_rows if k not in {'index.pck',credit_site} and k not in shells)
 assert site_rows[credit_site]==S[C]
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(site_rows):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,24,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   zz.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert {k:row(zz.read(k)) for k in zz.namelist()}==site_rows
 report={'scope':'fresh official R024e HUD + R028 atlas + R030 Warden fortress CI reference only; two new compiled scripts and remaps, one changed guarded compiled script, exactly two new UIDs and one changed attributed credit; no cache reuse, no browser or publication','source_commit':N['source_commit'],'source_tree':N['source_tree'],'source_count':1057,'entry_count':1049,'uid_count':501,'added_entries':adds,'changed_old_non_scene':changed,'guarded_gdc_before':R['entries'][K],'guarded_gdc_actual':rows[K],'new_gdc':{k:rows[k] for k in adds if k.endswith('.gdc')},'credit_before':R['entries'][C],'credit_actual':rows[C],'scene_proof':scenes,'incidental_exact_texture_hits':incidental,'notice_block':block,'notice_order':order,'pack':row(raw),'entries':rows,'shells':shells,'files':site_rows,'archive':row(z.read_bytes()),'native_compare_receipts':N['native_compare_receipts'],'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print('FRESH R030 KEEP REFERENCE ONLY',report['pack'],report['archive'])
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='verify-source':verify_source(Path(sys.argv[2]))
 elif cmd=='audit':audit(*map(Path,sys.argv[2:]))
 else:raise SystemExit(2)
