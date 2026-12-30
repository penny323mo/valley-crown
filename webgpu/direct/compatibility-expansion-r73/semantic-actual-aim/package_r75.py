#!/usr/bin/env python3
"""Future strict private R75 context stage. Source-only until real new export and proof exist."""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,subprocess,sys,tempfile,errno
HERE=Path(__file__).resolve().parent
R71=Path('/tmp/vc-r71-prep/six-semantic-stage-recipe')
sys.path.insert(0,str(R71))
import scope_r71 as old
from package_r71 import inventory,sha,row
BASE=Path('/tmp/vc-r71-exact-six-stage/stage')
BASE_PIN='4994122bcfdd375c4a2e8dde2f2f94f8c01c84566dc11605b7952d9059b295d1'
SEM=HERE
PROFILE='vc-r46-parallel-fronts-six/1';GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1';MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1';MODE='fresh_only_codec_unqualified'
SEMANTIC='vc-r73-six-semantic-context/1'
ROUTE='frontier-six-r75-semantic-context-native-first-pilot.html'
RECEIPT='parallel-semantic-context-native-first-stage-receipt-r75.json'
MANIFEST='parallel-pilot-manifest-r75.json'
BRIDGE='frontier_r75_six_semantic_context_bridge.gd'
VIEW='frontier_r46_parallel_fronts_view.gd'
SOURCE_PINS={BRIDGE:'be296e721623ff9121f2f37c0be4fe42f36e4a0d8731f66b863aec9ee0a0ca4d',VIEW:'0ca7db7ed950a4672f54d2bb8b3903e33388f4c62bcd02d633218741d3f8433d'}
OLD_PACKS={'76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b','64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1','19bd461f2c720e77b9e8fce182fbee30ad96b0ed1acaf8a0d26a318e77c9c4ad'}
HOST='compatibility-parallel-host-r73-semantic-context.mjs';INTER='compatibility-parallel-interaction-r73-semantic-context.mjs';BOOT='boot_verified_parallel_r73_semantic_context.mjs';ADMISSION='parallel-pack-admission-r73.mjs'
PRIOR_NATIVE='a84db562105bf4392c88a97a72754c187ca51d4dd966246847de326b3e8f4a52'
NATIVE_PIN='706f85fb85af1a16df1f53c5a1594c10cf17511d7fcf7b71d01b8b3944a499c5'
NATIVE=Path('/workspace/scratch/539b1a9434de/vc-r75-six-semantic-context-native-proof/actual-native-receipt.json')
SOURCE_AUDIT=Path('/tmp/vc-r75-prep/six-native-export/source-receipt.json')
SOURCE_AUDIT_PIN='3397ed136926ca006f032b7ba7a7578daa22b1949325d0b62d6631adb814743a'
def require(v,msg):assert v,msg
def safe_json(f):return json.loads(f.read_text())
def actual_semantic(o):
 x=o.get('actual') or o.get('route') or o.get('proof') or o
 if not (x.get('pass') is True and not x.get('failures') and x.get('native_target_hp_unchanged_before_tick') is True):return False
 multi=x.get('multi_box') or {};box=x.get('box') or {};gather=x.get('gather') or {};attack=x.get('attack') or {}
 def empty_order(m,n):return m.get('schema')==SEMANTIC and m.get('type')=='box_select' and len(m.get('actual_selected',[]))>=n and m.get('actual_ordered')==[] and m.get('cell') is None and m.get('target_id') is None and m.get('material') is None and m.get('actual_orders')==[]
 def actual_order(m,kind,mode,target_kind):
  ids=m.get('actual_selected') or [];target=m.get('target_id');material=m.get('material')
  expect=[{'actor_id':i,'mode':mode,'target_kind':target_kind,'target_id':target,**({'material':material} if mode=='gather' else {})} for i in ids]
  return bool(m.get('schema')==SEMANTIC and m.get('type')==kind and ids and m.get('actual_ordered')==ids and target is not None and isinstance(m.get('cell'),list) and m.get('actual_orders')==expect and (material in (0,1,2) if mode=='gather' else material is None))
 return empty_order(multi,2) and empty_order(box,1) and actual_order(gather,'gather_stock','gather','stock') and actual_order(attack,'attack_actor','attack','unit')
def get_pin(d,keys,description):
 vals=[d[k] for k in keys if k in d];require(vals and all(v==vals[0] for v in vals),description+' unique explicit pin')
 return vals[0]
def source_pin(receipt,name):
 for k in ('source_sha256','source_pins','transformed_source_pins','r71_source_pins','source_delta'):
  val=(receipt.get(k) or {}).get(name)
  if isinstance(val,dict):val=val.get('sha256') or val.get('after')
  if val:return val
 return None
def same_source_files(src,out):
 for f in sorted(src.rglob('*')):
  if f.is_file():
   require(not f.is_symlink(),'immutable regular source only '+str(f));dest=out/f.relative_to(src);dest.parent.mkdir(parents=True,exist_ok=True);link_new(f,dest)
def once(s,a,b):
 require(s.count(a)==1,'route source occurrence '+a);return s.replace(a,b)
def link_new(src,dest):
 require(not dest.exists(),'new path exists '+str(dest))
 try:os.link(src,dest)
 except OSError as e:
  if e.errno!=errno.EXDEV:raise
  shutil.copy2(src,dest)
 require(row(src)==row(dest),'actual export byte identity '+dest.name)
def verify_inputs(args):
 prior=old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,BASE_PIN)
 n=safe_json(args.native_proof);require(sha(args.native_proof)==args.native_proof_sha256==NATIVE_PIN and n.get('schema')=='vc-r75-six-actual-native-semantic-context-proof/1' and n.get('semantic_profile')==SEMANTIC and n.get('prior_actual_native_proof_sha256')==PRIOR_NATIVE and n.get('pass') is True and n.get('actual_native_run') is True and n.get('exit')==0 and n.get('source_post_delta')=={} and n.get('candidate_imports_unchanged') is True and n.get('parent_all_unchanged') is True and actual_semantic(n),'actual native R75 contextual semantic proof exact')
 require(sha(args.source_audit)==args.source_audit_sha256==SOURCE_AUDIT_PIN,'exact provided product source audit')
 audit=safe_json(args.source_audit);require(audit.get('semanticInputProfile')==SEMANTIC and audit.get('prior_actual_native_proof_sha256')==args.native_proof_sha256 and audit.get('production_script_pins')==SOURCE_PINS and audit.get('no_fixture_in_product_source') is True and audit.get('no_retired_r71_bridge') is True,'exact R75 exported source audit')
 ex=safe_json(args.export_receipt);pr=safe_json(args.packed_resource_proof);post=safe_json(args.post_export_proof)
 require(ex['schema'].startswith(('vc-r75-','r75-')) and ex.get('actual_export') is True and ex.get('export_runs')==1 and ex.get('private') is True and ex.get('public') is False and ex.get('browser') is False and ex.get('profile')==PROFILE and ex.get('geometry')==GEOMETRY and ex.get('model')==MODEL and ex.get('main_scene')=='res://frontier_r46_parallel_fronts_view.tscn' and ex.get('save_mode')==MODE,'actual private one qualified R75 export')
 require(get_pin(ex,('semantic_input_profile','semanticInputProfile','semantic_schema'),'semantic profile')==SEMANTIC,'actual semantic export profile')
 require(get_pin(ex,('target_native_qualification_sha256','target_native_proof_sha256','native_proof_sha256','actual_prior_native_proof_sha256'),'target native proof')==args.native_proof_sha256,'export actual native proof pin')
 require(ex.get('packed_resource_proof_sha256')==sha(args.packed_resource_proof) and ex.get('prior_native_proof_sha256')==PRIOR_NATIVE and ex.get('source_audit_sha256')==args.source_audit_sha256,'actual export packed-resource and previous R46 native proof pins')
 require(all(source_pin(ex,k)==v for k,v in SOURCE_PINS.items()),'export exact R75 source view/bridge pins')
 stem=ex['stem'];require(re.fullmatch('[A-Za-z0-9_-]+',stem) and 'r75' in stem and stem!='frontier-parallel-r46','new unique executable stem')
 suffixes=['apple-touch-icon.png','audio.position.worklet.js','audio.worklet.js','html','icon.png','js','pck','png','wasm']
 outputs={stem+'.'+x for x in suffixes};require(set(ex['outputs'])==outputs,'actual complete Godot export output set')
 for name in outputs:
  f=args.export_dir/name;require(f.is_file() and not f.is_symlink() and row(f)==ex['outputs'][name],'actual export bytes '+name)
 rawpack=args.export_dir/(stem+'.pck');pcksha=sha(rawpack)
 require(pcksha not in OLD_PACKS and rawpack.open('rb').read(4)==b'GDPC' and ex.get('pack_sha256')==pcksha and ex.get('content_dir')=='content-'+pcksha and args.export_dir.name==ex['content_dir'],'exact newly exported content-addressed GDPC pack')
 require(post['schema'].startswith(('vc-r75-','r75-')) and post.get('pass') is True and (post.get('actual_native_run') is True or post.get('native_run') is True) and post.get('pack_sha256')==pcksha and post.get('semanticInputProfile')==SEMANTIC and post.get('source_audit_sha256')==args.source_audit_sha256 and post.get('source_replay_bound_to_exact_actual_pack_and_export') is True and post.get('actual_packed_runtime') is False and post.get('pack_and_outputs_unchanged') is True and get_pin(post,('actual_prior_native_proof_sha256','prior_native_proof_sha256','target_native_proof_sha256'),'post-export native proof')==args.native_proof_sha256 and get_pin(post,('actual_export_receipt_sha256','export_receipt_sha256','build_receipt_sha256'),'post-export export receipt')==sha(args.export_receipt) and actual_semantic(post),'actual post-export semantic context orders and new pack binding')
 require(pr['schema'].startswith(('vc-r75-','r75-')) and pr.get('main_scene')==ex['main_scene'] and pr.get('renderer') in ('gl_compatibility','compatibility') and pr.get('pack_sha256')==pcksha and pr.get('semanticInputProfile')==SEMANTIC and pr.get('new_compiled_semantic_bridge') is True and pr.get('old_compiled_derived_view_rejected') is True and pr.get('no_retired_r71_bridge') is True,'packed native main scene/renderer')
 compiled=pr['compiled_scripts'];require(all(k in compiled and compiled[k]['remap'].endswith('.gdc') and compiled[k]['bytes']>0 and re.fullmatch('[a-f0-9]{64}',compiled[k]['sha256']) for k in SOURCE_PINS) and not any('proof_r75_six_semantic' in x or 'frontier_r71_six_semantic_render_bridge' in x for x in compiled),'compiled actual semantic bridge/view and no proof runner')
 require(any(k.startswith('no_') and 'proof_script' in k and v is True for k,v in pr.items()),'explicit packed proof runner exclusion')
 html=args.export_dir/(stem+'.html');generated=pr['generated_html'];require(generated['sha256']==sha(html) and generated['executable']==stem and generated['mainPack']==stem+'.pck' and generated['threads'] is False,'exact actual generated HTML config')
 txt=html.read_text();match=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',txt);require(len(match)==1,'one generated native Godot config')
 cfg=json.loads(match[0]);require(cfg['executable']==stem and cfg.get('mainPack',stem+'.pck')==stem+'.pck' and cfg['fileSizes']==generated['fileSizes']=={stem+'.pck':rawpack.stat().st_size,stem+'.wasm':(args.export_dir/(stem+'.wasm')).stat().st_size} and 'const GODOT_THREADS_ENABLED = false;' in txt,'generated exact new config/pack/wasm/thread identity')
 return prior,n,ex,pr,post,stem,outputs,rawpack,pcksha,cfg
def package(args):
 prior,n,ex,pr,post,stem,outputs,rawpack,pcksha,cfg=verify_inputs(args)
 subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=SEM,check=True)
 require(not args.output.exists(),'unique output folder')
 with tempfile.TemporaryDirectory() as t:
  tmp=Path(t);subprocess.run(['python',str(SEM/'compose.py'),str(BASE/'runtime'),str(tmp/'r75')],check=True)
  for f in (tmp/'r75').glob('*.mjs'):require(sha(f)==sha(SEM/'runtime'/f.name),'exact source recomposition '+f.name)
  # No old root pack, Godot executable, or old route is copied into this stage.
  args.output.mkdir(parents=True);stage=args.output/'stage';stage.mkdir();evidence=args.output/'evidence';evidence.mkdir()
  inherited={}
  for name in ('assets','runtime','vendor','licenses'):
   same_source_files(BASE/name,stage/name)
  link_new(BASE/'.nojekyll',stage/'.nojekyll')
  inherited=inventory(stage)
  require(all(row(BASE/k)==v for k,v in inherited.items()),'immutable inherited source/asset byte identity')
  hardlinked=sum((BASE/k).stat().st_dev==(stage/k).stat().st_dev and (BASE/k).stat().st_ino==(stage/k).stat().st_ino for k in inherited);copied=len(inherited)-hardlinked
  for label,src in [('native-proof.json',args.native_proof),('source-audit.json',args.source_audit),('export-receipt.json',args.export_receipt),('packed-resource-proof.json',args.packed_resource_proof),('post-export-proof.json',args.post_export_proof)]:
   shutil.copy2(src,evidence/label);require(sha(src)==sha(evidence/label),'evidence copy identity')
  for name in sorted(outputs-{stem+'.pck',stem+'.html'}):link_new(args.export_dir/name,stage/name)
  packname='frontier-six-r75-semantic-context-'+pcksha+'.pck';link_new(rawpack,stage/packname)
  # New manifest only; actual native proof and actual post-export proof pin.
  manifest={'schema':'r75-private-parallel-fronts-six-semantic-context-web-pilot/1','private':True,'public':False,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'saveMode':MODE,'semanticInputProfile':SEMANTIC,'priorNativeProofSha256':PRIOR_NATIVE,'targetNativeProofSha256':args.native_proof_sha256,'buildReceiptSha256':sha(args.export_receipt),'packedResourceProofSha256':sha(args.packed_resource_proof),'postExportNativeProofSha256':sha(args.post_export_proof),'mainScene':ex['main_scene'],'executable':stem,'pack':{'path':packname,'sha256':pcksha,'bytes':rawpack.stat().st_size}}
  (stage/MANIFEST).write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')
  for d in ('r75',):
   for f in sorted((tmp/d).glob('*.mjs')):target=stage/'runtime'/f.name;require(not target.exists(),'new source path');shutil.copy2(f,target)
  subprocess.run(['python',str(SEM/'bind_pack_r75.py'),'--manifest',str(stage/MANIFEST),'--pack',str(stage/packname),'--native-proof',str(evidence/'native-proof.json'),'--export-receipt',str(evidence/'export-receipt.json'),'--packed-resource-proof',str(evidence/'packed-resource-proof.json'),'--output',str(stage/'runtime')],check=True)
  # Inherited proven shell and importmap with EXACT exported native config;
  # no old boot, executable, old pack name, or implicit startGame.
  page=(BASE/old.ROUTE).read_text()
  pattern=r'const GODOT_CONFIG = (\{[^\n]+\});'
  cfg={**cfg,'mainPack':packname,'fileSizes':{stem+'.wasm':cfg['fileSizes'][stem+'.wasm'],packname:rawpack.stat().st_size}}
  page,nsub=re.subn(pattern,'const GODOT_CONFIG = '+json.dumps(cfg,separators=(',',':'))+';',page);require(nsub==1,'shell config replacement')
  page=page.replace('frontier-parallel-r71-semantic',stem)
  page=once(page,'boot_verified_parallel_r71_semantic.mjs',BOOT)
  require('frontier-parallel-r71-semantic' not in page and 'frontier-six-r71-semantic-' not in page and 'engine.startGame(' not in page,'no old native loader or implicit boot')
  (stage/ROUTE).write_text(page)
  files=inventory(stage);require(all(files[k]==v for k,v in inherited.items()),'inherited unchanged')
  adds={k:v for k,v in files.items() if k not in inherited}
  require(list(sorted(stage.glob('*.pck')))==[stage/packname] and list(stage.glob('*.html'))==[stage/ROUTE],'only R75 root pack and route')
  for k in adds:
   f=stage/k
   if f.suffix=='.mjs':
    subprocess.run(['node','--check',str(f)],check=True)
    for link in re.findall(r"(?:from\s*|import\s*\()?['\"]([.]{1,2}/[^'\"]+?\.mjs)['\"]",f.read_text()):
     dest=(f.parent/link).resolve();require(dest.is_relative_to(stage) and dest.is_file(),'actual local import '+k+' '+link)
  manifest_file=args.output/'stage-manifest-r75.json';manifest_file.write_text(json.dumps(files,sort_keys=True,separators=(',',':'))+'\n')
  r={'schema':'vc-r75-private-six-semantic-context-native-first-stage/1','private':True,'public':False,'browser':False,'push':False,'deployment':False,'new_native_export':True,'route':ROUTE,'native_manifest_sha256':sha(stage/MANIFEST),'native_pack':manifest['pack'],'stage_manifest_sha256':sha(manifest_file),'prior_r71_stage_sha256':BASE_PIN,'inherited_asset_runtime_vendor_license_files':len(inherited),'inherited_hardlink_verified':hardlinked==len(inherited),'inherited_hardlinked_files':hardlinked,'inherited_verified_copied_files':copied,'omitted_all_old_root_packs_and_routes':True,'semanticInputProfile':SEMANTIC,'native_proof_sha256':args.native_proof_sha256,'post_export_native_proof_sha256':sha(args.post_export_proof),'source_audit_sha256':args.source_audit_sha256,'actual_packed_runtime':False,'source_replay_bound_to_exact_actual_pack_and_export':True,'export_receipt_sha256':sha(args.export_receipt),'packed_resource_proof_sha256':sha(args.packed_resource_proof),'actual_old_native_pack_not_present':True,'added':adds,'evidence':inventory(evidence),'new_visual_asset_transfer_bytes':0,'source_compositions_byte_exact':True}
  (stage/RECEIPT).write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
  print('EXACT R75 stage',stage,'receipt SHA',sha(stage/RECEIPT),'manifest SHA',sha(manifest_file),'new pack',pcksha,'inherited',len(inherited),'added',len(adds))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--native-proof',type=Path,default=NATIVE);p.add_argument('--native-proof-sha256',default=NATIVE_PIN);p.add_argument('--source-audit',type=Path,default=SOURCE_AUDIT);p.add_argument('--source-audit-sha256',default=SOURCE_AUDIT_PIN)
 for k in ('export-dir','export-receipt','packed-resource-proof','post-export-proof','output'):p.add_argument('--'+k,type=Path,required=True)
 args=p.parse_args();args.output=args.output.resolve();package(args)
