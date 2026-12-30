#!/usr/bin/env python3
"""Exact R96 private native-only export -> independent native proof -> byte-bound stage.
No work unless explicit subcommand and fresh output. No public/push/browser.
"""
import argparse,base64,hashlib,json,os,pathlib,re,shutil,subprocess,sys
D=pathlib.Path(__file__).resolve().parent; W=D.parent
S=W/'vc-r96-four-visual-product-source'; SRC_SHA='cef5c3807839a4e8a39121a8e34f5a3f67d604bde2dd9b44248b2442c6b620e9'
B=W/'vc-r94-four-art-clarity-source'; B_SHA='2ccdcdc189c5f360ff0f1bf3cb19edb90e3382f0c9e9a408f6a4c9f455a4d1c9'
ENGINE=pathlib.Path('/tmp/vc-r32-work/pack/godot'); Z=pathlib.Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
H=pathlib.Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
FIX=D/'proof_r94_art_clarity.gd'; HOST=D/'host.template.mjs'; ATTEST=D/'r65-frame-attest.mjs'; AIM=D/'wait-current-four-native-aim-r90.mjs'; BOOT=D/'native-only-boot.template.mjs'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'855a45205dbdf24d89c8ee6005533a3499deb0fe9c908764723208f3a28aa04f',HOST:'926bc86366a4335261fa6961b9d4f4a53b2313d3cf111551e9ce1476c308be54',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'c792376766e18e9654871b68860130ceb985984c302d6a577550a72c680ff26c',BOOT:'17043e3d975a03ff58c78d4f3cba5898d95b3f1b53c6d5894ff76f279ca2e3f6'}
STEM='frontier-r96-native-playable-private'; ENTRY='frontier-four-r96-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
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
 need(sha(S/'source-receipt.json')==SRC_SHA and sha(B/'source-receipt.json')==B_SHA,'exact R96 and R94 receipts')
 r=scan(S/'project');b=scan(B/'project');need(b==get(B/'full-files.json'),'R94 unchanged')
 a=get(S/'source-receipt.json')
 for n in ['source','import','full']:
  f=S/f'{n}-files.json';need([len(sub(r,n)),sha(f)]==a[n] and get(f)==sub(r,n),'exact R96 '+n)
 need(a['native_model_unchanged'] and not a['public'] and not a['actual_runtime'] and a['base_r94_art_source_sha256']==B_SHA,'private native product source')
 changed={k for k in b.keys()|r.keys() if b.get(k)!=r.get(k)}
 need(len(changed)==39 and all(r.get(k)==v for k,v in sub(b,'import').items()) and len(sub(r,'import'))==542,'exact 39 combined visual deltas, original 538 imports unchanged and four genuine new portrait cache rows')
 need(r['frontier_r50_timber_reserved_contacts_candidate.gd']=='e2467263bcc0b9591b3de42262243295debf03eb2f26231256f7411e120ec0ca' and r['frontier_r90_native_compact_aim.gd']=='060a75ef672cbaf8433ad7c11d08fd1ba10779a83fb71ec3c64ab42617aa3f45' and r['frontier_r86_tactical_camera.gd']==b['frontier_r86_tactical_camera.gd'],'exact paid, compact aim, camera')
 need(a['actual_portraits_import_receipt_sha256']=='7c05d121f0553cb45a118d85f6608ae23313d64dab1de5eff5a7b86d0fcfd98b' and a['roof_source_receipt_sha256']==r['art/native-r95-lead/SOURCE-RECEIPT.json'],'exact actual import and lead photo credit receipt')
 old=W/'vc-r94-native-only-browser-proof/receipt.json'
 need(sha(old)=='71ce9c6a776db48bf684896f55dae795ec1fcf4933fbb1865a1ece76bbcd0dbf' and get(old)['pass'] and get(old)['trusted_native_worker_selected'],'actual prior R94 browser PASS')
 paid=W/'vc-r90-native-paid-guard-contact-proof/actual-native-receipt.json';need(sha(paid)=='0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','separate exact actual paid contact proof')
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
 need(i==sub(source,'import'),'exact inherited 542 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack,inspect_spacing
 p=Pack(path);ex=[pathlib.Path(x).stem for x in fixture_names(source)]+[FIX.stem,'proof_r96_visual_product','proof_r97_current_relief_courtyard','r96_four_ground_check','frontier_r48_timber_worker_spacing_candidate']
 req=['frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r95_native_lead_roof.gd','frontier_r66_command_art_hud.gd','frontier_r93_pine_photo_detail.gd','frontier_flora.gd','frontier_recovery_pine_grove.gd','frontier_v14_civic_forest_dense_shell.gd','frontier_v15_civic_crossroads_forest_dense_shell.gd','frontier_v9_r043_woodland_shell.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','frontier_r83_startup_transition_bridge.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r90_native_compact_aim.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
 proof=inspect_spacing(path,SCENE,req,ex)
 raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/','art/native-r95-lead/')) and k.endswith(('.bin','.json','.md'))}
 need('art/native-r95-lead/SOURCE-CREDITS.md' in raw and 'art/native-r95-lead/SOURCE-RECEIPT.json' in raw,'actual lead attribution and source receipt')
 need(sum(k.endswith('.bin') for k in raw)==30 and all(bsha(p.read(k))==v for k,v in raw.items()),'exact genuine native HD ground/architecture/worker source maps and credits packed')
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
 need(not any(k.startswith('art/native-r86-forest/') or 'tevy-european-beech-lod2-standard' in k for k in p.entries),'R88 forest pilot not packed')
 need(not any(re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.(?:gdc|gd\.remap)$',k,re.I) for k in p.entries),'no proof fixture scripts packed')
 return {'compiled_resources':proof,'raw_native_hd_sources':raw,'packed_imports':packed,'portrait_imports':portraits,'portrait_credits_sha256':source[credit],'all_fixture_scripts_excluded':True}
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
 out=out.absolute();need(out.is_relative_to(W) and out.name.startswith('vc-r96-') and out.is_dir() and not (out/'export-receipt.json').exists(),'exact existing independent R96 output, no overwrite')
 r=audit_source();p=out/'project';log=out/'export.log'
 text=log.read_text()
 need((out/'export.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean already executed export process')
 need((out/'output'/(STEM+'.pck')).is_file(),'existing actual pack only, no rerun')
 post=validate_post(p,r);need(audit_source()==r,'R96 and R94 frozen')
 pack=out/'output'/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(out/'output'/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r96-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in (out/'output').iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','exact_preexport_native_courtyard_proof_sha256':'ddfe1d1a61062c820092026542812bb32214efa222adfbb8c2eee4c3a9d0b3d9','native_only_private':True,'public':False,'browser':False}
 write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r96-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
 need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'],'actual clean export process receipt')
 need({x.name:row(x) for x in (out/'output').iterdir() if x.is_file()}==q['files'],'actual exact export files')
 pack=out/'output'/(STEM+'.pck');need(sha(pack)==q['pack_sha256'] and pack_audit(pack,p,r)==q['audit'],'exact pack byte audit')
 return q
NATIVE_PARTIAL='3eee0c2dc0af7dd55f2e97599e2563e1063f178014409009027286a29f3c15af'
NATIVE_LIFECYCLE='181b5349d401e659677f7ae0081416fa5221eafc4dbf7adc45af2d56c690d0bc'
def verify_native_art(proof,psha):
 p=proof/'actual-native-receipt.json';q=proof/'actual-native-r97-receipt.json'
 need(sha(p)==NATIVE_PARTIAL and psha==NATIVE_LIFECYCLE and sha(q)==psha,'exact two independently observed native partial receipts')
 v=get(p);w=get(q)
 need(v['schema']=='vc-r96-native-visual-product-proof-receipt/1' and w['schema']=='vc-r97-native-relief-courtyard-lifecycle-receipt/1' and v['source_receipt_sha256']==w['source_receipt_sha256']==SRC_SHA,'exact integrated frozen source receipts')
 for r,n,marker in [(v,'native','R96_NATIVE_VISUAL_PRODUCT_PROOF '),(w,'native-r97','R97_NATIVE_RELIEF_COURTYARD ')]:
  log=proof/(n+'.log');text=log.read_text()
  need(r['actual_exit']==1 and (proof/(n+'.exit')).read_text().strip()=='1' and r['raw_log_sha256']==sha(log) and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text,'exact actual separate native HOLD receipts')
  marks=[x.split(marker,1)[1] for x in text.splitlines() if x.startswith(marker)]
  need(len(marks)==1 and json.loads(marks[0])==r['actual'] and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'one actual native observation with original failures preserved')
 a=v['actual'];b=w['actual'];env=a['actual_ground'];roof=a['actual_roof']
 need(not a['pass'] and a['failures']==['prior organic occupied courtyard and native query still intact'] and v['art_materials_actual_pass'] and v['actual_portraits_visible_native_pass'] and v['actual_paid_barracks_native_pass'] and v['combined_courtyard_hold'],'preserve initial missing lifecycle HOLD')
 need(env['actual_normal_maps_bound'] and env['ground_material_profile']=='vc-r95-original-photo-relief-2k/1' and env['normal_source_pixels']==[2048,2048] and env['normal_source_sha256']==['df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'],'actual separate native 2K original normal bind')
 need(roof['actual_bound'] and roof['actual_role']=='lead_l1' and roof['actual_diffuse_normal_arm_dims']==[2048,256,256] and roof['source_photo_sha256']=='76381656476ede2a9b31e58c8c260871e8e8ca9eb776176788c78d1715d5193d','actual separate native lead photo bind')
 need(any(x['id']==1 and {tuple(z['pixels']) for z in x['actual_current_bound_surface_dimensions'] if z['actual_image_texture']}>={(836,1708),(2048,2048)} for x in env['actual_prior_native_photo_groves']),'actual prior pine source current')
 need(all(any(x['role']==role and x['r93_actual_material_uv_scale_verified'] and x['diffuse_pixels']==2048 for x in a['actual_architecture']['current_onscreen_castle_roles']) for role in ['dressed_l1','wood_l1']),'actual castle role corrections')
 need(a['worker_visible_card']['pixels']==[512,512] and a['worker_visible_card']['path']=='res://ui/portraits/r93/villager.png' and a['archer_visible_command']['pixels']==[512,512] and a['archer_visible_command']['path']=='res://ui/portraits/r93/archer.png' and a['archer_visible_command']['same_native_button'] and a['archer_visible_command']['same_original_pressed_connection_count'] and a['actual_paid_barracks']['wood_debit']==70 and not a['actual_archer_paid_or_trained'],'actual native 512 selected card/command and separate actual paid barracks')
 need(not b['pass'] and b['failures']==['actual terrain relief and native atlas bindings: required disabled flag staff_overview'] and w['actual_courtyard_current_pass'] and w['extra_ground_fixture_hold'],'preserve extra uniform observation HOLD')
 court=b['actual_courtyard'];rows=court['actual_current_retired_paving'];ground=b['actual_ground_binding']
 need(not court['error'] and not court['native_model_changed'] and {r['seat'] for r in rows}=={0,1} and all(r['actual_occupied_cells']==81 and r['actual_ground_source_pixels']==[2048,2048] and r['actual_legacy_square_hidden'] and r['actual_original_paving_mesh_retained'] and r['actual_original_query_body_retained'] for r in rows),'actual independent current 4P courtyard both seats')
 need(ground['actual_shader_sha256']=='9c0254640dd202ad2be9d65cfca917a7ec32f6a1603db7d30d3258bc5eea05fa' and ground['actual_uniform_flags']['staff_overview'] is None and all(ground['actual_uniform_flags'][k] is True for k in ['civic_landscape','district_contact_enabled','district_landscape','fog_enabled','r82_native_detail','realm_landcover','realm_mature_roads','realm_meadow_photo','realm_worn_route_profile']) and ground['actual_uniform_flags']['water'] is False and ground['actual_uniform_flags']['decor'] is False,'actual native current shader and flags; absent staff_overview recorded, not a PASS')
 rr=scan(proof/'project');orig=audit_source();extra={'proof_r96_visual_product.gd':v['fixture_sha256'],'proof_r97_current_relief_courtyard.gd':w['fixture_sha256'],'r96_four_ground_check.gd':w['helper_sha256']}
 need(rr==orig|extra and (proof/'check.exit').read_text().strip()=='0' and (proof/'check-r97.exit').read_text().strip()=='0','exact frozen source plus three proof-only scripts; parser passed')
 return {'native_material_portrait_payment_observed':True,'native_current_courtyard_observed':True,'combined_native_fixture_pass':False,'native_partial_sha256':NATIVE_PARTIAL,'native_lifecycle_sha256':NATIVE_LIFECYCLE,'combined_browser_actual_proof_required':True}
def stage(out,ex,exsha,proof,psha):
 q=verify_export(ex,exsha);v=verify_native_art(proof,psha)
 out=fresh(out,sum(x['bytes'] for x in q['files'].values()));(out/'runtime').mkdir()
 pack=STEM+'-'+q['pack_sha256']+'.pck'
 for n,r in q['files'].items():
  if n.endswith('.html'):continue
  dst=out/(pack if n.endswith('.pck') else n);shutil.copy2(ex/'output'/n,dst);need(row(dst)==r,'actual export file copy')
 # Passive packet decoder from exact native host; no Three assets.
 hostsource={'host_template_sha256':sha(HOST),'attest_module_sha256':sha(ATTEST),'boot_template_sha256':sha(BOOT),'scope':'native packet readback only; no render/lease/commands'}
 write(out/'passive-host-source.json',hostsource);hsrc=sha(out/'passive-host-source.json')
 host=HOST.read_text()
 for k,val in [('QUALIFIED_PACK_SHA256',q['pack_sha256']),('QUALIFIED_ROUTE_PROOF_SHA256',psha),('QUALIFIED_RENDER_SOURCE_SHA256',hsrc)]:
  marker=k+"=''";need(host.count(marker)==1,'one host pin');host=host.replace(marker,k+"='"+val+"'")
 (out/'runtime/r83-startup-admission.mjs').write_text(host);shutil.copy2(ATTEST,out/'runtime/r65-frame-attest.mjs');shutil.copy2(AIM,out/'runtime/wait-current-four-native-aim-r90.mjs')
 manifest={'schema':'vc-r96-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'native_art_proof_sha256':psha,'native_observation_pair':v,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(ex/'output'/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r96-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r96-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_native_art_proof_sha256':psha,'native_observation_pair':v,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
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
