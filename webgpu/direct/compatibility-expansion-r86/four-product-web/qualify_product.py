#!/usr/bin/env python3
"""R79 exact pack byte qualification and independent native proof admission. No Godot/export/browser invocation."""
from pathlib import Path
import argparse,hashlib,json,re,shutil,sys
HERE=Path(__file__).resolve().parent
import export_once as ex
FIXTURE=HERE/'native/proof_r86_native_combined.gd'
FIXTURE_SHA='8bd60ae4eb549d0522d4c70044ad79491a33c1474c5f0d5f91a68c951564d8e9'
def need(ok,msg):ex.need(ok,msg)
def sha(p):return ex.sha(p)
def bsha(b):return hashlib.sha256(b).hexdigest()
def write(p,d):
 with p.open('x') as f:json.dump(d,f,sort_keys=True,indent=2);f.write('\n')
def audit_export(export_dir,export_sha):
 base,source,imports,_=ex.audit()
 rp=export_dir/'export-receipt.json';need(re.fullmatch('[0-9a-f]{64}',export_sha) and sha(rp)==export_sha,'actual new export receipt exact input')
 r=json.loads(rp.read_text());need(r['schema']=='vc-r86-actual-native-product-export/1' and r['actual_export'] is True and r['post_export_route_proof_pending'] is True and r['actual_gpu_browser_pending'] is True and r['actual_native_combined_proof']==ex.verify_native() and r['actual_combined_source_receipt_sha256']==ex.PINS[ex.PROOF] and not r['browser'] and not r['public'] and r['pack_sha256'] not in ex.OLD,'honest new R79 export')
 project=export_dir/'project';post=ex.rows(project);postimports=ex.rows(project,True);full=ex.rows(project,all_files=True)
 need(all(post.get(k)==v for k,v in source.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in source for k in set(post)-set(source)) and ex.manifest(post)==r['source'] and postimports==imports and ex.manifest(postimports)==r['imports'],'exact post-export R79 product source/import closure')
 need(sha(export_dir/'export.log')==r['export_log_sha256'] and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',(export_dir/'export.log').read_text()),'actual clean export log')
 for n,v in r['files'].items():
  p=export_dir/'output'/n;need(Path(n).name==n and p.is_file() and not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'exact actual output '+n)
 need(set(r['files'])=={p.name for p in (export_dir/'output').iterdir()},'exact output files')
 sys.path.insert(0,str(ex.HELPER.parent));from inspect_spacing_pck import Pack,inspect_spacing
 pack=export_dir/'output'/(ex.STEM+'.pck');need(sha(pack)==r['pack_sha256'],'actual new pack bytes')
 p=Pack(pack);hd_files=ex.raw_hd(source);packed_proof=inspect_spacing(pack,ex.SCENE,ex.REQUIRED,ex.EXCLUDED);packed_proof['actual_raw_hd_files']=hd_files
 title_credits={n:source[n] for n in ('art/native-r76-title/ASSET-CONVERSION-RECEIPT.json','art/native-r76-title/TEVY-CASTLE-CC0.json')};packed_proof['actual_title_credits']=title_credits;new_art=ex.raw_new_art(source);packed_proof['actual_new_art_raw_files']=new_art;need(all(bsha(p.read(n))==h for n,h in new_art.items()),'actual packed exact raw new art maps/credits');need(all(bsha(p.read(n))==h for n,h in title_credits.items()),'actual packed title CC0 and conversion provenance')
 need(packed_proof==r['packed_resource_proof'] and all(bsha(p.read(n))==h for n,h in hd_files.items()),'actual R79 compiled native HD/HUD and exact raw five HD textures + credits')
 packed={k:bsha(p.read(k)) for k in sorted(p.entries) if k.startswith('.godot/imported/')}
 need(bool(packed) and all(postimports.get(k)==v for k,v in packed.items()),'every packed imported payload exact source cache')
 remaps={}
 for k in p.entries:
  if not k.endswith('.import'):continue
  remap_text=p.read(k).decode().rstrip('\0').strip();text=(project/k).read_text();need(remap_text==text.split('[deps]')[0].strip(),'exact actual remap '+k)
  d=re.search(r'^dest_files=(\[[^\n]+\])$',text,re.M);s=re.search(r'^source_file="res://([^"]+)"$',text,re.M)
  need(d and s and s[1] in post,'actual imported source/destination')
  dest=json.loads(d[1]);need(len(dest)>0 and all(v.startswith('res://') for v in dest),'actual import destination list')
  for raw_dest in dest:
   v=raw_dest.removeprefix('res://');need(v in packed and v not in remaps,'actual unique packed imported destination '+v)
   remaps[v]={'source':s[1],'import_path':k,'packed_remap_sha256':bsha(p.read(k))}
 # Imported GLB can have generated subresources; all packed cache data
 # must be hash-identical, and all prior R74 imported resources are retained.
 r74path=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-post-proof/post-export-byte-audit.json');r74=json.loads(r74path.read_text())
 need(all(packed.get(k)==v for k,v in r74['packed_imports'].items()),'prior actual R83 imported resources retained')
 title_glb='art/native-r76-title/tevy-castle-keep-lod1-standard.glb'
 need(any(v['source']==title_glb and k.endswith('.scn') for k,v in remaps.items()),'actual packed detailed keep GLB imported scene')
 for tree in ('tevy-norway-spruce-lod2-standard.glb','tevy-scots-pine-lod2-standard.glb'):
  need(any(v['source']=='art/native-r82-environment/'+tree and k.endswith('.scn') for k,v in remaps.items()),'actual packed R82 authentic tree '+tree)
 worker='art/native-r83-workers/vinish-farmer-detail-body.glb'
 need(any(v['source']==worker and k.endswith('.scn') for k,v in remaps.items()),'actual packed corrected worker imported scene')
 for file in ('royal-emblem.png','valley-title-artwork.webp'):
  need(any(v['source']=='art/native-r76-title/'+file for v in remaps.values()),'actual packed R76 title asset '+file)

 meta={}
 for k in ('.godot/global_script_class_cache.cfg','.godot/uid_cache.bin'):
  need(p.read(k)==(project/k).read_bytes(),'actual packed metadata '+k);meta[k]=sha(project/k)
 need(sha(FIXTURE)==FIXTURE_SHA,'exact new proof-only fixture source')
 a={'schema':'vc-r86-post-export-native-product-byte-audit/1','pass':True,'export_receipt_sha256':export_sha,'pack_sha256':r['pack_sha256'],'source':r['source'],'imports':r['imports'],'full_tree':ex.manifest(full),'packed_import_count':len(packed),'actual_raw_hd_files':hd_files,'actual_title_credits':title_credits,'actual_new_art_raw_files':new_art,'packed_imports':packed,'runtime_remaps':remaps,'packed_metadata':meta,'proof_fixture_sha256':FIXTURE_SHA,'browser':False,'actual_gpu':False,'public':False}
 return a,full,r
def proof_config(project):
 data=(project/'export_presets.cfg').read_bytes();marker=b'proof_r62_native_lease.gd.uid"'
 need(data.count(marker)==1,'exact proof-only export fence anchor')
 return data.replace(marker,b'proof_r62_native_lease.gd.uid,proof_r86_native_combined.gd,proof_r86_native_combined.gd.uid"')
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
 audit_path=target/'post-export-byte-audit.json'
 need(json.loads(audit_path.read_text())==audit,'exact independent actual pack byte audit unchanged')

 expected={**full,FIXTURE.name:FIXTURE_SHA,'export_presets.cfg':bsha(proof_config(export_dir/'project'))};need(ex.rows(target/'project',all_files=True)==expected,'proof-only fixture, no change to actual exported native source')
 need((target/'native.exit').read_text().strip()=='0','actual native proof process exit')
 text=(target/'native.log').read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean product state log')
 marks=[x.split('R86_NATIVE_COMBINED_PRODUCT_PROOF ',1)[1] for x in text.splitlines() if x.startswith('R86_NATIVE_COMBINED_PRODUCT_PROOF ')]
 need(len(marks)==1,'one actual combined native product marker')
 q=json.loads(marks[0]);ex.validate_actual(q)

 result={'schema':'vc-r86-actual-post-export-native-product-proof/1','pass':True,'actual_native_run':True,'process_exit':0,'export_receipt_sha256':export_sha,'pack_sha256':r['pack_sha256'],'source':r['source'],'imports':r['imports'],'byte_audit_sha256':sha(audit_path),'byte_audit_path':audit_path.name,'raw_native_log_sha256':sha(target/'native.log'),'actual':q,'browser':False,'actual_gpu':False,'public':False}
 write(target/'post-export-native-product-proof.json',result)
 return result
def main():
 p=argparse.ArgumentParser();p.add_argument('--candidate-sha',required=True);p.add_argument('--export',type=Path,required=True);p.add_argument('--export-sha256',required=True);g=p.add_mutually_exclusive_group();g.add_argument('--prepare-proof',type=Path);g.add_argument('--admit-proof',type=Path);a=p.parse_args();ex.load_pin(a.candidate_sha)
 if a.prepare_proof:r=prepare(a.export,a.export_sha256,a.prepare_proof)
 elif a.admit_proof:r=admit(a.export,a.export_sha256,a.admit_proof)
 else:r,_,_=audit_export(a.export,a.export_sha256);r={k:v for k,v in r.items() if k not in ('packed_imports','runtime_remaps')}
 print(json.dumps(r,sort_keys=True,indent=2))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
