#!/usr/bin/env python3
"""Exact R108 private native-only export -> independent native proof -> byte-bound stage.
No work unless explicit subcommand and fresh output. No public/push/browser.
"""
import argparse,base64,hashlib,json,os,pathlib,re,shutil,subprocess,sys
D=pathlib.Path(__file__).resolve().parent; W=D.parent
S=W/'vc-r108-four-hd-materials-private-source'
# Exact frozen pins completed after actual import/receipt; intentionally HOLD until present.
PINFILE=D/'frozen-pins.json'
PINDATA=json.loads(PINFILE.read_text()) if PINFILE.is_file() else {}
SRC_SHA=PINDATA.get('source_receipt_sha256','')
IMPORT_SHA=PINDATA.get('import_receipt_sha256','')
B=W/'vc-r106-art-quality-private-source'
ENGINE=pathlib.Path('/tmp/vc-r32-work/pack/godot'); Z=pathlib.Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
H=pathlib.Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
FIX=D/'proof_r94_art_clarity.gd'; HOST=D/'host.template.mjs'; ATTEST=D/'r65-frame-attest.mjs'; AIM=D/'wait-current-four-native-aim-r90.mjs'; BOOT=D/'native-only-boot.template.mjs'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'855a45205dbdf24d89c8ee6005533a3499deb0fe9c908764723208f3a28aa04f',HOST:'926bc86366a4335261fa6961b9d4f4a53b2313d3cf111551e9ce1476c308be54',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'fedeed74bf14d92be6f9be7fe1df1c41576665faef60706d165fd5263a5f950f',BOOT:'05d5c598b2ad63b73d0f85220ce54837b888c29ab7b8e55bb0c0dea28a81b91b'}
STEM='frontier-r108-native-playable-private'; ENTRY='frontier-four-r108-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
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
 need(SRC_SHA and IMPORT_SHA and sha(S/'source-receipt.json')==SRC_SHA and sha(S/'actual-import-receipt.json')==IMPORT_SHA,'exact frozen R108 actual import receipt')
 r=scan(S/'project');a=get(S/'source-receipt.json');imp=get(S/'actual-import-receipt.json')
 need(a['schema']=='vc-r108-hd-materials-private-source/1' and imp['schema']=='vc-r108-hd-materials-actual-import/1' and not a['public'] and not imp['public'] and imp['source_receipt_sha256']==SRC_SHA,'private exact source/actual import')
 for n in ['source','import','full']:
  f=S/f'actual-{n}-files.json';need(sha(f)==imp[n+'_files_sha256'] and get(f)==sub(r,n),'exact frozen imported '+n)
  f=S/f'pre-import-{n}-files.json';need(sha(f)==a['exact_'+n+'_hashes_sha256'],'exact preimport '+n)
 pre=get(S/'pre-import-full-files.json');old=sub(pre,'source')
 need(imp['actual_import_exit']==0 and (S/'actual-import.exit').read_text().strip()=='0' and sha(S/'actual-import.log')==imp['actual_import_log_sha256'] and imp['godot_version']=='4.6.3.stable.official.7d41c59c4' and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',(S/'actual-import.log').read_text()),'actual clean native target importer')
 need(sub(r,'source')==old|imp['new_source_sidecars'],'unchanged preexisting source bytes except actual new sidecars')
 oldimp=sub(pre,'import');newimp=sub(r,'import');changes={k:{'before':oldimp.get(k),'after':v} for k,v in newimp.items() if oldimp.get(k)!=v}
 need(set(oldimp)<=set(newimp) and changes==imp['changed_imports'] and all(k.startswith('.godot/imported/house.png-') for k in changes),'actual exact corrected icon cache delta only')
 need(r['frontier_r50_timber_reserved_contacts_candidate.gd']=='cc6b3048d8598f78ed547999f611940ebe029a08773f38f1b3a6d587940249d6' and r['frontier_r78_native_detailed_keep.gd']=='94b6a10f569f6a61daed1074dea4d1eda278102ee1299c75c50427d887ede6a3' and r['frontier_r102_private_civic_precinct.gd']=='fa473c3f98b67b10ae35feaac7b18a7487ae6522f46b27ea140b0ce8b454ede9','actual crop authority and scoped castle/held alternate')
 paid=W/'vc-r104-paid-crop-contact-native-source/actual-native-receipt.json';need(sha(paid)=='4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb' and get(paid)['actual']['pass'] and get(paid)['actual_model_sha256']==r['frontier_r50_timber_reserved_contacts_candidate.gd'],'actual earlier paid native crop proof retained')
 old=W/'vc-r105-native-only-browser-proof/receipt.json';need(sha(old)=='d22676aed25af9ff304b0662289cd4845be1fd2ce4716e87f6505f8d9ff9ac65' and get(old)['screenshot']['qualified'],'actual R105 rejected visual evidence retained')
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
 need(i==sub(source,'import'),'exact actual R108 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack,inspect_spacing
 p=Pack(path);ex=[pathlib.Path(x).stem for x in fixture_names(source)]+[FIX.stem,'proof_r108_visual_product','proof_r97_current_relief_courtyard','r108_four_ground_check','frontier_r48_timber_worker_spacing_candidate']
 req=['frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r95_native_lead_roof.gd','frontier_r102_private_civic_precinct.gd','frontier_r78_native_detailed_keep.gd','frontier_r106_native_cobblestone.gd','frontier_r66_command_art_hud.gd','frontier_r93_pine_photo_detail.gd','frontier_flora.gd','frontier_recovery_pine_grove.gd','frontier_v14_civic_forest_dense_shell.gd','frontier_v15_civic_crossroads_forest_dense_shell.gd','frontier_v9_r043_woodland_shell.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','frontier_r83_startup_transition_bridge.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r90_native_compact_aim.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
 proof=inspect_spacing(path,SCENE,req,ex)
 raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/','art/native-r95-lead/','art/native-r96-forest/','art/native-r102-civic/','art/native-r106-cobblestone/')) and k.endswith(('.bin','.json','.md'))}
 need('art/native-r95-lead/SOURCE-CREDITS.md' in raw and 'art/native-r95-lead/SOURCE-RECEIPT.json' in raw and 'art/native-r106-cobblestone/SOURCE-CREDITS.md' in raw and 'art/native-r106-cobblestone/SOURCE-RECEIPT.json' in raw and 'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json' in raw,'actual source notices and new official foliage attribution')
 need(sum(k.endswith('.bin') for k in raw)==42 and all(bsha(p.read(k))==v for k,v in raw.items()),'actual forty-two exact raw native HD maps and credits')
 packed={k:bsha(p.read(k)) for k in p.entries if k.startswith('.godot/imported/')}
 need(packed and all(source.get(k)==v for k,v in packed.items()),'actual imported resource byte closure')
 remaps={}
 for k in sorted(source):
  if not k.endswith('.import') or not k.startswith(('ui/portraits/r93/','ui/portraits/r104/','art/native-r96-forest/','art/native-r102-civic/')):continue
  raw_src=(project/k).read_bytes();need(bsha(raw_src)==source[k] and raw_src.count(b'[deps]')==1,'exact source import metadata '+k)
  expected=raw_src.split(b'[deps]',1)[0].rstrip(b'\n')+b'\n\x00'
  targets=re.findall(rb'path(?:\.[a-z]+)?="res://(\.godot/imported/[^"]+)"',expected)
  need(targets and all(t.decode() in packed for t in targets) and k in p.entries and p.read(k)==expected,'actual runtime import remap and imported resources '+k)
  remaps[k]={'remap_sha256':bsha(expected),'packed_imports':{t.decode():packed[t.decode()] for t in targets}}
 need(sum(k.startswith('ui/portraits/r93/') for k in remaps)==2 and sum(k.startswith('ui/portraits/r104/') for k in remaps)==5 and sum(k.startswith('art/native-r96-forest/') for k in remaps)==15 and sum(k.startswith('art/native-r102-civic/') for k in remaps)==47,'exact 69 relevant runtime remaps, archived civic retained')
 credits={}
 for k in ['ui/portraits/r93/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-RECEIPT.json']:
  need(bsha(p.read(k))==source[k],'exact portrait credit/source receipt '+k);credits[k]=source[k]
 for body in ['tevy-castle-keep-lod1-standard','vinish-farmer-detail-body']:
  need(any(k.startswith('.godot/imported/'+body+'.glb-') and k.endswith('.scn') for k in packed),'actual imported source scene '+body)
 need(not any(k.startswith('art/native-r86-forest/') for k in p.entries),'old R88 forest pilot not packed')
 need(not any(re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.(?:gdc|gd\.remap)$',k,re.I) for k in p.entries),'no proof fixture scripts packed')
 return {'compiled_resources':proof,'raw_native_hd_sources':raw,'packed_imports':packed,'runtime_remaps':remaps,'portrait_credits':credits,'all_fixture_scripts_excluded':True}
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
 out=out.absolute();need(out.is_relative_to(W) and out.name.startswith('vc-r108-') and out.is_dir() and not (out/'export-receipt.json').exists(),'exact existing independent R108 output, no overwrite')
 r=audit_source();p=out/'project';log=out/'export.log'
 text=log.read_text()
 need((out/'export.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean already executed export process')
 need((out/'output'/(STEM+'.pck')).is_file(),'existing actual pack only, no rerun')
 post=validate_post(p,r);need(audit_source()==r,'R108 and R102 frozen')
 pack=out/'output'/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(out/'output'/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r108-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in (out/'output').iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','actual_import_receipt_sha256':IMPORT_SHA,'exact_native_crop_contact_pass_sha256':'4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb','exact_prior_r102_capture_hold_sha256':'d880f3d5d424e283a67ff4e7ce36a61a2436498d0d90f6c6a0526d85c2590fa0','exact_prior_r100_browser_raster_receipt_sha256':'8cdf0a524b229670fba369c5ceb0b5d1488180bba558acc43d835aedadfacffd','exact_prior_r100_visual_quality_hold_sha256':'f8ebb7a6e3ef5daf3c7906b47e42a49c24167ad9a8639e8bf8da4bf6b2d6c689','native_only_private':True,'public':False,'browser':False}
 write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r108-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
 need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'],'actual clean export process receipt')
 need({x.name:row(x) for x in (out/'output').iterdir() if x.is_file()}==q['files'],'actual exact export files')
 pack=out/'output'/(STEM+'.pck');need(sha(pack)==q['pack_sha256'] and pack_audit(pack,p,r)==q['audit'],'exact pack byte audit')
 return q
NATIVE_RECEIPT=PINDATA.get('native_receipt_sha256','')
def verify_native_art(proof,psha):
 need(NATIVE_RECEIPT and psha==NATIVE_RECEIPT and sha(proof/'actual-native-receipt.json')==psha,'exact actual R108 native proof receipt')
 v=get(proof/'actual-native-receipt.json')
 need(v['schema']=='vc-r108-native-hd-materials-proof-receipt/1' and v['source_receipt_sha256']==SRC_SHA and v['actual_import_receipt_sha256']==IMPORT_SHA and v['actual_project_bytes_unchanged'] and v['actual_native_run'] and v['actual_native_exit']==1 and v['actual_check_exit']==0 and v['private_partial_art_only'] and not v['full_integrated_pass'] and v['actual_cobblestone_held'] and not v['actual_raster'] and not v['public'],'actual private exact native product observation')
 log=proof/v['raw_native_log_file'];text=log.read_text()
 need(v['raw_native_log_sha256']==sha(log) and not re.search(r'(?mi)^(SHADER ERROR|SCRIPT ERROR|ERROR):',text),'actual clean native log')
 need(v['actual_native_engine'] in text and v['target_import_export_engine']=='Godot Engine v4.6.3.stable.official.7d41c59c4' and v['actual_native_engine']==v['target_import_export_engine'],'native observation engine distinguished from exact target')
 markers=[json.loads(l.split('R108_NATIVE_MATERIALS_PROOF ',1)[1]) for l in text.splitlines() if l.startswith('R108_NATIVE_MATERIALS_PROOF ')]
 need(len(markers)==1 and markers[0]==v['actual'],'actual exact native observation marker')
 a=v['actual'];need(not a['pass'] and a['failures']==['actual same native ground 2K cobblestone and exact legal masks','actual original 2K source paver diff','actual original 2K source paver normal','actual original 2K source paver arm','actual own courtyard remains exact legal 81 cells with current 2K stone'] and a['native_state_unchanged_after_tick40'] and not a['actual_raster'] and not a['release_qualified'],'actual native no-raster private proof')
 c=a['actual_castle'];p=a['actual_paver'];e=a['actual_environment']
 need(c['actual_visible_detail'] and c['source_triangles']==15600 and c['original_visible_query_body_retained'] and len(c['actual_curtain_masonry'])==2 and not a['held_alternate']['actual_view_active'] and not a['held_alternate']['normal_match_replacement_allowed'],'actual private castle and curtain restoration')
 need(not p['actual_bound'] and not p['same_material_shader_and_legal_masks'] and not p['actual_rows'] and p['loading_keys']==['diff','normal','arm'] and p['reason']=='exact prior 512 source identity, current material or authority mismatch' and any(x['seat']==0 and x['actual_existing_gate_stone_pixels']==512 and x['actual_occupied_cells']==81 and x['actual_original_query_body_retained'] for x in a['actual_court']['actual_current_retired_paving']) and e['actual_active_grove_count']==2 and e['actual_leaf_source_dimensions']=={'spruce':2048,'beech':2048} and e['actual_hd_bark_mip_textures_bound'],'actual current HD foliage and explicit 512 cobble HOLD')
 fixture=W/'vc-r108-prep/actual-material-proof/proof_r108_native_materials.gd'
 need(v['fixture_sha256']==sha(fixture) and scan(S/'project')==audit_source(),'actual exact external fixture and frozen source')
 return {'native_current_castle_foliage_partial_pass':True,'native_cobblestone_qualified':False,'full_integrated_native_pass':False,'native_observation_engine':v['actual_native_engine'],'target_engine':v['target_import_export_engine'],'actual_target_native_runtime_verified':v['actual_native_engine']==v['target_import_export_engine'],'native_receipt_sha256':psha,'quality_admitted':False,'actual_native_raster':False,'combined_browser_actual_proof_required':True}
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
 manifest={'schema':'vc-r108-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'native_art_proof_sha256':psha,'native_observation_pair':v,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(ex/'output'/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r108-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r108-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_native_art_proof_sha256':psha,'native_observation_pair':v,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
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
