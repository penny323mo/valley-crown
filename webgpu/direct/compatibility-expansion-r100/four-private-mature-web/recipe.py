#!/usr/bin/env python3
"""Exact R100 private native-only export -> independent native proof -> byte-bound stage.
No work unless explicit subcommand and fresh output. No public/push/browser.
"""
import argparse,base64,hashlib,json,os,pathlib,re,shutil,subprocess,sys
D=pathlib.Path(__file__).resolve().parent; W=D.parent
S=W/'vc-r100-four-visual-forward-fix-source'; SRC_SHA='25f1855885987f7251c3f5f4e2c8589262cb7c9f7b862a22361ae0258c0dd43c'
B=W/'vc-r99-four-integrated-private-source'; B_SHA='3a05121b0fdcc0a845b892ef30cbdb18be20289ef96fb69e46f44e9ea8cd1047'
ENGINE=pathlib.Path('/tmp/vc-r32-work/pack/godot'); Z=pathlib.Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
H=pathlib.Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
FIX=D/'proof_r94_art_clarity.gd'; HOST=D/'host.template.mjs'; ATTEST=D/'r65-frame-attest.mjs'; AIM=D/'wait-current-four-native-aim-r90.mjs'; BOOT=D/'native-only-boot.template.mjs'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'855a45205dbdf24d89c8ee6005533a3499deb0fe9c908764723208f3a28aa04f',HOST:'926bc86366a4335261fa6961b9d4f4a53b2313d3cf111551e9ce1476c308be54',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'07f33e3c80fab3bc304a03672e99eeaa04632de531cbf734cae74348367cd39d',BOOT:'0de04457e17780d220ff20bc23c5ec9d4e90b2dcfeb7d5df84afba0641e8519c'}
STEM='frontier-r100-native-playable-private'; ENTRY='frontier-four-r100-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
WIRE='vc-r83-four-watchdog-pulse-transition/1'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def sri(p):return 'sha256-'+base64.b64encode(bytes.fromhex(sha(p))).decode()
def get(p):return json.loads(p.read_text())
def write(p,d):
 with p.open('x') as f:json.dump(d,f,indent=2,sort_keys=True);f.write('\n')
def scan(p):
 r={}
 for x in sorted(p.rglob('*')):
  need(not x.is_symlink(),'no source symlink')
  if x.is_file():r[x.relative_to(p).as_posix()]=sha(x)
 return r
def sub(r,n):return {k:v for k,v in r.items() if n=='full' or n=='source' and not k.startswith('.godot/') or n=='import' and k.startswith('.godot/imported/')}
def audit_source():
 for p,h in PINS.items():need(sha(p)==h,'exact tool/source '+str(p))
 need(sha(S/'source-receipt.json')==SRC_SHA and sha(B/'actual-import-receipt.json')==B_SHA,'exact R100 and R99 imported receipts')
 r=scan(S/'project');b=scan(B/'project');need(b==get(B/'actual-full-files.json'),'R99 imported project unchanged')
 a=get(S/'source-receipt.json');prior=get(B/'actual-import-receipt.json')
 for n in ['source','import','full']:
  f=S/f'{n}-files.json';need([len(sub(r,n)),sha(f)]==a[n] and get(f)==sub(r,n),'exact R100 '+n)
 need(a['actual_572_imports_inherited_exact'] and not a['public'] and not a['actual_runtime'] and a['base_actual_import_receipt_sha256']==B_SHA,'private source only')
 changes={k:{'old':b.get(k),'new':r.get(k)} for k in b.keys()|r.keys() if b.get(k)!=r.get(k)}
 need(changes==a['five_source_deltas'] and len(changes)==5 and sub(b,'import')==sub(r,'import') and len(sub(r,'import'))==572,'exact five source fixes and all actual 572 imports unchanged')
 need(prior['inherited_imports_542_unchanged'] and len(prior['new_imports'])==30,'actual inherited original and 3 new tree import closure')
 need(r['frontier_r50_timber_reserved_contacts_candidate.gd']=='e2467263bcc0b9591b3de42262243295debf03eb2f26231256f7411e120ec0ca' and r['frontier_r90_native_compact_aim.gd']==b['frontier_r90_native_compact_aim.gd'] and r['frontier_r86_tactical_camera.gd']==b['frontier_r86_tactical_camera.gd'],'exact paid model, currently integrated native compact aim/camera')
 old=W/'vc-r96-native-only-browser-proof/receipt.json'
 need(sha(old)=='c08f214de4d0c3daa8e1568a5a5cab7b204f9f94dbc4e2c32b979aec056c43f5' and get(old)['native_opening_pass'] and get(old)['screenshot']['qualified'] and not get(old)['trusted_native_worker_selected'],'actual prior R96 browser raster qualified; touch HOLD preserved')
 hold=B/'actual-native-receipt.json';need(sha(hold)==a['prior_actual_native_hold_sha256']=='4138d45144033095be39254b497934cfc4826a1dde31bcf4e0045902360cbcc9','prior R99 shader/HUD HOLD preserved')
 return r
def fresh(p,cost):
 p=p.absolute();need(not p.exists() and p.parent.is_dir() and p.is_relative_to(W),'fresh isolated scratch only')
 need(shutil.disk_usage(p.parent).free>=cost+128*1024**2,'disk guard')
 p.mkdir();return p
def fixture_names(source):
 return sorted(k for k in source if k.endswith('.gd') and re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.gd$',k,re.I))
def preset(p,source):
 text=p.read_text();need(text.count('include_filter="')==1 and text.count('exclude_filter="')==1,'exact preset anchors')
 # Old inherited r35/r36/r37 SceneTree proofs also explicitly excluded.
 names=fixture_names(source)+[FIX.name];include=[]
 for n in names:include.extend([n,n+'.uid'])
 m=re.search(r'^exclude_filter="([^"]*)"$',text,re.M);need(m,'exact exclusion')
 old=m.group(1).split(',');new=old+[x for x in include if x not in old]
 return text[:m.start(1)]+','.join(new)+text[m.end(1):]
def validate_post(project,source):
 r=scan(project);s=sub(r,'source');i=sub(r,'import');old=sub(source,'source');old['export_presets.cfg']=bsha(preset(S/'project/export_presets.cfg',source).encode())
 need(all(s.get(k)==v for k,v in old.items()),'source unexpectedly changed during export')
 need(all(k.endswith('.gd.uid') and k.removesuffix('.uid') in old for k in s.keys()-old.keys()),'unexpected added source')
 need(i==sub(source,'import'),'exact inherited 572 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack,inspect_spacing
 p=Pack(path);ex=[pathlib.Path(x).stem for x in fixture_names(source)]+[FIX.stem,'proof_r100_visual_product','proof_r97_current_relief_courtyard','r100_four_ground_check','frontier_r48_timber_worker_spacing_candidate']
 req=['frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r95_native_lead_roof.gd','frontier_r66_command_art_hud.gd','frontier_r93_pine_photo_detail.gd','frontier_flora.gd','frontier_recovery_pine_grove.gd','frontier_v14_civic_forest_dense_shell.gd','frontier_v15_civic_crossroads_forest_dense_shell.gd','frontier_v9_r043_woodland_shell.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','frontier_r83_startup_transition_bridge.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r90_native_compact_aim.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
 proof=inspect_spacing(path,SCENE,req,ex)
 raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/','art/native-r95-lead/','art/native-r96-forest/')) and k.endswith(('.bin','.json','.md'))}
 need('art/native-r95-lead/SOURCE-CREDITS.md' in raw and 'art/native-r95-lead/SOURCE-RECEIPT.json' in raw,'actual lead attribution and source receipt')
 need(sum(k.endswith('.bin') for k in raw if not k.startswith('art/native-r96-forest/'))==30 and sum(k.endswith('.bin') for k in raw if k.startswith('art/native-r96-forest/'))==3 and all(bsha(p.read(k))==v for k,v in raw.items()),'exact genuine native HD ground/architecture/worker source maps and credits packed')
 packed={k:bsha(p.read(k)) for k in p.entries if k.startswith('.godot/imported/')}
 need(packed and all(source.get(k)==v for k,v in packed.items()),'actual imported resource byte closure')
 portraits={}
 for name,imp in [('archer','40063b3fc9f77b6defa43a00bb5221b5'),('villager','e375af5eeb10bfe90bcf3d9e45df2e56')]:
  tex=f'.godot/imported/{name}.png-{imp}.ctex';remap=f'ui/portraits/r93/{name}.png.import'
  source_import=(project/remap).read_bytes()
  need(bsha(source_import)==source[remap] and source_import.count(b'[deps]')==1 and b'\n[params]\n' in source_import,'exact original portrait import metadata')
  # Official Godot packed runtime metadata keeps exact [remap] section,
  # drops editor-only [deps]/[params], and appends terminal NUL.
  expected=source_import.split(b'[deps]',1)[0].rstrip(b'\n')+b'\n\x00'
  need(tex in packed and packed[tex]==source[tex] and remap in p.entries and p.read(remap)==expected and ('res://'+tex).encode() in expected,'actual new imported 512 portrait and exact own runtime remap '+name)
  portraits[name]={'import':tex,'sha256':packed[tex],'remap':remap,'source_import_sha256':source[remap],'remap_sha256':bsha(expected),'runtime_format':'exact original remap section, Godot strips editor deps/params and appends NUL'}
 credit='ui/portraits/r93/SOURCE-CREDITS.md'
 need(bsha(p.read(credit))==source[credit],'actual authored portrait license credits packed')

 for body in ['tevy-castle-keep-lod1-standard','vinish-farmer-detail-body']:
  need(any(k.startswith('.godot/imported/'+body+'.glb-') and k.endswith('.scn') for k in packed),'actual imported source scene '+body)
 need(not any(k.startswith('art/native-r86-forest/') for k in p.entries),'old R88 forest pilot not packed')
 prior=get(B/'actual-import-receipt.json')
 tree_runtime={k:h for k,h in prior['new_imports'].items() if not k.endswith('.md5')}
 need(len(tree_runtime)==15 and sum(k.endswith('.scn') for k in tree_runtime)==3 and sum(k.endswith('.ctex') for k in tree_runtime)==12 and all(packed.get(k)==h for k,h in tree_runtime.items()),'actual imported three mature tree scenes and twelve texture closure')
 forest_meta={}
 for k in sorted(k for k in prior['new_source_sidecars'] if k.startswith('art/native-r96-forest/') and k.endswith('.import')):
  raw_src=(project/k).read_bytes()
  need(bsha(raw_src)==source[k] and raw_src.count(b'[deps]')==1,'exact tree source import metadata '+k)
  expected=raw_src.split(b'[deps]',1)[0].rstrip(b'\n')+b'\n\x00'
  need(k in p.entries and p.read(k)==expected,'actual runtime tree import remap '+k)
  forest_meta[k]=bsha(expected)
 need(len(forest_meta)==15 and 'art/native-r96-forest/TEVY-CC0-SOURCE-CREDITS.json' in raw and 'art/native-r96-forest/LEAF-MIP-PROVENANCE.json' in raw,'leaf mip provenance and CC0 credits, 15 runtime remaps')
 need(not any(re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.(?:gdc|gd\.remap)$',k,re.I) for k in p.entries),'no proof fixture scripts packed')
 return {'compiled_resources':proof,'raw_native_hd_sources':raw,'packed_imports':packed,'portrait_imports':portraits,'portrait_credits_sha256':source[credit],'mature_forest_runtime_imports':tree_runtime,'mature_forest_runtime_remaps':forest_meta,'all_fixture_scripts_excluded':True}
def export(out):
 r=audit_source();base=S/'project';out=fresh(out,sum(x.stat().st_size for x in base.rglob('*') if x.is_file())+200*1024**2)
 p=out/'project';shutil.copytree(base,p);need(scan(p)==r,'exact independent copy')
 (p/'export_presets.cfg').write_text(preset(p/'export_presets.cfg',r))
 for name in ['data','cache','config','output']:(out/name).mkdir()
 t=out/'data/godot/export_templates/4.6.3.stable';t.mkdir(parents=True);shutil.copy2(Z,t/Z.name);need(sha(t/Z.name)==PINS[Z],'template exact')
 env=dict(os.environ,XDG_DATA_HOME=str(out/'data'),XDG_CACHE_HOME=str(out/'cache'),XDG_CONFIG_HOME=str(out/'config'))
 log=out/'export.log'
 with log.open('x') as f:run=subprocess.run([str(ENGINE),'--headless','--path',str(p),'--export-release','Web',str(out/'output'/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=240)
 (out/'export.exit').write_text(str(run.returncode)+'\n')
 need(run.returncode==0 and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',log.read_text()),'actual export clean')
 seal_existing(out)
def seal_existing(out):
 out=out.absolute();need(out.is_relative_to(W) and out.name.startswith('vc-r100-') and out.is_dir() and not (out/'export-receipt.json').exists(),'exact existing independent R100 output, no overwrite')
 r=audit_source();p=out/'project';log=out/'export.log'
 text=log.read_text()
 need((out/'export.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean already executed export process')
 need((out/'output'/(STEM+'.pck')).is_file(),'existing actual pack only, no rerun')
 post=validate_post(p,r);need(audit_source()==r,'R100 and R99 frozen')
 pack=out/'output'/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(out/'output'/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r100-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in (out/'output').iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','exact_prior_r99_native_hold_sha256':'4138d45144033095be39254b497934cfc4826a1dde31bcf4e0045902360cbcc9','exact_prior_r96_browser_raster_receipt_sha256':'c08f214de4d0c3daa8e1568a5a5cab7b204f9f94dbc4e2c32b979aec056c43f5','native_only_private':True,'public':False,'browser':False}
 write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r100-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
 need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'],'actual clean export process receipt')
 need({x.name:row(x) for x in (out/'output').iterdir() if x.is_file()}==q['files'],'actual exact export files')
 pack=out/'output'/(STEM+'.pck');need(sha(pack)==q['pack_sha256'] and pack_audit(pack,p,r)==q['audit'],'exact pack byte audit')
 return q
NATIVE_RECEIPT='9ed65629ac656f5b410d77e097ca266a4cc64725d61dc000fb3a36d15443b4d5'
def verify_native_art(proof,psha):
 need(proof.resolve()==S.resolve(),'exact external native proof root')
 p=proof/'actual-native-receipt.json';need(psha==NATIVE_RECEIPT and sha(p)==psha,'exact R100 actual native proof receipt')
 v=get(p);log=proof/'actual-native.log';text=log.read_text()
 need(v['schema']=='vc-r100-private-mature-forest-hud-actual-native-receipt/1' and v['source_receipt_sha256']==SRC_SHA and v['actual_project_bytes_unchanged'] and v['actual_native_run'] and v['actual_check_exit']==v['actual_native_exit']==0 and not v['actual_raster'] and not v['actual_browser'] and not v['physical_touch'] and not v['public'],'actual native private material/HUD source proof')
 need((proof/'actual-native.exit').read_text().strip()=='0' and (proof/'check-external.exit').read_text().strip()=='0' and v['raw_native_log_sha256']==sha(log)=='78ab1865512f41d359929553fb59aa3f1170ea00d132c08ac2f2e2567b398b85' and not re.search(r'(?mi)^(SHADER ERROR|SCRIPT ERROR|ERROR|FAIL)[: ]',text),'actual source native exit0, no shader or script errors')
 marks=[x.split('R100_PRIVATE_MATURE_FOREST_HUD_PROOF ',1)[1] for x in text.splitlines() if x.startswith('R100_PRIVATE_MATURE_FOREST_HUD_PROOF ')]
 need(len(marks)==1 and json.loads(marks[0])==v['actual'],'exact actual native observation log')
 a=v['actual'];env=a['environment'];groves=a['actual_groves'];faces=a['actual_visible_native_faces'];card=a['actual_current_portrait_readback']['selected_card'];courts=a['actual_court']['actual_current_retired_paving']
 need(a['pass'] and not a['failures'] and not a['actual_raster'] and not a['forest_quality_admitted'] and not a['phone'] and not a['physical_touch'],'native source proof PASS without public forest quality or raster claim')
 need(env['actual_normal_maps_bound'] and env['ground_composition_profile']=='vc-r98-coherent-native-landscape/1' and env['normal_source_pixels']==[2048,2048] and env['actual_leaf_mip_textures_bound'] and env['native_authored_forest_pilot_enabled'] and not env['native_authored_forest_admitted'],'actual composed ground and private authored forest pilot')
 need({g['id'] for g in groves}=={1,4} and all(g['triangles']==31440 and g['mask_cells']==25 and {m['role']:(m['pixels'],m['mip_count']) for m in g['leaf_materials']}=={'pine':(1024,10),'spruce':(1024,10),'beech':(512,9)} for g in groves),'actual two current groves within 25-cell masks')
 need({c['seat'] for c in courts}=={0,1} and all(c['actual_occupied_cells']==81 and c['actual_original_query_body_retained'] and c['actual_legacy_square_hidden'] for c in courts),'actual current native courtyard and original query')
 need(len(faces)==7 and all(f['art_mouse_ignore'] and f['pressed_connections']==1 for f in faces) and card['actual_r93_texture_identity'] and card['actual_source']['actual_source_pixels']==[512,512] and card['actual_source']['texture_path']=='res://ui/portraits/r93/villager.png','actual seven current medallions original controls and selected portrait512')
 need(v['fixture_sha256']==sha(proof/'proof_r100_native_external.gd')=='82e1b6764959dc3f190c0183e0af6f2e57628e33bda0f45b21b0db97c5929bfa' and scan(proof/'project')==audit_source(),'exact external fixture not included; frozen project and all 572 imports unchanged')
 return {'native_current_private_forest_ground_hud_pass':True,'native_receipt_sha256':psha,'forest_quality_admitted':False,'actual_native_raster':False,'combined_browser_actual_proof_required':True}
def stage(out,ex,exsha,proof,psha):
 q=verify_export(ex,exsha);v=verify_native_art(proof,psha)
 out=fresh(out,8*1024**2);(out/'runtime').mkdir()
 pack=STEM+'-'+q['pack_sha256']+'.pck'
 for n,r in q['files'].items():
  if n.endswith('.html'):continue
  dst=out/(pack if n.endswith('.pck') else n);os.link(ex/'output'/n,dst);need(row(dst)==r,'actual immutable exported artifact link, no duplicate transfer or mutation')
 # Passive packet decoder from exact native host; no Three assets.
 hostsource={'host_template_sha256':sha(HOST),'attest_module_sha256':sha(ATTEST),'boot_template_sha256':sha(BOOT),'scope':'native packet readback only; no render/lease/commands'}
 write(out/'passive-host-source.json',hostsource);hsrc=sha(out/'passive-host-source.json')
 host=HOST.read_text()
 for k,val in [('QUALIFIED_PACK_SHA256',q['pack_sha256']),('QUALIFIED_ROUTE_PROOF_SHA256',psha),('QUALIFIED_RENDER_SOURCE_SHA256',hsrc)]:
  marker=k+"=''";need(host.count(marker)==1,'one host pin');host=host.replace(marker,k+"='"+val+"'")
 (out/'runtime/r83-startup-admission.mjs').write_text(host);shutil.copy2(ATTEST,out/'runtime/r65-frame-attest.mjs');shutil.copy2(AIM,out/'runtime/wait-current-four-native-aim-r90.mjs')
 manifest={'schema':'vc-r100-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'native_art_proof_sha256':psha,'native_observation_pair':v,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(ex/'output'/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r100-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r100-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_native_art_proof_sha256':psha,'native_observation_pair':v,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
 print(sha(out/'stage-receipt.json'))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);sp=a.add_subparsers(dest='action',required=True)
 e=sp.add_parser('audit')
 e=sp.add_parser('export');e.add_argument('out',type=pathlib.Path)
 e=sp.add_parser('seal-existing');e.add_argument('out',type=pathlib.Path)
 for cmd in ['stage']:
  e=sp.add_parser(cmd);e.add_argument('out',type=pathlib.Path);e.add_argument('export',type=pathlib.Path);e.add_argument('--export-sha',required=True)
  if cmd=='stage':e.add_argument('proof',type=pathlib.Path);e.add_argument('--proof-sha',required=True)
 a=a.parse_args()
 try:
  if a.action=='audit':print('source exact',len(audit_source()))
  elif a.action=='export':export(a.out)
  elif a.action=='seal-existing':seal_existing(a.out)
  else:stage(a.out,a.export,a.export_sha,a.proof,a.proof_sha)
 except Exception as exc:sys.exit('HOLD: '+str(exc))
