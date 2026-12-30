#!/usr/bin/env python3
"""One distinctly new actual native proof on exact post-export imported bytes.
Preserves R55's original HOLD. No new export, browser or deployment."""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,subprocess,sys,time
HERE=Path(__file__).resolve().parent
LANE=Path('/tmp/vc-r55-prep/native-four-integration')
PIN_HELPERS={'prepare_target.py':'cb4a3dd338710f8b2b2919f1c84db4720e9defbbed97bbd9faf0583a16da6f74','qualify_once.py':'8c59556e3925524d5c4bbe262a4392280d066690ca75d9423bde9b5d13593081','export_once.py':'d6e45c9504adf9472eae152eb8d4593be5446f9f323e3b2e2b00a52654dec948','inspect_spacing_pck.py':'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db'}
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def md5(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'md5').hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
 if not ok:raise ValueError(msg)
for p,h in PIN_HELPERS.items():ck(sha(LANE/p)==h,'exact helper '+p)
sys.path.insert(0,str(LANE))
from prepare_target import BASE,OUT,ENGINE,ENGINE_SHA,MODEL_SHA,R49_SHA,TEMPLATE_SHA,PROOF,rows,manifest,audit
from qualify_once import verify_actual,MARK
from export_once import STEM,SCENE,REQUIRED,EXCLUDED,OUTPUT
from inspect_spacing_pck import Pack,inspect_spacing
HELD=Path('/tmp/vc-r55-native-four-export')
SCRATCH=Path('/tmp/vc-r55-native-four-export-source/project')
HOLD_SHA='6a1516d8be717b30ca06e842fb229a53f80dc3dfc089d2256b2cdbf855e35015'
PRIOR_SHA='eb743fa3a39fed170ed46aa86af0ea0a983371f5bd8428b145c0a8e8b2212fc0'
PACK_SHA='aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41'
POST_SOURCE=[1880,'1ab67c2b29ff0a9b4ee2e5e01871b415d040e0b94c9c1cb37d580b80da4a5a79']
POST_IMPORTS=[458,'3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e']
CONFIG={'project.godot':'ce91a45a402f4efd007c9c52d4344e4f10530063df312beb478acf23c5c8cb87','export_presets.cfg':'2d57477434497e5c945f0528b2f709284a70a06e7d0e4b2e12335719214766e6'}
META=['.godot/global_script_class_cache.cfg','.godot/uid_cache.bin']
PRIOR=OUT/'native-qualification'/'actual-native-route-proof.json'
DEFAULT_RUN=Path('/tmp/vc-r56-post-export-native')
def exact_file(p,h):ck(p.is_file() and not p.is_symlink() and sha(p)==h,'exact file '+str(p))
def clean_json(v):return json.dumps(v,sort_keys=True,indent=2)+'\n'
def write_new(path,v):
 with path.open('x') as f:f.write(clean_json(v))
def parse_md5(p):
 r=dict(re.findall(r'^(\w+)="([a-f0-9]{32})"$',p.read_text(),re.M));ck(set(r)=={'source_md5','dest_md5'},'editor MD5 shape');return r
def all_rows(project):
 result={}
 for p in project.rglob('*'):
  ck(not p.is_symlink(),'symlink in closure')
  if p.is_file():result[str(p.relative_to(project))]=sha(p)
 return result
def audit_candidate():
 exact_file(HELD/'export-held-evidence.json',HOLD_SHA); hold=json.loads((HELD/'export-held-evidence.json').read_text())
 ck(hold['gated_export_pass'] is False and hold['failure']=='ValueError: export changed source/imports' and hold['actual_export_process'] is True and hold['changed_source_excluding_intentional_config_and_new_uid']==[],'original export explicitly held')
 ck(not (HELD/'export-receipt.json').exists(),'held export not a qualified export')
 exact_file(PRIOR,PRIOR_SHA); prior=json.loads(PRIOR.read_text());ck(prior['pass'] is True and prior['process_exit']==0 and prior['native_run'] is True,'actual original native proof')
 verify_actual(prior['route']);exact_file(PRIOR.parent/'native.log',prior['run_log_sha256'])
 original,imports,patch,expected=audit(BASE)
 src=rows(SCRATCH);newimports=rows(SCRATCH,True)
 ck(list(manifest(src))==POST_SOURCE and list(manifest(newimports))==POST_IMPORTS and hold['actual_export_scratch_source']==POST_SOURCE and hold['actual_export_scratch_imports']==POST_IMPORTS,'exact held post-export closure')
 expected={**expected,**CONFIG}
 ck(all(src.get(k)==v for k,v in expected.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in expected for k in set(src)-set(expected)),'no changed program/assets/config besides intentional config and new UID')
 ck(src.get('frontier_r50_timber_reserved_contacts_candidate.gd')==MODEL_SHA and src.get('frontier_r49_timber_native_traffic_candidate.gd')==R49_SHA,'unchanged model and traffic')
 changed=[{'path':k,'before':imports.get(k),'after':newimports.get(k)} for k in sorted(set(imports)|set(newimports)) if imports.get(k)!=newimports.get(k)]
 ck(changed==sorted(hold['changed_imports'],key=lambda x:x['path']) and len(changed)==52,'exact held import changes')
 records=hold['actual_files_unqualified'];ck(set(records)==OUTPUT|{'export.log'},'held export file closure')
 for n,r in records.items():
  ck(Path(n).name==n and (HELD/n).stat().st_size==r['bytes'],'exact held file size '+n);exact_file(HELD/n,r['sha256'])
 log=(HELD/'export.log').read_text();ck('Godot Engine v4.6.3.stable.official.7d41c59c4' in log and 'DONE' in log and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',log),'actual completed export process log')
 packpath=HELD/(STEM+'.pck');exact_file(packpath,PACK_SHA);p=Pack(packpath);packproof=inspect_spacing(packpath,SCENE,REQUIRED,EXCLUDED)
 packedimports={k:bsha(p.read(k)) for k in sorted(p.entries) if k.startswith('.godot/imported/')}
 ck(len(packedimports)==229 and all(newimports.get(k)==v for k,v in packedimports.items()),'all exact packed imported payloads')
 ck(set(newimports)-set(packedimports)=={k for k in newimports if k.endswith('.md5')} and len(set(newimports)-set(packedimports))==229,'all editor metadata excluded and no payload omitted')
 remaps={}
 for k in sorted(p.entries):
  if not k.endswith('.import'):continue
  raw=p.read(k).decode().rstrip('\0').strip();text=(SCRATCH/k).read_text()
  ck(raw==text.split('[deps]')[0].strip(),'exact exported runtime import remap '+k)
  d=re.search(r'^dest_files=\["res://([^"]+)"\]$',text,re.M);s=re.search(r'^source_file="res://([^"]+)"$',text,re.M)
  ck(bool(d and s),'exact one import source/dest '+k);ck(d[1] in packedimports and s[1] in src,'actual import remap path '+k)
  remaps[d[1]]={'source':s[1],'import_path':k,'packed_remap_sha256':bsha(p.read(k))}
 ck(len(remaps)==229 and set(remaps)==set(packedimports),'exact one-to-one packed import remaps')
 sc=[c for c in changed if c['path'].endswith('.scn')];ms=[c for c in changed if c['path'].endswith('.md5')]
 ck(len(sc)==len(ms)==26,'26 changed scenes and metadata')
 md5_evidence=[]
 for c in sc:
  dest=c['path'];meta=dest[:-4]+'.md5';ck(meta in {x['path'] for x in ms} and meta not in p.entries,'paired editor-only metadata')
  old,new=parse_md5(BASE/meta),parse_md5(SCRATCH/meta);source=remaps[dest]['source'];srcmd5=md5(SCRATCH/source);old_actual=md5(BASE/dest);new_actual=md5(SCRATCH/dest)
  ck(old['source_md5']==new['source_md5']==srcmd5,'exact unchanged underlying source '+dest)
  ck(new['dest_md5']==new_actual==hashlib.md5(p.read(dest)).hexdigest() and old['dest_md5']!=old_actual,'old stale scene metadata vs new actual packed scene '+dest)
  md5_evidence.append({'scene':dest,'source':source,'source_md5':srcmd5,'old_metadata_dest_md5':old['dest_md5'],'old_actual_scene_md5':old_actual,'post_metadata_and_packed_scene_md5':new_actual})
 metadata={}
 for k in META:
  ck(p.read(k)==(SCRATCH/k).read_bytes(),'exact packed runtime cache '+k);metadata[k]=sha(SCRATCH/k)
 h=(HELD/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',h);ck(len(m)==1,'actual HTML engine config');cfg=json.loads(m[0]);sizes=cfg.get('fileSizes',{})
 ck(cfg.get('executable')==STEM and cfg.get('mainPack',STEM+'.pck')==STEM+'.pck' and 'const GODOT_THREADS_ENABLED = false;' in h and cfg.get('experimentalVK') is False and not cfg.get('serviceWorker') and cfg.get('gdextensionLibs')==[] and sizes.get(STEM+'.pck')==records[STEM+'.pck']['bytes'] and sizes.get(STEM+'.wasm')==records[STEM+'.wasm']['bytes'],'exact no-thread generated config')
 js=(HELD/(STEM+'.js')).read_text();ck(all(x in js for x in ('Engine.load = function (basePath, size)','promise.then(function (response)','const cloned = new Response(response.clone().body','initPromise = doInit(loadPromise);',"this.persistentPaths = parse('persistentPaths', this.persistentPaths);")),'retained WASM clone contract')
 packproof['generated_html']={'sha256':records[STEM+'.html']['sha256'],'fileSizes':sizes,'retained_response_clone_verified':True}
 evidence={'schema':'vc-r56-held-post-export-source-pack-byte-audit/1','old_export_remains_held':True,'original_hold_sha256':HOLD_SHA,'prior_native_proof_sha256':PRIOR_SHA,'post_source':POST_SOURCE,'post_imports':POST_IMPORTS,'packed_import_count':len(packedimports),'packed_imports':packedimports,'runtime_import_remaps':remaps,'old_stale_scene_metadata':md5_evidence,'packed_project_runtime_metadata':metadata,'pack_sha256':PACK_SHA,'packed_resource_proof':packproof,'actual_unqualified_outputs':records,'no_new_export':True,'browser':False,'public':False}
 return evidence,src,newimports,metadata,all_rows(SCRATCH)
def run_once(out):
 evidence,src,newimports,meta,complete=audit_candidate()
 out=out.resolve();ck(out not in SCRATCH.parents and SCRATCH not in out.parents and out!=HELD and not out.exists() and out.parent.is_dir(),'fresh private run path')
 needbytes=sum(f.stat().st_size for f in SCRATCH.rglob('*') if f.is_file())
 ck(shutil.disk_usage(out.parent).free>=needbytes+70*1024*1024,'insufficient space for independent full copy/logs')
 out.mkdir();write_new(out/'post-export-byte-audit.json',evidence)
 project=out/'project';shutil.copytree(SCRATCH,project,symlinks=False)
 ck(all_rows(project)==complete and rows(project)==src and rows(project,True)==newimports and all(sha(project/k)==h for k,h in meta.items()),'copied exact entire post-export source')
 for n in ('data','cache','config'):(out/n).mkdir()
 env=dict(os.environ,XDG_DATA_HOME=str(out/'data'),XDG_CACHE_HOME=str(out/'cache'),XDG_CONFIG_HOME=str(out/'config'))
 log=out/'native.log';start=time.monotonic();code=-1;error=None
 try:
  with log.open('x') as f:code=subprocess.run([str(ENGINE),'--headless','--path',str(project),'--script','res://'+PROOF],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=300).returncode
 except subprocess.TimeoutExpired:error='bounded timeout; no retry'
 except Exception as e:error=str(e)
 r={'schema':'vc-r56-actual-post-export-native-route-qualification/1','pass':False,'native_run':True,'browser':False,'new_export':False,'engine_sha256':ENGINE_SHA,'old_export_remains_held':True,'original_hold_sha256':HOLD_SHA,'actual_prior_native_proof_sha256':PRIOR_SHA,'post_export_byte_audit_sha256':sha(out/'post-export-byte-audit.json'),'actual_post_export_source':POST_SOURCE,'actual_post_export_imports':POST_IMPORTS,'actual_pack_sha256':PACK_SHA,'process_exit':code,'elapsed_seconds':round(time.monotonic()-start,3),'actual_post_export_native_log_sha256':sha(log),'error':error}
 try:
  ck(error is None and code==0,'one native run failed')
  txt=log.read_text();ck('Godot Engine v4.6.3.stable.official.7d41c59c4' in txt and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',txt),'actual runtime error')
  marker=[l.split(MARK,1)[1] for l in txt.splitlines() if l.startswith(MARK)]
  ck(len(marker)==1,'actual route marker');r['route']=json.loads(marker[0]);verify_actual(r['route'])
  ck(rows(project)==src and rows(project,True)==newimports and all(sha(project/k)==h for k,h in meta.items()),'native proof altered meaningful source/import/runtime closure')
  ck(all_rows(SCRATCH)==complete,'held scratch mutated')
  verify,_,_,_,_=audit_candidate();ck(verify==evidence,'held export or original evidence changed after proof')
  fresh=[str(f.relative_to(out/'data')) for f in (out/'data').rglob('*') if f.is_file()]
  ck(all('/logs/' in '/'+p for p in fresh),'unexpected fresh storage payload');r['fresh_xdg_files']=fresh;r['pass']=True
 except Exception as e:r['error']=str(e)
 proofpath=out/'actual-post-export-native-route-proof.json';write_new(proofpath,r)
 if r['pass']:
  admit={'schema':'vc-r56-private-post-export-candidate-admission/1','pass':True,'private':True,'public':False,'actual_original_export_process':True,'old_original_export_gate_remains_held':True,'no_new_export':True,'browser':False,'stem':STEM,'main_scene':SCENE,'engine_sha256':ENGINE_SHA,'template_sha256':TEMPLATE_SHA,'original_hold_sha256':HOLD_SHA,'prior_native_proof_sha256':PRIOR_SHA,'actual_post_export_native_proof_sha256':sha(proofpath),'actual_post_export_native_log_sha256':sha(log),'post_export_byte_audit_sha256':sha(out/'post-export-byte-audit.json'),'actual_post_export_source':POST_SOURCE,'actual_post_export_imports':POST_IMPORTS,'model_source_sha256':MODEL_SHA,'traffic_source_sha256':R49_SHA,'pack_sha256':PACK_SHA,'actual_outputs':evidence['actual_unqualified_outputs'],'packed_resource_proof':evidence['packed_resource_proof'],'renderer_source_activation_pending':True}
  write_new(out/'candidate-admission-receipt.json',admit)
 print(clean_json({k:v for k,v in r.items() if k!='route'}));return r['pass']
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--audit-only',action='store_true');ap.add_argument('--out',type=Path,default=DEFAULT_RUN);a=ap.parse_args()
 if a.audit_only:
  e,_,_,_,_=audit_candidate();print(clean_json({k:v for k,v in e.items() if k not in ['packed_imports','runtime_import_remaps','packed_resource_proof','old_stale_scene_metadata','actual_unqualified_outputs']}))
 else:raise SystemExit(0 if run_once(a.out) else 1)
