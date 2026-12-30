#!/usr/bin/env python3
"""Read-only audit; optional copy of exact post-export project; admission of
already completed one-shot native log. Never starts Godot or browser."""
from pathlib import Path
import argparse,hashlib,json,re,shutil,sys
HERE=Path(__file__).resolve().parent
EX=Path('/workspace/scratch/539b1a9434de/vc-r65-native-lease-export')
EXPORT_SHA='50f7f2235aaa98770086816c9569a80bd03c93368924978e867f4f588586675b'
PACK='782a915b7a6f27f255d9a88a1615441b52d1870b3b0572a004089eaf0a058250'
SOURCE=[1884,'546546750cc4ab3b006f29d362b418ac2b2525e5525bf60a266b856615aac800']
IMPORTS=[458,'3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e']
STEM='frontier-r61-native-presentation-lease'
ENGINE_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
HELPER=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
HELPER_SHA='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db'
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def rows(root,mode='source'):
 out={}
 for p in root.rglob('*'):
  need(not p.is_symlink(),'symlink in exact closure '+str(p))
  if not p.is_file():continue
  rel=p.relative_to(root)
  if mode=='import':
   if rel.parts[:2]!=('.godot','imported'):continue
  elif mode=='source' and any(x.startswith('.') for x in rel.parts):continue
  out[str(rel)]=sha(p)
 return out
def manifest(d):return [len(d),bsha(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode())]
def write(path,data):
 with path.open('x') as f:json.dump(data,f,sort_keys=True,indent=2);f.write('\n')
def audit():
 p=EX/'export-receipt.json';need(sha(p)==EXPORT_SHA,'exact actual export receipt')
 r=json.loads(p.read_text());need(r['actual_export'] is True and r['post_export_route_proof_pending'] is True and r['pack_sha256']==PACK and r['source']==SOURCE and r['imports']==IMPORTS and not r['browser'] and not r['public'],'actual isolated export status')
 need(sha(EX/'export.log')==r['export_log_sha256'],'exact actual export log')
 log=(EX/'export.log').read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in log and 'DONE' in log and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',log),'actual export log completed cleanly')
 for n,v in r['files'].items():
  p=EX/'output'/n;need(Path(n).name==n and p.is_file() and not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'exact output '+n)
 need(set(p.name for p in (EX/'output').iterdir())==set(r['files']),'exact actual output closure')
 project=EX/'project';src=rows(project);imports=rows(project,'import');full=rows(project,'full');need(manifest(src)==SOURCE and manifest(imports)==IMPORTS,'exact post-export source and import closure')
 need(sha(HELPER)==HELPER_SHA,'exact PCK parser')
 sys.path.insert(0,str(HELPER.parent));from inspect_spacing_pck import Pack,inspect_spacing
 packpath=EX/'output'/(STEM+'.pck');p=Pack(packpath)
 prior=r['packed_resource_proof'];actual=inspect_spacing(packpath,'res://frontier_r51_spacing_view.tscn',list(prior['compiled_scripts']),['frontier_r48_timber_worker_spacing_candidate.gd','proof_r48_timber_worker_spacing.gd','proof_r49_timber_native_traffic.gd','proof_r50_timber_reserved_contacts.gd','proof_r51_spacing_native_route.gd','r39_six_bridge_proof.gd','proof_r55_spacing_three_native.gd','proof_r62_native_lease.gd'])
 need(actual==prior and 'frontier_r61_native_presentation_bridge.gd' in actual['compiled_scripts'],'actual packed new native lease executable')
 packed={k:bsha(p.read(k)) for k in sorted(p.entries) if k.startswith('.godot/imported/')}
 need(len(packed)==229 and all(imports.get(k)==v for k,v in packed.items()) and set(imports)-set(packed)=={k for k in imports if k.endswith('.md5')},'all exact packed imported payloads and editor metadata excluded')
 remaps={}
 for k in sorted(p.entries):
  if not k.endswith('.import'):continue
  raw=p.read(k).decode().rstrip('\0').strip();text=(project/k).read_text()
  need(raw==text.split('[deps]')[0].strip(),'actual runtime remap '+k)
  dest=re.search(r'^dest_files=\["res://([^"]+)"\]$',text,re.M);source=re.search(r'^source_file="res://([^"]+)"$',text,re.M)
  need(dest and source and dest[1] in packed and source[1] in src,'exact source/destination remap '+k)
  need(dest[1] not in remaps,'duplicate import destination')
  remaps[dest[1]]={'source':source[1],'import_path':k,'packed_remap_sha256':bsha(p.read(k))}
 need(set(remaps)==set(packed),'one-to-one packed import remaps')
 meta={}
 for k in ('.godot/global_script_class_cache.cfg','.godot/uid_cache.bin'):
  need(p.read(k)==(project/k).read_bytes(),'actual runtime metadata '+k);meta[k]=sha(project/k)
 js=(EX/'output'/(STEM+'.js')).read_text()
 need(all(x in js for x in ('Engine.load = function (basePath, size)','promise.then(function (response)','const cloned = new Response(response.clone().body','initPromise = doInit(loadPromise);',"this.persistentPaths = parse('persistentPaths', this.persistentPaths);")),'actual retained wasm response contract')
 return {'schema':'vc-r65-post-export-byte-audit/1','pass':True,'actual_export_receipt_sha256':EXPORT_SHA,'actual_pack_sha256':PACK,'source':SOURCE,'imports':IMPORTS,'full_tree':manifest(full),'packed_import_count':len(packed),'packed_imports':packed,'runtime_import_remaps':remaps,'packed_runtime_metadata':meta,'actual_gpu':False,'browser':False,'public':False},full
def prepare(target):
 auditrow,full=audit();target=target.absolute()
 need(not target.exists() and target.parent.is_dir() and not target.resolve().is_relative_to(EX.resolve()) and not EX.resolve().is_relative_to(target.resolve()),'fresh isolated proof target')
 size=sum(p.stat().st_size for p in (EX/'project').rglob('*') if p.is_file());need(shutil.disk_usage(target.parent).free>=size+128*1024**2,'disk guard')
 target.mkdir();shutil.copytree(EX/'project',target/'project',copy_function=shutil.copy2)
 need(rows(target/'project','full')==full,'independent exact source tree')
 for p in (EX/'project').rglob('*'):
  if p.is_file():
   q=target/'project'/p.relative_to(EX/'project');need((p.stat().st_dev,p.stat().st_ino)!=(q.stat().st_dev,q.stat().st_ino),'no base hardlinks')
 for n in ('data','cache','config'):(target/n).mkdir()
 write(target/'post-export-byte-audit.json',auditrow)
 return {'prepared':True,'proof_target':str(target),'byte_audit_sha256':sha(target/'post-export-byte-audit.json'),'actual_native_run':False}
def admit(target):
 current,full=audit();saved=json.loads((target/'post-export-byte-audit.json').read_text());need(current==saved,'exact prepared post-export byte audit')
 need(rows(target/'project','full')==full,'native proof altered exact tree')
 need((target/'native.exit').read_text().strip()=='0','actual native exit code not zero')
 log=(target/'native.log').read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in log and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',log),'actual native run clean')
 marks=[x.split('R62_NATIVE_LEASE_STATE_MACHINE ',1)[1] for x in log.splitlines() if x.startswith('R62_NATIVE_LEASE_STATE_MACHINE ')]
 need(len(marks)==1,'exact one native state proof marker')
 p=json.loads(marks[0]);need(p['schema']=='vc-r62-native-presentation-state-machine-proof/1' and p['pass'] is True and p['failures']==[] and p['headless'] is True and p['synthetic_host_attestation_for_native_state_only'] is True and all(p[k] is False for k in ('actual_gpu','actual_browser_overlay','actual_pixels','screenshot','export','deployment')),'actual synthetic state proof only')
 need(p['actual_session']>0 and isinstance(p['actual_model_instance'],str) and p['active_actual_viewport_disable_3d'] is True and p['expired_actual_viewport_disable_3d'] is False and p['actual_expiry_reason']=='lease_expired' and p['expired_tick']>p['active_tick']>=p['opening_tick'] and p['last_tick']>=p['actual_paused_tick']>=p['expired_tick'] and p['actual_user_pause'] is True and p['paused_actual_viewport_disable_3d'] is False,'actual native lease state and tick progression')
 result={'schema':'vc-r65-actual-post-export-native-lease-route-proof/1','pass':True,'actual_native_run':True,'process_exit':0,'actual_export_receipt_sha256':EXPORT_SHA,'actual_pack_sha256':PACK,'byte_audit_sha256':sha(target/'post-export-byte-audit.json'),'raw_native_log_sha256':sha(target/'native.log'),'engine_sha256':ENGINE_SHA,'source':SOURCE,'imports':IMPORTS,'actual':p,'actual_gpu':False,'browser':False,'public':False}
 write(target/'post-export-native-admission.json',result)
 return result
def main():
 ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group();g.add_argument('--prepare-proof',type=Path);g.add_argument('--admit-proof',type=Path);a=ap.parse_args()
 if a.prepare_proof:result=prepare(a.prepare_proof)
 elif a.admit_proof:result=admit(a.admit_proof)
 else:
  r,_=audit();result={k:v for k,v in r.items() if k not in ('packed_imports','runtime_import_remaps')}
 print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
