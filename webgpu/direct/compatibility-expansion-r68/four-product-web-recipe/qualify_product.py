#!/usr/bin/env python3
"""Audit actual future product export; prepare isolated proof-only overlay;
admit real log after one externally executed native run. No Godot invocation."""
from pathlib import Path
import argparse,hashlib,json,re,shutil,sys
HERE=Path(__file__).resolve().parent
import export_once as ex
FIXTURE=HERE/'proof_r68_product_native.gd'
FIXTURE_SHA='803178971dc1ccbd4c3385cb6a5929b222f553f525d73af05cd237af2b936854'
def need(ok,msg):ex.need(ok,msg)
def sha(p):return ex.sha(p)
def bsha(b):return hashlib.sha256(b).hexdigest()
def write(p,d):
 with p.open('x') as f:json.dump(d,f,sort_keys=True,indent=2);f.write('\n')
def audit_export(export_dir,export_sha):
 base,source,imports,_=ex.audit()
 rp=export_dir/'export-receipt.json';need(re.fullmatch('[0-9a-f]{64}',export_sha) and sha(rp)==export_sha,'actual new export receipt exact input')
 r=json.loads(rp.read_text());need(r['schema']=='vc-r68-actual-four-product-export/1' and r['actual_export'] is True and r['post_export_route_proof_pending'] is True and r['actual_product_runtime_pending'] is True and r['r67_source_receipt_sha256']==ex.PINS[ex.PROOF] and not r['browser'] and not r['public'] and r['pack_sha256'] not in ex.OLD,'honest new R67 export')
 project=export_dir/'project';post=ex.rows(project);postimports=ex.rows(project,True);full=ex.rows(project,all_files=True)
 need(all(post.get(k)==v for k,v in source.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in source for k in set(post)-set(source)) and ex.manifest(post)==r['source'] and postimports==imports and ex.manifest(postimports)==r['imports'],'exact post-export R67 product source/import closure')
 need(sha(export_dir/'export.log')==r['export_log_sha256'] and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',(export_dir/'export.log').read_text()),'actual clean export log')
 for n,v in r['files'].items():
  p=export_dir/'output'/n;need(Path(n).name==n and p.is_file() and not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'exact actual output '+n)
 need(set(r['files'])=={p.name for p in (export_dir/'output').iterdir()},'exact output files')
 sys.path.insert(0,str(ex.HELPER.parent));from inspect_spacing_pck import Pack,inspect_spacing
 pack=export_dir/'output'/(ex.STEM+'.pck');need(sha(pack)==r['pack_sha256'],'actual new pack bytes')
 p=Pack(pack);need(inspect_spacing(pack,ex.SCENE,ex.REQUIRED,ex.EXCLUDED)==r['packed_resource_proof'],'actual packed title, motion, squad, HUD, lease and fixture exclusion')
 packed={k:bsha(p.read(k)) for k in sorted(p.entries) if k.startswith('.godot/imported/')}
 need(len(packed)==229 and all(postimports.get(k)==v for k,v in packed.items()) and set(postimports)-set(packed)=={k for k in postimports if k.endswith('.md5')},'actual all packed import payloads')
 remaps={}
 for k in p.entries:
  if not k.endswith('.import'):continue
  raw=p.read(k).decode().rstrip('\0').strip();text=(project/k).read_text();need(raw==text.split('[deps]')[0].strip(),'exact actual remap '+k)
  d=re.search(r'^dest_files=\["res://([^"]+)"\]$',text,re.M);s=re.search(r'^source_file="res://([^"]+)"$',text,re.M)
  need(d and s and d[1] in packed and s[1] in post and d[1] not in remaps,'actual unique imported source/destination')
  remaps[d[1]]={'source':s[1],'import_path':k,'packed_remap_sha256':bsha(p.read(k))}
 need(set(remaps)==set(packed),'all actual remapped imports')
 meta={}
 for k in ('.godot/global_script_class_cache.cfg','.godot/uid_cache.bin'):
  need(p.read(k)==(project/k).read_bytes(),'actual packed metadata '+k);meta[k]=sha(project/k)
 need(sha(FIXTURE)==FIXTURE_SHA,'exact new proof-only fixture source')
 a={'schema':'vc-r68-post-export-product-byte-audit/1','pass':True,'export_receipt_sha256':export_sha,'pack_sha256':r['pack_sha256'],'source':r['source'],'imports':r['imports'],'full_tree':ex.manifest(full),'packed_import_count':len(packed),'packed_imports':packed,'runtime_remaps':remaps,'packed_metadata':meta,'proof_fixture_sha256':FIXTURE_SHA,'browser':False,'actual_gpu':False,'public':False}
 return a,full,r
def prepare(export_dir,export_sha,target):
 audit,full,r=audit_export(export_dir,export_sha);need(not target.exists() and target.parent.is_dir() and not target.resolve().is_relative_to(export_dir.resolve()),'fresh separate proof target')
 size=sum(p.stat().st_size for p in (export_dir/'project').rglob('*') if p.is_file());need(shutil.disk_usage(target.parent).free>=size+128*1024**2,'disk guard')
 target.mkdir();shutil.copytree(export_dir/'project',target/'project',copy_function=shutil.copy2)
 need(ex.rows(target/'project',all_files=True)==full,'exact independent native proof copy')
 for p in (export_dir/'project').rglob('*'):
  if p.is_file():
   q=target/'project'/p.relative_to(export_dir/'project');need((p.stat().st_dev,p.stat().st_ino)!=(q.stat().st_dev,q.stat().st_ino),'no source hardlinks')
 dst=target/'project'/FIXTURE.name;need(not dst.exists(),'new proof-only path');shutil.copy2(FIXTURE,dst)
 for n in ('data','cache','config'):(target/n).mkdir()
 write(target/'post-export-byte-audit.json',audit)
 return {'prepared':True,'actual_native_run':False,'proof_target':str(target),'fixture':FIXTURE.name,'pack_sha256':r['pack_sha256']}
def admit(export_dir,export_sha,target):
 audit,full,r=audit_export(export_dir,export_sha)
 need(json.loads((target/'post-export-byte-audit.json').read_text())==audit,'exact actual proof target byte audit')
 expected={**full,FIXTURE.name:FIXTURE_SHA};need(ex.rows(target/'project',all_files=True)==expected,'proof-only fixture, no change to actual exported native source')
 need((target/'native.exit').read_text().strip()=='0','actual native proof process exit')
 text=(target/'native.log').read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean product state log')
 marks=[x.split('R68_FOUR_PRODUCT_NATIVE_PROOF ',1)[1] for x in text.splitlines() if x.startswith('R68_FOUR_PRODUCT_NATIVE_PROOF ')]
 need(len(marks)==1,'one actual native product marker')
 q=json.loads(marks[0]);title=q.get('actual_title_button',{});s=q.get('squad',{});motion=q.get('motion',{})
 need(q['schema']=='vc-r68-four-product-native-proof/1' and q['pass'] and q['failures']==[] and q['synthetic_host_attestation_for_native_state_only'] and not q['actual_gpu'] and not q['actual_browser_overlay'] and not q['actual_pixels'],'actual native state synthetic lease only')
 need(title=={'name':'NewSpacingFour','text':'開始戰局  ›','visible':True} and q['active_actual_viewport_disable_3d'] is True and q['expired_actual_viewport_disable_3d'] is False and q['paused_actual_viewport_disable_3d'] is False and q['expired_tick']>q['active_tick'] and q['actual_user_pause'],'actual title callback, lease and restoration')
 need(s['arrived']==s['ordered']==s['distinct_goals']==s['fixture_units']==12 and s['paid_production_tested'] is False,'actual native squad scenario, not paid production')
 need(motion['hp_after']<motion['hp_before'] and motion['actual_attack_clip']=='attack' and motion['synthetic_commit'] is False and motion['fixture_spawn_only'] is True,'actual damage commit and authored attack clip')
 result={'schema':'vc-r68-actual-post-export-four-product-native-proof/1','pass':True,'actual_native_run':True,'process_exit':0,'export_receipt_sha256':export_sha,'pack_sha256':r['pack_sha256'],'source':r['source'],'imports':r['imports'],'byte_audit_sha256':sha(target/'post-export-byte-audit.json'),'raw_native_log_sha256':sha(target/'native.log'),'actual':q,'browser':False,'actual_gpu':False,'public':False}
 write(target/'post-export-product-native-proof.json',result)
 return result
def main():
 p=argparse.ArgumentParser();p.add_argument('--export',type=Path,required=True);p.add_argument('--export-sha256',required=True);g=p.add_mutually_exclusive_group();g.add_argument('--prepare-proof',type=Path);g.add_argument('--admit-proof',type=Path);a=p.parse_args()
 if a.prepare_proof:r=prepare(a.export,a.export_sha256,a.prepare_proof)
 elif a.admit_proof:r=admit(a.export,a.export_sha256,a.admit_proof)
 else:r,_,_=audit_export(a.export,a.export_sha256);r={k:v for k,v in r.items() if k not in ('packed_imports','runtime_remaps')}
 print(json.dumps(r,sort_keys=True,indent=2))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
