#!/usr/bin/env python3
"""Future strict private R71 stage. Source-only until real new export and proof exist."""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,subprocess,sys,tempfile,errno
HERE=Path(__file__).resolve().parent
R68=Path('/tmp/vc-r68-prep/combined-six-stage')
sys.path.insert(0,str(R68))
import scope_r68 as old
from package_r68 import inventory,sha,row
BASE=R68/'stage'
R70=Path('/tmp/vc-r70-prep/six-visible-art-priority')
SEM=Path('/tmp/vc-r71-prep/six-semantic-browser')
NATIVE=Path('/workspace/scratch/539b1a9434de/vc-r71-six-semantic-native-proof/actual-native-receipt.json')
NATIVE_PIN='a84db562105bf4392c88a97a72754c187ca51d4dd966246847de326b3e8f4a52'
SOURCE_AUDIT=Path('/tmp/vc-r71-prep/six-native-export/source-receipt.json')
SOURCE_AUDIT_PIN='59da022bee501fb9ddd652efba7e5faab4927aaf0efdb5b0b066907d90726cc0'
PROFILE='vc-r46-parallel-fronts-six/1';GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1';MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1';MODE='fresh_only_codec_unqualified'
SEMANTIC='vc-r71-six-semantic-input/1'
ROUTE='frontier-six-r71-semantic-native-first-pilot.html'
RECEIPT='parallel-semantic-native-first-stage-receipt-r71.json'
MANIFEST='parallel-pilot-manifest-r71.json'
BRIDGE='frontier_r71_six_semantic_render_bridge.gd'
VIEW='frontier_r46_parallel_fronts_view.gd'
SOURCE_PINS={BRIDGE:'702fc2f53d8834bb75275c4e3c2e35e9170cff648d8e6af8acd70f6d57f32f59',VIEW:'e8af262462514749bb546c2737093e9facd53ea32d2bb1b660dccd228ba84b7e'}
OLD_PACKS={'76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b','64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'}
SCENE='compatibility-parallel-scene-r70-visible-priority.mjs';HOST='compatibility-parallel-host-r71-semantic.mjs';INTER='compatibility-parallel-interaction-r71-semantic.mjs';BOOT='boot_verified_parallel_r71_semantic.mjs';ADMISSION='parallel-pack-admission-r71.mjs'
def require(v,msg):assert v,msg
def safe_json(f):return json.loads(f.read_text())
def actual_semantic(o):
 x=o.get('actual') or o.get('route') or o.get('proof') or o
 if not (x.get('pass') is True and not x.get('failures') and x.get('arrived') is True and type(x.get('arrival_tick')) is int):return False
 actor=x.get('selected');ground=x.get('ground');s=x.get('selected_reply_source') or {};g=x.get('move_reply_source') or {}
 return type(actor) is int and x.get('actual_selected')==[actor] and x.get('actual_ordered')==[actor] and isinstance(ground,list) and len(ground)==2 and all(type(n) in (int,float) and int(n)==n for n in ground) and s.get('schema')==g.get('schema')==SEMANTIC and s.get('type')=='select_actor' and s.get('actual_selected')==[actor] and s.get('actual_ordered')==[] and s.get('cell') is None and g.get('type')=='ground_move' and g.get('actual_selected')==[actor] and g.get('actual_ordered')==[actor] and g.get('cell')==ground and all(type(z.get('source_sequence')) is int and type(z.get('source_tick')) is int for z in (s,g))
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
   require(not f.is_symlink(),'immutable regular source only '+str(f));dest=out/f.relative_to(src);dest.parent.mkdir(parents=True,exist_ok=True);os.link(f,dest)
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
 prior=old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,old.STAGE_SHA)
 n=safe_json(args.native_proof);require(sha(args.native_proof)==NATIVE_PIN and n.get('schema')=='vc-r71-six-actual-native-semantic-proof/1' and n.get('pass') is True and n.get('actual_native_run') is True and n.get('exit')==0 and n.get('candidate_source_unchanged') is True and n.get('candidate_imports_unchanged') is True and actual_semantic(n),'actual native semantic proof exact')
 require(all(n['source_delta'][k]['after']==v for k,v in SOURCE_PINS.items()),'exact native bridge/view source')
 audit=safe_json(SOURCE_AUDIT);require(sha(SOURCE_AUDIT)==SOURCE_AUDIT_PIN and audit.get('semanticInputProfile')==SEMANTIC and audit.get('prior_actual_native_proof_sha256')==NATIVE_PIN and audit.get('production_script_pins')==SOURCE_PINS and audit.get('no_fixture_in_product_source') is True,'exact R71 exported source audit')
 ex=safe_json(args.export_receipt);pr=safe_json(args.packed_resource_proof);post=safe_json(args.post_export_proof)
 require(ex['schema'].startswith(('vc-r71-','r71-')) and ex.get('actual_export') is True and ex.get('export_runs')==1 and ex.get('private') is True and ex.get('public') is False and ex.get('browser') is False and ex.get('profile')==PROFILE and ex.get('geometry')==GEOMETRY and ex.get('model')==MODEL and ex.get('main_scene')=='res://frontier_r46_parallel_fronts_view.tscn' and ex.get('save_mode')==MODE,'actual private one qualified R71 export')
 require(get_pin(ex,('semantic_input_profile','semanticInputProfile','semantic_schema'),'semantic profile')==SEMANTIC,'actual semantic export profile')
 require(get_pin(ex,('target_native_qualification_sha256','target_native_proof_sha256','native_proof_sha256','actual_prior_native_proof_sha256'),'target native proof')==NATIVE_PIN,'export actual native proof pin')
 require(ex.get('packed_resource_proof_sha256')==sha(args.packed_resource_proof) and ex.get('prior_native_proof_sha256')==n['base_previous_actual_proof_sha256'] and ex.get('source_audit_sha256')==SOURCE_AUDIT_PIN,'actual export packed-resource and previous R46 native proof pins')
 require(all(source_pin(ex,k)==v for k,v in SOURCE_PINS.items()),'export exact R71 source view/bridge pins')
 stem=ex['stem'];require(re.fullmatch('[A-Za-z0-9_-]+',stem) and 'r71' in stem and stem!='frontier-parallel-r46','new unique executable stem')
 suffixes=['apple-touch-icon.png','audio.position.worklet.js','audio.worklet.js','html','icon.png','js','pck','png','wasm']
 outputs={stem+'.'+x for x in suffixes};require(set(ex['outputs'])==outputs,'actual complete Godot export output set')
 for name in outputs:
  f=args.export_dir/name;require(f.is_file() and not f.is_symlink() and row(f)==ex['outputs'][name],'actual export bytes '+name)
 rawpack=args.export_dir/(stem+'.pck');pcksha=sha(rawpack)
 require(pcksha not in OLD_PACKS and rawpack.open('rb').read(4)==b'GDPC' and ex.get('pack_sha256')==pcksha and ex.get('content_dir')=='content-'+pcksha and args.export_dir.name==ex['content_dir'],'exact newly exported content-addressed GDPC pack')
 require(post['schema'].startswith(('vc-r71-','r71-')) and post.get('pass') is True and (post.get('actual_native_run') is True or post.get('native_run') is True) and post.get('pack_sha256')==pcksha and post.get('semanticInputProfile')==SEMANTIC and post.get('source_audit_sha256')==SOURCE_AUDIT_PIN and post.get('source_replay_bound_to_exact_actual_pack_and_export') is True and post.get('actual_packed_runtime') is False and post.get('pack_and_outputs_unchanged') is True and get_pin(post,('actual_prior_native_proof_sha256','prior_native_proof_sha256','target_native_proof_sha256'),'post-export native proof')==NATIVE_PIN and get_pin(post,('actual_export_receipt_sha256','export_receipt_sha256','build_receipt_sha256'),'post-export export receipt')==sha(args.export_receipt) and actual_semantic(post),'actual post-export semantic move and new pack binding')
 require(pr['schema'].startswith(('vc-r71-','r71-')) and pr.get('main_scene')==ex['main_scene'] and pr.get('renderer') in ('gl_compatibility','compatibility') and pr.get('pack_sha256')==pcksha and pr.get('semanticInputProfile')==SEMANTIC and pr.get('new_compiled_semantic_bridge') is True and pr.get('old_compiled_derived_view_rejected') is True,'packed native main scene/renderer')
 compiled=pr['compiled_scripts'];require(all(k in compiled and compiled[k]['remap'].endswith('.gdc') and compiled[k]['bytes']>0 and re.fullmatch('[a-f0-9]{64}',compiled[k]['sha256']) for k in SOURCE_PINS) and not any('proof_r71_six_semantic' in x for x in compiled),'compiled actual semantic bridge/view and no proof runner')
 require(any(k.startswith('no_') and 'proof_script' in k and v is True for k,v in pr.items()),'explicit packed proof runner exclusion')
 html=args.export_dir/(stem+'.html');generated=pr['generated_html'];require(generated['sha256']==sha(html) and generated['executable']==stem and generated['mainPack']==stem+'.pck' and generated['threads'] is False,'exact actual generated HTML config')
 txt=html.read_text();match=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',txt);require(len(match)==1,'one generated native Godot config')
 cfg=json.loads(match[0]);require(cfg['executable']==stem and cfg.get('mainPack',stem+'.pck')==stem+'.pck' and cfg['fileSizes']==generated['fileSizes']=={stem+'.pck':rawpack.stat().st_size,stem+'.wasm':(args.export_dir/(stem+'.wasm')).stat().st_size} and 'const GODOT_THREADS_ENABLED = false;' in txt,'generated exact new config/pack/wasm/thread identity')
 return prior,n,ex,pr,post,stem,outputs,rawpack,pcksha,cfg
def package(args):
 prior,n,ex,pr,post,stem,outputs,rawpack,pcksha,cfg=verify_inputs(args)
 for d in (R70,SEM):subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=d,check=True)
 require(not args.output.exists(),'unique output folder')
 with tempfile.TemporaryDirectory() as t:
  tmp=Path(t);subprocess.run(['python',str(R70/'compose.py'),str(BASE/'runtime/compatibility-parallel-scene-r67-paid-plaster.mjs'),str(tmp/'r70')],check=True)
  subprocess.run(['python',str(SEM/'compose.py'),str(BASE/'runtime'),str(tmp/'r71')],check=True)
  for d,source in [('r70',R70),('r71',SEM)]:
   for f in (tmp/d).glob('*.mjs'):require(sha(f)==sha(source/'runtime'/f.name),'exact source recomposition '+f.name)
  # No old root pack, Godot executable, or old route is copied into this stage.
  args.output.mkdir(parents=True);stage=args.output/'stage';stage.mkdir();evidence=args.output/'evidence';evidence.mkdir()
  inherited={}
  for name in ('assets','runtime','vendor','licenses'):
   same_source_files(BASE/name,stage/name)
  os.link(BASE/'.nojekyll',stage/'.nojekyll')
  inherited=inventory(stage)
  require(all((BASE/k).stat().st_ino==(stage/k).stat().st_ino and row(BASE/k)==v for k,v in inherited.items()),'immutable inherited source/asset hardlinks')
  for label,src in [('native-proof.json',args.native_proof),('source-audit.json',SOURCE_AUDIT),('export-receipt.json',args.export_receipt),('packed-resource-proof.json',args.packed_resource_proof),('post-export-proof.json',args.post_export_proof)]:
   shutil.copy2(src,evidence/label);require(sha(src)==sha(evidence/label),'evidence copy identity')
  for name in sorted(outputs-{stem+'.pck',stem+'.html'}):link_new(args.export_dir/name,stage/name)
  packname='frontier-six-r71-semantic-'+pcksha+'.pck';link_new(rawpack,stage/packname)
  # New manifest only; actual native proof and actual post-export proof pin.
  manifest={'schema':'r71-private-parallel-fronts-six-semantic-web-pilot/1','private':True,'public':False,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'saveMode':MODE,'semanticInputProfile':SEMANTIC,'priorNativeProofSha256':n['base_previous_actual_proof_sha256'],'targetNativeProofSha256':NATIVE_PIN,'buildReceiptSha256':sha(args.export_receipt),'packedResourceProofSha256':sha(args.packed_resource_proof),'postExportNativeProofSha256':sha(args.post_export_proof),'mainScene':ex['main_scene'],'executable':stem,'pack':{'path':packname,'sha256':pcksha,'bytes':rawpack.stat().st_size}}
  (stage/MANIFEST).write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')
  for d in ('r70','r71'):
   for f in sorted((tmp/d).glob('*.mjs')):target=stage/'runtime'/f.name;require(not target.exists(),'new source path');shutil.copy2(f,target)
  subprocess.run(['python',str(SEM/'bind_pack.py'),'--manifest',str(stage/MANIFEST),'--pack',str(stage/packname),'--native-proof',str(evidence/'native-proof.json'),'--export-receipt',str(evidence/'export-receipt.json'),'--packed-resource-proof',str(evidence/'packed-resource-proof.json'),'--output',str(stage/'runtime')],check=True)
  # Inherited proven shell and importmap with EXACT exported native config;
  # no old boot, executable, old pack name, or implicit startGame.
  page=(BASE/old.ROUTE).read_text()
  pattern=r'const GODOT_CONFIG = (\{[^\n]+\});'
  cfg={**cfg,'mainPack':packname,'fileSizes':{stem+'.wasm':cfg['fileSizes'][stem+'.wasm'],packname:rawpack.stat().st_size}}
  page,nsub=re.subn(pattern,'const GODOT_CONFIG = '+json.dumps(cfg,separators=(',',':'))+';',page);require(nsub==1,'shell config replacement')
  page=page.replace('frontier-parallel-r46',stem)
  page=once(page,'boot_verified_parallel_r68_native_first.mjs',BOOT)
  require('frontier-parallel-r46' not in page and 'frontier-six-r46-parallel-' not in page and 'engine.startGame(' not in page,'no old native loader or implicit boot')
  (stage/ROUTE).write_text(page)
  files=inventory(stage);require(all(files[k]==v for k,v in inherited.items()),'inherited unchanged')
  adds={k:v for k,v in files.items() if k not in inherited}
  require(list(sorted(stage.glob('*.pck')))==[stage/packname] and list(stage.glob('*.html'))==[stage/ROUTE],'only R71 root pack and route')
  for k in adds:
   f=stage/k
   if f.suffix=='.mjs':
    subprocess.run(['node','--check',str(f)],check=True)
    for link in re.findall(r"(?:from\s*|import\s*\()?['\"]([.]{1,2}/[^'\"]+?\.mjs)['\"]",f.read_text()):
     dest=(f.parent/link).resolve();require(dest.is_relative_to(stage) and dest.is_file(),'actual local import '+k+' '+link)
  manifest_file=args.output/'stage-manifest-r71.json';manifest_file.write_text(json.dumps(files,sort_keys=True,separators=(',',':'))+'\n')
  r={'schema':'vc-r71-private-six-semantic-native-first-stage/1','private':True,'public':False,'browser':False,'push':False,'deployment':False,'new_native_export':True,'route':ROUTE,'native_manifest_sha256':sha(stage/MANIFEST),'native_pack':manifest['pack'],'stage_manifest_sha256':sha(manifest_file),'prior_r68_stage_sha256':old.STAGE_SHA,'inherited_asset_runtime_vendor_license_files':len(inherited),'inherited_hardlink_verified':True,'omitted_all_old_root_packs_and_routes':True,'semanticInputProfile':SEMANTIC,'native_proof_sha256':NATIVE_PIN,'post_export_native_proof_sha256':sha(args.post_export_proof),'source_audit_sha256':SOURCE_AUDIT_PIN,'actual_packed_runtime':False,'source_replay_bound_to_exact_actual_pack_and_export':True,'export_receipt_sha256':sha(args.export_receipt),'packed_resource_proof_sha256':sha(args.packed_resource_proof),'actual_old_native_pack_not_present':True,'added':adds,'evidence':inventory(evidence),'new_visual_asset_transfer_bytes':0,'source_compositions_byte_exact':True}
  (stage/RECEIPT).write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
  print('EXACT R71 stage',stage,'receipt SHA',sha(stage/RECEIPT),'manifest SHA',sha(manifest_file),'new pack',pcksha,'inherited',len(inherited),'added',len(adds))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--native-proof',type=Path,default=NATIVE)
 for k in ('export-dir','export-receipt','packed-resource-proof','post-export-proof','output'):p.add_argument('--'+k,type=Path,required=True)
 args=p.parse_args();args.output=args.output.resolve();package(args)
