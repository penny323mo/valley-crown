#!/usr/bin/env python3
"""R74 evidence-only correction after actual native/export PASS. Preserve
original malformed byte audit; recompute exact pack and admit existing log.
No Godot/export/browser invocation or proof re-execution."""
from pathlib import Path
import argparse,hashlib,json,re,shutil,sys
HERE=Path(__file__).resolve().parent
import export_once as ex
FIXTURE=HERE/'native/proof_r74_native_combined.gd'
FIXTURE_SHA='286b2fc52b8632b68d80e1ed5e4779576c476a32a4386316907d531de9e90674'
def need(ok,msg):ex.need(ok,msg)
def sha(p):return ex.sha(p)
def bsha(b):return hashlib.sha256(b).hexdigest()
def write(p,d):
 with p.open('x') as f:json.dump(d,f,sort_keys=True,indent=2);f.write('\n')
def audit_export(export_dir,export_sha):
 base,source,imports,_=ex.audit()
 rp=export_dir/'export-receipt.json';need(re.fullmatch('[0-9a-f]{64}',export_sha) and sha(rp)==export_sha,'actual new export receipt exact input')
 r=json.loads(rp.read_text());need(r['schema']=='vc-r74-actual-native-product-export/1' and r['actual_export'] is True and r['post_export_route_proof_pending'] is True and r['actual_gpu_browser_pending'] is True and r['actual_native_hd_hud_proof']==ex.verify_native() and r['actual_corrected_hud_source_receipt_sha256']==ex.PINS[ex.PROOF] and not r['browser'] and not r['public'] and r['pack_sha256'] not in ex.OLD,'honest new R67 export')
 project=export_dir/'project';post=ex.rows(project);postimports=ex.rows(project,True);full=ex.rows(project,all_files=True)
 need(all(post.get(k)==v for k,v in source.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in source for k in set(post)-set(source)) and ex.manifest(post)==r['source'] and postimports==imports and ex.manifest(postimports)==r['imports'],'exact post-export R67 product source/import closure')
 need(sha(export_dir/'export.log')==r['export_log_sha256'] and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',(export_dir/'export.log').read_text()),'actual clean export log')
 for n,v in r['files'].items():
  p=export_dir/'output'/n;need(Path(n).name==n and p.is_file() and not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'exact actual output '+n)
 need(set(r['files'])=={p.name for p in (export_dir/'output').iterdir()},'exact output files')
 sys.path.insert(0,str(ex.HELPER.parent));from inspect_spacing_pck import Pack,inspect_spacing
 pack=export_dir/'output'/(ex.STEM+'.pck');need(sha(pack)==r['pack_sha256'],'actual new pack bytes')
 p=Pack(pack);hd_files=ex.combined.audit()[3];packed_proof=inspect_spacing(pack,ex.SCENE,ex.REQUIRED,ex.EXCLUDED);packed_proof['actual_raw_hd_files']=hd_files
 need(packed_proof==r['packed_resource_proof'] and all(bsha(p.read(n))==h for n,h in hd_files.items()),'actual R74 compiled native HD/HUD and exact raw five HD textures + credits')
 packed={k:bsha(p.read(k)) for k in sorted(p.entries) if k.startswith('.godot/imported/')}
 need(len(packed)==229 and all(postimports.get(k)==v for k,v in packed.items()) and set(postimports)-set(packed)=={k for k in postimports if k.endswith('.md5')},'actual all packed import payloads')
 remaps={};last_remap_text=None
 for k in p.entries:
  if not k.endswith('.import'):continue
  remap_text=p.read(k).decode().rstrip('\0').strip();last_remap_text=remap_text;text=(project/k).read_text();need(remap_text==text.split('[deps]')[0].strip(),'exact actual remap '+k)
  d=re.search(r'^dest_files=\["res://([^"]+)"\]$',text,re.M);s=re.search(r'^source_file="res://([^"]+)"$',text,re.M)
  need(d and s and d[1] in packed and s[1] in post and d[1] not in remaps,'actual unique imported source/destination')
  remaps[d[1]]={'source':s[1],'import_path':k,'packed_remap_sha256':bsha(p.read(k))}
 need(set(remaps)==set(packed),'all actual remapped imports')
 meta={}
 for k in ('.godot/global_script_class_cache.cfg','.godot/uid_cache.bin'):
  need(p.read(k)==(project/k).read_bytes(),'actual packed metadata '+k);meta[k]=sha(project/k)
 need(sha(FIXTURE)==FIXTURE_SHA,'exact new proof-only fixture source')
 a={'schema':'vc-r74-post-export-native-product-byte-audit-corrected/1','pass':True,'export_receipt_sha256':export_sha,'pack_sha256':r['pack_sha256'],'source':r['source'],'imports':r['imports'],'full_tree':ex.manifest(full),'packed_import_count':len(packed),'actual_raw_hd_files':hd_files,'original_malformed_byte_audit_sha256':'07ae053d52df4236ccc171b01849ce7dda443f5e24f6cbe4d7135b763f86e195','correction_reason':'original raw HD dictionary was shadowed by final import remap text during evidence serialization; all actual package/import/HD checks independently recomputed','packed_imports':packed,'runtime_remaps':remaps,'packed_metadata':meta,'proof_fixture_sha256':FIXTURE_SHA,'browser':False,'actual_gpu':False,'public':False}
 return a,full,r
def proof_config(project):
 data=(project/'export_presets.cfg').read_bytes();marker=b'proof_r62_native_lease.gd.uid"'
 need(data.count(marker)==1,'exact proof-only export fence anchor')
 return data.replace(marker,b'proof_r62_native_lease.gd.uid,proof_r74_native_combined.gd,proof_r74_native_combined.gd.uid"')
def prepare(export_dir,export_sha,target):
 audit,full,r=audit_export(export_dir,export_sha);need(not target.exists() and target.parent.is_dir() and not target.resolve().is_relative_to(export_dir.resolve()),'fresh separate proof target')
 size=sum(p.stat().st_size for p in (export_dir/'project').rglob('*') if p.is_file());need(shutil.disk_usage(target.parent).free>=size+128*1024**2,'disk guard')
 target.mkdir();shutil.copytree(export_dir/'project',target/'project',copy_function=shutil.copy2)
 need(ex.rows(target/'project',all_files=True)==full,'exact independent native proof copy')
 for p in (export_dir/'project').rglob('*'):
  if p.is_file():
   q=target/'project'/p.relative_to(export_dir/'project');need((p.stat().st_dev,p.stat().st_ino)!=(q.stat().st_dev,q.stat().st_ino),'no source hardlinks')
 dst=target/'project'/FIXTURE.name;need(not dst.exists(),'new proof-only path');shutil.copy2(FIXTURE,dst)
 (target/'project'/'export_presets.cfg').write_bytes(proof_config(export_dir/'project'))
 for n in ('data','cache','config'):(target/n).mkdir()
 write(target/'post-export-byte-audit.json',audit)
 return {'prepared':True,'actual_native_run':False,'proof_target':str(target),'fixture':FIXTURE.name,'pack_sha256':r['pack_sha256']}
def admit(export_dir,export_sha,target):
 audit,full,r=audit_export(export_dir,export_sha)
 original_path=target/'post-export-byte-audit.json'
 need(sha(original_path)==audit['original_malformed_byte_audit_sha256'],'exact preserved malformed original audit')
 original=json.loads(original_path.read_text());need(isinstance(original.get('actual_raw_hd_files'),str) and original['actual_raw_hd_files'].startswith('[remap]'),'original serialized remap text reproduced')
 baseline={**audit,'schema':'vc-r74-post-export-native-product-byte-audit/1','actual_raw_hd_files':original['actual_raw_hd_files']};baseline.pop('original_malformed_byte_audit_sha256');baseline.pop('correction_reason')
 need(original==baseline,'only original evidence serialization field and correction provenance differ')
 corrected_path=target/'post-export-byte-audit-corrected.json'
 need(not corrected_path.exists(),'fresh corrected evidence path only')
 expected={**full,FIXTURE.name:FIXTURE_SHA,'export_presets.cfg':bsha(proof_config(export_dir/'project'))};need(ex.rows(target/'project',all_files=True)==expected,'proof-only fixture, no change to actual exported native source')
 need((target/'native.exit').read_text().strip()=='0','actual native proof process exit')
 text=(target/'native.log').read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean product state log')
 marks=[x.split('R74_NATIVE_PRODUCT_HD_HUD_PROOF ',1)[1] for x in text.splitlines() if x.startswith('R74_NATIVE_PRODUCT_HD_HUD_PROOF ')]
 need(len(marks)==1,'one actual native product marker')
 q=json.loads(marks[0])
 need(q['schema']=='vc-r74-native-product-hd-hud-startup-proof/1' and q['pass'] and q['failures']==[] and q['synthetic_host_attestation_for_native_state_only'] and not q['actual_gpu'] and not q['actual_browser_overlay'] and not q['actual_pixels'],'actual native state synthetic lease only')
 need(q['heartbeat_sequence']>q['frozen_sequence'] and re.fullmatch('[a-f0-9]{64}',q['frozen_digest']) and q['actual_expiry_reason']=='startup_transition_expired' and q['last_tick']>q['frozen_tick'],'actual native unchanged digest heartbeat, resume and expiry proof')
 hd=q.get('actual_native_hd',{});hud=q.get('actual_native_hud',{})
 need(hd.get('schema')=='vc-r70-native-four-hd-bindings/1' and hd.get('native_ground_actual_bound') is True and hd.get('ground_source_pixels')==[2048,2048] and hd.get('ground_source_sha256')==[audit['actual_raw_hd_files']['art/native-r70-hd/leafy_grass_diff_2k.jpg.bin'],audit['actual_raw_hd_files']['art/native-r70-hd/grass_path_2_diff_2k.jpg.bin']],'actual native HD ground binding')
 slots=hd.get('actual_own_warden_structural_slots',[])
 need(any(v['slot']==0 for v in slots) and all(v['diffuse_pixels']==2048 and v['normal_pixels']==v['arm_pixels']==1024 and v['diffuse_sha256']==audit['actual_raw_hd_files']['art/native-r70-hd/modular_fort_01_wall_diff_2k.jpg.bin'] and v['normal_sha256']==audit['actual_raw_hd_files']['art/native-r70-hd/modular_fort_01_wall_nor_gl_derived_1k.png.bin'] and v['arm_sha256']==audit['actual_raw_hd_files']['art/native-r70-hd/modular_fort_01_wall_arm_derived_1k.png.bin'] for v in slots),'actual own structural stone HD binding')
 need(hud.get('schema')=='vc-r72-native-hud-geometry/1' and hud.get('actual_mounted') is True and hud.get('actual_geometry_hold') is False and hud.get('actual_native_command_identity_retained') is True and hud.get('actual_css_scale') is None and hud.get('actual_css_scale_measured') is False and hud.get('actual_layout_scale')==1.0 and hud.get('actual_layout_scale_source')=='native_logical_reference_headless' and hud.get('actual_web_css_viewport')==[] and hud.get('actual_touch_reference_hold') is False and all(hud.get('actual_controls',{}).get(n,{}).get('visible') is True for n in ('header','minimap','pause','menu')),'actual native HUD mounted safe geometry and command identity')

 write(corrected_path,audit)
 result={'schema':'vc-r74-actual-post-export-native-product-proof/1','pass':True,'actual_native_run':True,'process_exit':0,'export_receipt_sha256':export_sha,'pack_sha256':r['pack_sha256'],'source':r['source'],'imports':r['imports'],'byte_audit_sha256':sha(corrected_path),'byte_audit_path':corrected_path.name,'original_malformed_byte_audit_sha256':sha(original_path),'raw_native_log_sha256':sha(target/'native.log'),'actual':q,'browser':False,'actual_gpu':False,'public':False}
 write(target/'post-export-native-product-proof.json',result)
 return result
def main():
 p=argparse.ArgumentParser();p.add_argument('--export',type=Path,required=True);p.add_argument('--export-sha256',required=True);g=p.add_mutually_exclusive_group();g.add_argument('--prepare-proof',type=Path);g.add_argument('--admit-proof',type=Path);a=p.parse_args()
 if a.prepare_proof:raise ValueError('evidence-only correction; no proof target creation or native rerun')
 elif a.admit_proof:r=admit(a.export,a.export_sha256,a.admit_proof)
 else:r,_,_=audit_export(a.export,a.export_sha256);r={k:v for k,v in r.items() if k not in ('packed_imports','runtime_remaps')}
 print(json.dumps(r,sort_keys=True,indent=2))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
