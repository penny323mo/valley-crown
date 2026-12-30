#!/usr/bin/env python3
"""One future actual private Web native export + exact staging. Not executed here."""
from prepare_export import *
import importlib.util,subprocess,base64,sys
SOURCE_RECEIPT_SHA='ff7cebc46857cce5a328f39e2f765067d8761e244ea028f5e5838bf73aa6ad04'
OUTS={STEM+'.'+x for x in ['html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png']}
PROOF_NAMES=['proof_r67_duel_native_product','proof_r72_duel_native_house_placement','proof_r79_duel_touch_context','proof_r80_duel_touch_context','proof_r83_duel_native_keep','proof_r87_duel_tactical_camera','proof_r89_courtyard','r67-duel-source-receipt','r72-duel-placement-source-receipt']
def hashb(b):return hashlib.sha256(b).hexdigest()
def inspect_pack(path,source):
 ck(sha(INSPECTOR)==INSPECTOR_SHA,'exact read-only inspector')
 sys.dont_write_bytecode=True
 spec=importlib.util.spec_from_file_location('r87_pack_inspector',INSPECTOR);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 p=mod.Pack(path);blob=p.read('project.binary',2*1024*1024);cfg=mod.project_config(blob)
 ck(cfg.get('application/run/main_scene')==SCENE and cfg.get('rendering/renderer/rendering_method')=='gl_compatibility' and cfg.get('rendering/renderer/rendering_method.mobile')=='gl_compatibility','actual packed scene and GL compatibility')
 packed=p.remap(SCENE.removeprefix('res://'));data=p.read(packed,2*1024*1024)
 ck(data.startswith(b'RSRC') and b'res://frontier_r62_duel_art_view.gd' in data,'actual packed 2P scene script')
 names=[VIEW,MATERIALS,'frontier_r89_native_courtyard.gd','frontier_r83_duel_detailed_keep.gd','frontier_r87_duel_tactical_camera.gd','frontier_recovery_real_keep.gd','frontier_stronghold_precinct.gd','frontier_r72_duel_house_placement.gd','frontier_r62_duel_art_scope.gd','frontier_r62_duel_art_bridge.gd','frontier_r62_duel_current_terrain.gd','frontier_r62_duel_district_contact.gd','frontier_r62_duel_gate_forecourt.gd','frontier_r47_duel_private.gd','frontier_r47_duel_scope.gd','frontier_r47_duel_pause.gd','frontier_r47_duel_slot_fence.gd','frontier_v19_civic_crossroads_timber_secure_composition_ai.gd','frontier_v15_civic_crossroads_geometry.gd',*source['authoritative_model_pins']]
 scripts={}
 for n in sorted(set(names)):
  fn=p.remap(n);b=p.read(fn,8*1024*1024)
  ck(fn.endswith('.gdc') and b.startswith(b'GDSC'),'actual compiled script '+n);scripts[n]={'remap':fn,'bytes':len(b),'sha256':hashb(b)}
 ck(scripts[VIEW]['sha256'] not in ['aacf657fa5121cf45e04fdaf571ded43e3f8783bba649c3df6285a07b4f62416','b498eb34181e7417947e98a2bdb1457616a7464744f31802b64148255235e01c','c1dc4f4a9d4941a24e10c9fa26e6acf3b7f013f1ebcdbec1bb26f1ce7f08919d','aa5caf90c3c45aa49660518fcf737354480ad3cd75fd46c5aaad5704011eaded'],'old R72/R80 compiled views rejected')
 # Exact prior R90 compiled closure: only court view and contact
 # change, one new visual helper; AI/model/camera/input remain exact.
 old_packed=ROOT/'vc-r90-duel-lightweight-web-export/packed-resource-proof.json'
 ck(sha(old_packed)=='44a7933851ca7ddf5149b0b139881b43c3b4ae5cf7a105d495d2ef52554fdd53','exact prior real packed script closure')
 old_scripts=json.loads(old_packed.read_text())['compiled_scripts']
 ck(set(scripts)-set(old_scripts)=={'frontier_r89_native_courtyard.gd'} and not set(old_scripts)-set(scripts) and {k for k in old_scripts if scripts[k]!=old_scripts[k]}=={VIEW,'frontier_r62_duel_district_contact.gd'},'actual packed presentation-only compiled-script delta')
 raw={}
 for k,v in source['raw_map_transport'].items():
  b=p.read(k,16*1024*1024)
  ck(len(b)==v['bytes'] and hashb(b)==v['sha256'],'actual original raw source included in PCK '+k)
  raw[k]={'bytes':len(b),'sha256':hashb(b),'width':v['width'],'height':v['height'],'role':v['role']}
 cred=p.read('art/duel-r67-hd/SOURCE-CREDITS.json',1024*1024)
 ck({'bytes':len(cred),'sha256':hashb(cred)}==source['raw_source_credits'],'exact PCK asset credits')
 # Actual PCK raw dressed maps + provenance, exact imported Tevy
 # resource closure. Exported .import files omit editor params; verify
 # their actual runtime path and exact imported binary bytes instead.
 new_raw={};imported={};remaps={}
 for k,v in source['new_asset_rows'].items():
  if k.startswith('art/native-r82-architecture/') or k in ['art/native-r76-title/TEVY-CASTLE-CC0.json','art/native-r76-title/ASSET-CONVERSION-RECEIPT.json']:
   data2=p.read(k,16*1024*1024);ck({'bytes':len(data2),'sha256':hashb(data2)}==v,'actual PCK new raw licensed map/credits '+k);new_raw[k]=v
  elif k.startswith('.godot/imported/') and k.endswith(('.scn','.ctex')):
   data2=p.read(k,16*1024*1024);ck({'bytes':len(data2),'sha256':hashb(data2)}==v,'exact actual Tevy import '+k);imported[k]=v
  elif k.startswith('art/native-r76-title/tevy-castle-keep-lod1-standard') and k.endswith('.import'):
   source_map=re.findall(r'^path="res://([^"\r\n]+)"$',(SOURCE/k).read_text(),re.M)
   raw_import=p.read(k,8192).decode('utf-8','strict').rstrip(chr(0))
   actual_map=re.findall(r'^path="res://([^"\r\n]+)"$',raw_import,re.M)
   ck(len(source_map)==1 and actual_map==source_map,'exact PCK Tevy import remap '+k)
   remaps[k]=actual_map[0]
 ck(len(new_raw)==6 and len(imported)==16 and len(remaps)==16 and set(remaps.values())==set(imported),'complete exact packed Tevy and 2K dressed closure')
 ck(not any(any(x in n for x in PROOF_NAMES) for n in p.entries),'proof-only resources absent from actual pack')
 return {'schema':'vc-r91-packed-native-duel-resource-proof/1',**p.header,'project_binary_sha256':hashb(blob),'main_scene':SCENE,'renderer':'gl_compatibility','packed_scene':{'path':packed,'bytes':len(data),'sha256':hashb(data)},'compiled_scripts':scripts,'raw_map_bytes':raw,'new_raw_licensed_assets':new_raw,'tevy_exact_imported_binaries':imported,'tevy_actual_import_remaps':remaps,'proof_only_excluded':True,'source_credits':source['raw_source_credits']}
def export(source_path,export_dir):
 actual_gate()
 receipt=source_path.parent/(source_path.name+'-receipt.json')
 ck(sha(receipt)==SOURCE_RECEIPT_SHA,'exact source candidate receipt')
 source=json.loads(receipt.read_text())
 ck(source['source_path']==str(source_path) and source['actual_native_receipt_sha256']==ACTUAL_SHA and source['native_readback_schema']==READBACK and manifest(source_path)==source['candidate_source'] and manifest(source_path,True)==source['candidate_import'],'exact prepared source/import')
 ck(not export_dir.exists() and not export_dir.is_relative_to(source_path) and not source_path.is_relative_to(export_dir),'new export output')
 export_dir.mkdir(parents=True)
 run=export_dir.parent/(export_dir.name+'-work');ck(not run.exists(),'fresh export work, no retries')
 run.mkdir();project=run/'project';shutil.copytree(source_path,project)
 ck(manifest(project)==source['candidate_source'] and manifest(project,True)==source['candidate_import'],'actual export clone')
 env=dict(os.environ,XDG_DATA_HOME=str(run/'data'),XDG_CONFIG_HOME=str(run/'config'),XDG_CACHE_HOME=str(run/'cache'),TMPDIR=str(run/'tmp'))
 for k in ['data','config','cache','tmp']:(run/k).mkdir()
 log=export_dir/'export.log'
 with log.open('x') as f:subprocess.run([str(ENGINE),'--headless','--path',str(project),'--export-release','Web',str(export_dir/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=240,check=True)
 files={n:row(export_dir/n) for n in OUTS};ck(all(v['bytes']>0 for v in files.values()),'all exact exported output files')
 pack=files[STEM+'.pck']['sha256'];ck(pack not in ['7ff3dd7c7700c6b46437df9caa151c28500b78f11cf2275f8e502278a2eb4c93','aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41','0ae93c8ac2d73dea12bac9a7986593f371673dd1e1150ffe167c1e11b593f864','3e3f8e64542c3a5d43277bfe6019a94c515b7c2c3a4f3eb1b8fb1f0efded5cd4','f20ac353146d8f78b60405ffbb41bb72f79d07343db1d8d51e93b70ab2b3961e','4a08279dc0a2051a859141077a578505224eaf167f177f9a927810f22f415ba1'],'old pack rejected')
 proof=inspect_pack(export_dir/(STEM+'.pck'),source);(export_dir/'packed-resource-proof.json').write_bytes(canonical(proof))
 ck(manifest(source_path)==source['candidate_source'] and manifest(source_path,True)==source['candidate_import'],'frozen source unchanged')
 result={'schema':'vc-r91-private-native-duel-web-export/1','actual_export':True,'actual_export_runs':1,'prior_native_proof_runs':1,'new_native_observer_runtime_proof':False,'actual_native_courtyard_binding_proof':True,'actual_native_courtyard_receipt_sha256':source['courtyard_native_actual_receipt_sha256'],'prior_native_receipt_sha256':ACTUAL_SHA,'web_source_receipt_sha256':SOURCE_RECEIPT_SHA,'prior_native_exact_camera_keep_touch_proof':True,'observer_web_only':True,'physical_browser_input':False,'packed_resource_proof_sha256':sha(export_dir/'packed-resource-proof.json'),'export_log_sha256':sha(log),'engine_sha256':ENGINE_SHA,'template_sha256':TEMPLATE_SHA,'source':source,'outputs':files,'private':True,'public':False,'browser':False}
 (export_dir/'export-receipt.json').write_bytes(canonical(result))
 return result
def stage(export_dir,out):
 ck(not out.exists() and not out.is_relative_to(export_dir) and not export_dir.is_relative_to(out),'new isolated stage')
 r=json.loads((export_dir/'export-receipt.json').read_text());source=r['source'];files=r['outputs']
 ck(r['actual_export'] and r['actual_export_runs']==1 and r['prior_native_receipt_sha256']==ACTUAL_SHA and r['web_source_receipt_sha256']==SOURCE_RECEIPT_SHA and r['packed_resource_proof_sha256']==sha(export_dir/'packed-resource-proof.json') and r['export_log_sha256']==sha(export_dir/'export.log'),'exact actual export receipt')
 ck(set(files)==OUTS and all(row(export_dir/k)==v for k,v in files.items()),'exact export closure')
 ck(inspect_pack(export_dir/(STEM+'.pck'),source)==json.loads((export_dir/'packed-resource-proof.json').read_text()),'actual packed structure reinspection')
 ph=files[STEM+'.pck']['sha256'];pack_name=STEM+'-'+ph+'.pck'
 manifest_data={'schema':'vc-r91-native-duel-web-manifest/1','private':True,'public':False,'nativeOnly':True,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'mapWidth':197,'mapRadius':98,'mapHex':False,'saveMode':MODE,'quality':QUALITY,'mainScene':SCENE,'nativeReadbackSchema':READBACK,'webSourceReceiptSha256':SOURCE_RECEIPT_SHA,'nativeCourtyardReceiptSha256':source['courtyard_native_actual_receipt_sha256'],'observerSchema':'vc-r89-duel-light-current-aim/1','observerSourceReceiptSha256':source['r89_observer_source_receipt_sha256'],'observerHelper':{'path':'runtime/wait-current-duel-aim-r89.mjs',**row(HERE/'wait-current-duel-aim-r89.mjs')},'pack':{**files[STEM+'.pck'],'path':pack_name},'wasm':{**files[STEM+'.wasm'],'path':STEM+'.wasm'},'engineJS':{**files[STEM+'.js'],'path':STEM+'.js'},'actualNativeProofSha256':ACTUAL_SHA,'packedResourceProofSha256':r['packed_resource_proof_sha256'],'exportReceiptSha256':sha(export_dir/'export-receipt.json')}
 mb=canonical(manifest_data);mh=hashb(mb)
 html=(export_dir/(STEM+'.html')).read_text();cfgs=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);ck(len(cfgs)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'actual no-thread generated HTML')
 cfg=json.loads(cfgs[0]);sizes=cfg['fileSizes']
 ck(cfg['executable']==STEM and sizes[STEM+'.pck']==files[STEM+'.pck']['bytes'] and sizes[STEM+'.wasm']==files[STEM+'.wasm']['bytes'] and cfg['experimentalVK'] is False and not cfg.get('serviceWorker'),'exact actual loader')
 sizes.pop(STEM+'.pck');sizes[pack_name]=files[STEM+'.pck']['bytes'];cfg['mainPack']=pack_name;cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=once(html,cfgs[0],json.dumps(cfg,separators=(',',':')))
 html=once(html,'engine.startGame({',"import('./runtime/boot-r91-native-duel.mjs').then(({bootVerifiedDuel})=>bootVerifiedDuel(engine,{")
 html=once(html,'\t\t}).then(() => {','\t\t})).then(() => {')
 sri=lambda h:'sha256-'+base64.b64encode(bytes.fromhex(h)).decode()
 html=once(html,'<script src="'+STEM+'.js"></script>','<script src="'+STEM+'.js" integrity="'+sri(files[STEM+'.js']['sha256'])+'" crossorigin="anonymous"></script>')
 boot=(HERE/'boot-r91-native-duel.mjs').read_text();boot=once(boot,'__MANIFEST_SHA__',mh);boot=once(boot,'__MANIFEST_BYTES__',str(len(mb)))
 ck('engine.startGame({' not in html,'no implicit pack or fallback')
 out.mkdir();(out/'runtime').mkdir()
 for k,v in files.items():
  if k.endswith('.html'):continue
  dst=out/(pack_name if k.endswith('.pck') else k);os.link(export_dir/k,dst)
 (out/'runtime/boot-r91-native-duel.mjs').write_text(boot)
 shutil.copyfile(HERE/'wait-current-duel-aim-r89.mjs',out/'runtime/wait-current-duel-aim-r89.mjs')
 ck(row(out/'runtime/wait-current-duel-aim-r89.mjs')=={k:manifest_data['observerHelper'][k] for k in ('bytes','sha256')},'exact private read-only observer')
 (out/'duel-r91-manifest.json').write_bytes(mb)
 route='frontier-two-r91-native-duel-private.html';(out/route).write_text(html)
 rows={p.relative_to(out).as_posix():row(p) for p in out.rglob('*') if p.is_file()}
 stage_receipt={'schema':'vc-r91-native-duel-web-stage/1','actual_export':True,'browser':False,'private':True,'public':False,'route':route,'manifest_sha256':mh,'native_readback_schema':READBACK,'native_courtyard_receipt_sha256':manifest_data['nativeCourtyardReceiptSha256'],'observer_schema':manifest_data['observerSchema'],'observer_source_receipt_sha256':manifest_data['observerSourceReceiptSha256'],'observer_helper_sha256':manifest_data['observerHelper']['sha256'],'pack':manifest_data['pack'],'actual_native_proof_sha256':ACTUAL_SHA,'web_source_receipt_sha256':SOURCE_RECEIPT_SHA,'export_receipt_sha256':manifest_data['exportReceiptSha256'],'packed_resource_proof_sha256':manifest_data['packedResourceProofSha256'],'files':rows}
 (out/'stage-receipt.json').write_bytes(canonical(stage_receipt));return stage_receipt
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('source',type=Path);ap.add_argument('export',type=Path);ap.add_argument('stage',type=Path);a=ap.parse_args()
 export(a.source.resolve(),a.export.resolve());s=stage(a.export.resolve(),a.stage.resolve());print(json.dumps(s,indent=2))
