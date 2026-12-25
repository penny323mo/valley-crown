#!/usr/bin/env python3
"""Fresh official combined R024e/R028 reference only; no pack rewriting/publish."""
import hashlib,json,re,struct,subprocess,sys,shutil,zipfile,stat,zlib,base64
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/'r025-guarded';HUD=D.parent/'r024e-guarded-hud'
H=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':H(b)}
sys.path.insert(0,str(OLD))
from scene_fields import expand,canonical
from notice_container import parse,KNOWN_NOTICE_PATHS,contiguous_notice_block
N=json.loads((D/'pins.json').read_bytes())
o=zlib.decompress(base64.b85decode((D/'prior-order.b85').read_bytes()))
assert H(o)==N['prior_order_sha256'];N.update(json.loads(o))
r=zlib.decompress(base64.b85decode(b''.join((D/f'prior-reference.part-{i:02d}').read_bytes() for i in range(2))))
assert H(r)==N['prior_reference_sha256']=='ab9e2cc12bb6fb3b52c9eeb1dc942877fa67eebebfbf36106b62942ec756c2de'
R=json.loads(r)
assert R['pack']==N['prior_reference_pack'] and R['source_count']==1053 and R['new_entries']==1045 and R['uid_count']==499
h=(HUD/'pins.json').read_bytes();assert H(h)==N['prior_r024e_pins_sha256'];HP=json.loads(h)
p=b''.join((OLD/f'pins.part-{i:02d}').read_bytes() for i in range(7))
assert H(p)==HP['parent_pins_sha256'];P=json.loads(p)
A='frontier_spacious_civic_atlas';K=A+'.gdc'
assert set(N['source_delta'])=={A+'.gd'} and P['source'][A+'.gd']['sha256']=='ac517ab24976cf517be5b142808ee99e12eae49c14e746fa0b853d83702eaf9e'
S=P['source']|HP['source_delta']|N['source_delta'];assert len(S)==1053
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
def packed_audit(raw):
 base,index,table,E=parse(raw);actual={k:row(v) for k,v in E.items()};prior=R['entries']
 assert len(E)==1045 and set(E)==set(prior)
 assert E[K][:4]==b'GDSC' and actual[K]!=prior[K]
 # Exactly one intended changed non-scene entry; named generated scenes
 # may get fresh IDs/compression only, then exact canonical verification.
 assert {k for k in E if actual[k]!=prior[k] and not k.endswith('.scn')}=={K}
 assert actual['.godot/uid_cache.bin']==prior['.godot/uid_cache.bin']
 assert struct.unpack_from('<I',E['.godot/uid_cache.bin'])[0]==499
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
 assert not any('observer' in k.lower() or 'actual.gd' in k or 'web_qa/' in k for k in E)
 # Exact old payloads and static source notice rows; no hidden text loss.
 assert set(KNOWN_NOTICE_PATHS)==set(N['prior_notice_paths'])
 for k in KNOWN_NOTICE_PATHS:assert actual[k]==prior[k]==S[k]
 block,order=contiguous_notice_block(raw,base,table,E,KNOWN_NOTICE_PATHS)
 assert block[1]-block[0]==N['prior_notice_block_size']
 assert list(table)==N['prior_directory_order']
 assert [k for k in sorted(table,key=lambda k:table[k]['offset']) if k not in KNOWN_NOTICE_PATHS]==N['prior_non_notice_physical_order']
 return E,actual,scene_proof,incidental,block,order
def audit(project,official,out):
 verify_source(project);assert not out.exists()
 raw=(official/'index.pck').read_bytes()
 E,rows,scenes,incidental,block,order=packed_audit(raw)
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
 for k,pin in P['licenses'].items():
  b=(project/k.removeprefix('licenses/')).read_bytes();assert row(b)==pin==R['files'][k]
  f=site/safe(k);f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 site_rows={p.relative_to(site).as_posix():row(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
 assert len(site_rows)==53 and set(site_rows)==set(R['files']) and sum(v['bytes'] for v in site_rows.values())<100000000
 assert all(site_rows[k]==R['files'][k] for k in site_rows if k!='index.pck' and k not in shells)
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(site_rows):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,24,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   zz.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert {k:row(zz.read(k)) for k in zz.namelist()}==site_rows
 report={'scope':'fresh official R024e HUD + R028 atlas CI reference only, one changed compiled GDC; exact prior canonical scenes and all other non-scene bytes, no cache reuse, no browser or publication','source_commit':N['source_commit'],'source_tree':N['source_tree'],'source_count':1053,'entry_count':1045,'uid_count':499,'changed_non_scene':[K],'atlas_gdc_before':R['entries'][K],'atlas_gdc_actual':rows[K],'scene_proof':scenes,'incidental_exact_texture_hits':incidental,'notice_block':block,'notice_order':order,'pack':row(raw),'entries':rows,'shells':shells,'files':site_rows,'archive':row(z.read_bytes()),'native_compare_receipts':N['native_compare_receipts'],'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print('FRESH R028 ATLAS REFERENCE ONLY',report['pack'],report['archive'])
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='verify-source':verify_source(Path(sys.argv[2]))
 elif cmd=='audit':audit(*map(Path,sys.argv[2:]))
 else:raise SystemExit(2)
