#!/usr/bin/env python3
"""Fail closed CI source stage, full pack audit, and exact packaging. No deployment."""
import hashlib,json,re,shutil,struct,subprocess,sys,zipfile,os,stat
from pathlib import Path
from scene_fields import expand,canonical
D=Path(__file__).resolve().parent
EXPECTED_PIN_SHA256='8b611993e89060c2305fa92fc46cbf42cde32af3d484eb2dfd3118d738c806f7'
from notice_container import verify as verify_notice_container
H=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':H(b)}
assert H((D/'pins.json').read_bytes())==EXPECTED_PIN_SHA256
P=json.loads((D/'pins.json').read_text());assert len(P['source'])==1030 and len(P['entries'])==1021 and len(P['canonical_scenes'])==31 and P['r025_natural_resume_native_evidence']['actual_exit']==0 and P['r025_natural_resume_native_evidence']['actual_checks']==28 and P['r025_natural_resume_native_evidence']['actual_failures']==0
def safe(k):
 p=Path(k);assert not p.is_absolute() and '..' not in p.parts and '\\' not in k
 return p
def jsonwrite(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def read(p):
 b=p.read_bytes();assert b[:4]==b'GDPC'
 assert list(struct.unpack_from('<5I',b,4))==[3,4,6,3,2]
 base,index=struct.unpack_from('<QQ',b,24);assert base==112 and base<=index<len(b)
 n,=struct.unpack_from('<I',b,index);o=index+4;d={};spans=[]
 for i in range(n):
  k,=struct.unpack_from('<I',b,o);o+=4;assert k>0 and k%4==0
  name=b[o:o+k].rstrip(b'\0').decode();o+=k;safe(name)
  off,z=struct.unpack_from('<QQ',b,o);o+=16;md=b[o:o+16];o+=16;flags,=struct.unpack_from('<I',b,o);o+=4
  start=base+off;end=start+z
  assert flags==0 and name not in d and base<=start<=end<=index
  payload=b[start:end];assert hashlib.md5(payload).digest()==md
  d[name]=payload;spans.append((start,end,name))
 assert o==len(b) and len(d)==n
 spans.sort();assert all(a[1]<=b[0] for a,b in zip(spans,spans[1:]))
 return b,d
def git(repo,*args):
 return subprocess.check_output(['git','-C',str(repo),*args])
def stage(repo,out):
 assert not out.exists()
 assert git(repo,'rev-parse','HEAD').decode().strip()==P['source_commit']
 assert git(repo,'rev-parse','HEAD^{tree}').decode().strip()==P['source_tree']
 raw=git(repo,'ls-tree','-r','-z','HEAD')
 objects={}
 for line in raw.split(b'\0'):
  if not line:continue
  info,path=line.split(b'\t',1);mode,typ,sha=info.decode().split();objects[path.decode()]=(mode,typ,sha)
 out.mkdir()
 for name,pin in sorted(P['source'].items()):
  k='rebuild/'+name
  mode,typ,sha=objects[k];assert mode=='100644' and typ=='blob',k
  b=git(repo,'cat-file','blob',sha);assert row(b)==pin,k
  dest=out/safe(name);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 verify_source(out)
def verify_source(project):
 observed={p.relative_to(project).as_posix() for p in project.rglob('*') if p.is_file() and '.godot' not in p.relative_to(project).parts}
 assert observed==set(P['source']),{'extra':sorted(observed-set(P['source'])),'missing':sorted(set(P['source'])-observed)}
 for k,pin in P['source'].items():
  f=project/safe(k);assert not f.is_symlink() and row(f.read_bytes())==pin,k
def shell(s):
 r=re.compile(r'const GODOT_CONFIG = (\{[^\n]*\});')
 m=r.findall(s);assert len(m)==1
 return json.loads(m[0]),r.sub('const GODOT_CONFIG = CONFIG;',s),r
def audit(project,official,out):
 verify_source(project)
 assert out is None or not out.exists()
 b,entries=read(official/'index.pck');actual={k:row(v) for k,v in entries.items()}
 old=P['entries'];assert set(actual)==set(old) and len(actual)==1021
 changes=sorted(k for k in actual if actual[k]!=old[k])
 print('ACTUAL_PACK_DELTAS',json.dumps(changes),flush=True)
 assert set(changes)<=set(P['canonical_scenes']),{'unexpected':sorted(set(changes)-set(P['canonical_scenes']))}
 scene_bytes={};all_ids=[];proof={}
 for k,payload in entries.items():
  if not k.endswith('.scn'):continue
  x,storage=expand(payload)
  if k not in P['canonical_scenes']:
   assert actual[k]==old[k],k;scene_bytes[k]=x;continue
  c,f=canonical(x);pin=P['canonical_scenes'][k]
  assert row(c)==pin['canonical'] and row(payload)['bytes']>=1,k
  oldf=pin['previous_field'];assert all(f[key]==oldf[key] for key in f if key!='node_ids'),k
  # Equality of canonical SHA, length, field location/structure and
  # footer implies all bytes outside exactly this array match prior.
  # Compressed/raw representation alone may differ; raw delta accepted
  # ONLY if expanded node-ID array actually changed, as in prior proof.
  if k in changes:
   assert f['node_ids']!=oldf['node_ids'] and row(x)!=pin['previous_expanded'],k
  else:
   assert f['node_ids']==oldf['node_ids'] and row(x)==pin['previous_expanded'],k
  proof[k]={'previous_raw':pin['previous_raw'],'actual_raw':actual[k],'actual_expanded':row(x),'canonical':row(c),'field':f,'storage':storage,'raw_changed':k in changes}
  scene_bytes[k]=c;all_ids.extend(f['node_ids'])
 assert len(scene_bytes)==33 and len(all_ids)==81 and len(set(all_ids))==81
 incidental=[]
 for i in all_ids:
  needle=struct.pack('<I',i)
  for k,c in scene_bytes.items():assert needle not in c,('id outside node array',k,i)
  for k,payload in entries.items():
   if k.endswith('.scn'):continue
   pos=payload.find(needle)
   if pos>=0:
    assert k.endswith('.ctex') and actual[k]==old[k],('possible non-scene reference',k,i)
    incidental.append({'id':i,'path':k,'offset':pos})
 pattern=re.compile(rb'\b(?:node_ids|id_paths|unique_id|get_node_by_unique_id|find_node_by_unique_id)\b')
 for k in P['source']:
  if k.endswith(('.gd','.tscn','.tres')):assert not pattern.search((project/k).read_bytes()),k
 assert actual['.godot/uid_cache.bin']==old['.godot/uid_cache.bin']
 assert set(p.name for p in official.iterdir() if p.is_file())==set(P['official_runtime'])
 for k,pin in P['official_runtime'].items():
  if k not in ['index.html','index.pck']:assert row((official/k).read_bytes())==pin,k
 text=(official/'index.html').read_text()
 conf,normalized,pattern=shell(text)
 assert H(normalized.encode())==P['official_shell_normalized_sha256']
 assert conf['args']==[] and conf['fileSizes']=={'index.pck':len(b),'index.wasm':P['official_runtime']['index.wasm']['bytes']}
 assert conf|{'fileSizes':P['official_shell_config']['fileSizes']}==P['official_shell_config']
 assert 'const GODOT_THREADS_ENABLED = false;' in text
 assert not changes, 'unexpected entry bytes after exact scene reuse'
 container_proof=verify_notice_container(b,P['entries'],P['source'],P['notice_container_reference'])
 assert container_proof['proof_only_canonical_prior_pack']==P['prior_pack']
 if out is None:
  assert row(b)==P['prior_pack'] and not changes
  print('PRIOR_ACTUAL_PACK_REFERENCE_PROOF_ONLY',row(b),len(actual),len(proof))
  return
 cache_proof=json.loads((official.parent/'cache-application.json').read_text())
 assert cache_proof['source_1030_exact'] and cache_proof['publication'] is False
 assert cache_proof['applied_generated_rows']=={k:P['entries'][k] for k in P['canonical_scenes']}
 assert cache_proof['exact_cache_archive']==P['generated_scene_donor']['archive']
 assert cache_proof['first_pack']==row((official.parent/'fresh-official/index.pck').read_bytes())
 out.mkdir();site=out/'site';site.mkdir()
 for k in P['official_runtime']:
  if k!='index.html':shutil.copyfile(official/k,site/k)
 shells={}
 for name,prior in P['prior_shells'].items():
  # Actual qualified R012d shells explicitly disabled Emscripten
  # persistentPaths. Bare official shell omits that property; loader
  # defaults ['/userfs'] if absent. Reconstruct exact prior shell SHA
  # with all original config keys before refreshing actual fileSizes.
  prior_config=P['official_shell_config']|{'args':prior['args'],'persistentPaths':[]}
  reconstructed=pattern.sub('const GODOT_CONFIG = '+json.dumps(prior_config,separators=(',',':'))+';',text)
  assert H(reconstructed.encode())==prior['sha256'],name
  c=prior_config|{'fileSizes':conf['fileSizes']}
  final=pattern.sub('const GODOT_CONFIG = '+json.dumps(c,separators=(',',':'))+';',text)
  assert shell(final)[0]==c and c['persistentPaths']==[]
  (site/name).write_text(final)
  shells[name]={'args':prior['args'],'sha256':H(final.encode()),'samePckSha256':H(b)}
 assert shells['index-openlands-save.html']['args']==['--','--pocket-flag-save-lab']
 assert len(shells)==8 and shells['index-recovery.html']['args']==['--','--compact-v9-recovery-preview-ui'] and shells['index-openlands.html']['args']==['--','--compact-v9-openlands-pocket-preview-ui']
 for name,pin in P['licenses'].items():
  data=(project/name.removeprefix('licenses/')).read_bytes();assert row(data)==pin,name
  p=site/safe(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 files={p.relative_to(site).as_posix():row(p.read_bytes()) for p in sorted(site.rglob('*')) if p.is_file()}
 assert len(files)==52 and sum(x['bytes'] for x in files.values())<100000000
 archive=out/'release.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for k in files:
   zi=zipfile.ZipInfo(k,date_time=(2026,12,24,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   z.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(archive) as z:assert {k:row(z.read(k)) for k in z.namelist()}==files
 ancestry={}
 for phase in ('initial','final'):
  raw=official.parent/f'main-compare-{phase}.json';receipt=official.parent/f'main-ancestry-{phase}.json'
  from importlib.machinery import SourceFileLoader
  from importlib.util import spec_from_loader,module_from_spec
  loader=SourceFileLoader('verify_ancestor',str(D/'verify-ancestor.py'))
  spec=spec_from_loader(loader.name,loader);mod=module_from_spec(spec);loader.exec_module(mod)
  r=json.loads(receipt.read_text());assert r==mod.verify(r['observed_main_tip'],raw.read_bytes())
  ancestry[phase]=r
 report={'main_ancestry':ancestry,'all_eight_explicit_empty_persistent_paths':True,'schema':'vc-post-resume-fix-ci-deterministic-build-audit-v1','scope':'fresh fixed source first official import/export, explicit 31 prior generated scene reuse, second official export; exact 1021 payloads and strictly bounded notice-only physical block canonical proof; actual raw PCK retained unchanged; no public deployment','notice_container_proof':container_proof,'generated_scene_reuse':True,'fresh_all_generated_scenes':False,'cache_application':cache_proof,'cache_application_sha256':H((official.parent/'cache-application.json').read_bytes()),'source_commit':P['source_commit'],'source_tree':P['source_tree'],'prior_R014e_saved_browser_reference_only_sha256':P['prior_R014e_saved_browser_reference_only_sha256'],'prior_R014e_browser_does_not_prove_live_resume_ticks':True,'prior_source_manifest_sha256':P['prior_source_manifest_sha256'],'prior_pack_audit_sha256':P['prior_pack_audit_sha256'],'prior_canonical_scene_audit_sha256':P['prior_canonical_scene_audit_sha256'],'source_count':1030,'prior_R014e_native_matrix_reference_only':P['prior_R014e_native_matrix_reference_only'],'r025_natural_resume_native_evidence':P['r025_natural_resume_native_evidence'],'local_R025_reference_pack':P['prior_pack'],'pack':row(b),'exact_old_entry_count':1021-len(changes),'changed_scene_paths':changes,'changed_scene_proof':proof,'all_named_ids_no_external_refs':True,'incidental_unchanged_texture_hits':incidental,'raw_uid_exact':True,'entries':actual,'shells':shells,'files':files,'archive':row(archive.read_bytes())}
 jsonwrite(out/'candidate-audit.json',report)
 print('CI_BUILD_ONLY',report['pack'],report['archive'],flush=True)
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='stage':stage(Path(sys.argv[2]),Path(sys.argv[3]))
 elif cmd=='verify-source':verify_source(Path(sys.argv[2]))
 elif cmd=='audit':audit(*map(Path,sys.argv[2:]))
 elif cmd=='baseline-proof':audit(Path(sys.argv[2]),Path(sys.argv[3]),None)
 else:raise SystemExit(2)
