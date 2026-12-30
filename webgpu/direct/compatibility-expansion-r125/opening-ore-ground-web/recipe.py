#!/usr/bin/env python3
"""Exact R125 private native-only export -> independent native proof -> byte-bound stage.
No work unless explicit subcommand and fresh output. No public/push/browser.
"""
import argparse,base64,hashlib,json,os,pathlib,re,shutil,subprocess,sys
D=pathlib.Path(__file__).resolve().parent; W=D.parent
S=W/'vc-r125-four-hd-materials-private-source'
# Exact frozen pins completed after actual import/receipt; intentionally HOLD until present.
PINFILE=D/'frozen-pins.json'
PINDATA=json.loads(PINFILE.read_text()) if PINFILE.is_file() else {}
S=W/PINDATA.get('source_directory','vc-r125-four-hd-materials-private-source')
SRC_SHA=PINDATA.get('source_receipt_sha256','')
IMPORT_SHA=PINDATA.get('import_receipt_sha256','')
B=W/'vc-r106-art-quality-private-source'
ENGINE=pathlib.Path('/tmp/vc-r32-work/pack/godot'); Z=pathlib.Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
H=pathlib.Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
FIX=D/'proof_r94_art_clarity.gd'; HOST=D/'host.template.mjs'; ATTEST=D/'r65-frame-attest.mjs'; AIM=D/'wait-current-four-native-aim-r90.mjs'; BOOT=D/'native-only-boot.template.mjs'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'855a45205dbdf24d89c8ee6005533a3499deb0fe9c908764723208f3a28aa04f',HOST:'e29c25fa38d8ca26c0bdd8158236db6b7de8637a2905d5cd3e9a2b674e3eddf2',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'fedeed74bf14d92be6f9be7fe1df1c41576665faef60706d165fd5263a5f950f',BOOT:'776123e2b870028ff07fcc248440ed4761a6c0bc51abe259153f1400b8c38e60'}
STEM='frontier-r125-native-playable-private'; ENTRY='frontier-four-r125-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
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
 need(SRC_SHA and IMPORT_SHA and sha(S/'source-receipt.json')==SRC_SHA and sha(S/'actual-import-receipt.json')==IMPORT_SHA,'exact frozen R125 actual import receipt')
 r=scan(S/'project');a=get(S/'source-receipt.json');imp=get(S/'actual-import-receipt.json')
 need(a['schema']==PINDATA.get('source_schema') and imp['schema']==PINDATA.get('import_schema') and not a['public'] and not imp['public'] and imp['source_receipt_sha256']==SRC_SHA,'private exact source/actual import')
 for n in ['source','import','full']:
  f=S/f'actual-{n}-files.json';need(sha(f)==imp[n+'_files_sha256'] and get(f)==sub(r,n),'exact frozen imported '+n)
  f=S/f'pre-import-{n}-files.json';need(sha(f)==a['exact_'+n+'_hashes_sha256'],'exact preimport '+n)
 pre=get(S/'pre-import-full-files.json');old=sub(pre,'source')
 need(imp['actual_import_exit']==0 and (S/'actual-import.exit').read_text().strip()=='0' and sha(S/'actual-import.log')==imp['actual_import_log_sha256'] and imp['godot_version']=='4.6.3.stable.official.7d41c59c4' and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',(S/'actual-import.log').read_text()),'actual clean native target importer')
 need(sub(r,'source')==old|imp['new_source_sidecars'],'unchanged preexisting source bytes except actual new sidecars')
 oldimp=sub(pre,'import');newimp=sub(r,'import');changes={k:{'before':oldimp.get(k),'after':v} for k,v in newimp.items() if oldimp.get(k)!=v}
 need(set(oldimp)<=set(newimp) and changes==imp['changed_imports'] and all(x['before'] is None for x in changes.values()),'actual exact inherited R110 cache unchanged')
 need(r['frontier_r50_timber_reserved_contacts_candidate.gd']=='cc6b3048d8598f78ed547999f611940ebe029a08773f38f1b3a6d587940249d6' and r['frontier_r78_native_detailed_keep.gd']=='e198961cd29539f7af1b3a02f89727d01c6182ce9bd5a3dd8cbe7bb88f4dd606' and r['frontier_r102_private_civic_precinct.gd']=='fa473c3f98b67b10ae35feaac7b18a7487ae6522f46b27ea140b0ce8b454ede9','actual crop authority and scoped castle/held alternate')
 paid=W/'vc-r104-paid-crop-contact-native-source/actual-native-receipt.json';need(sha(paid)=='4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb' and get(paid)['actual']['pass'] and get(paid)['actual_model_sha256']==r['frontier_r50_timber_reserved_contacts_candidate.gd'],'actual earlier paid native crop proof retained')
 old=W/'vc-r105-native-only-browser-proof/receipt.json';need(sha(old)=='d22676aed25af9ff304b0662289cd4845be1fd2ce4716e87f6505f8d9ff9ac65' and get(old)['screenshot']['qualified'],'actual R105 rejected visual evidence retained');prior=W/'vc-r108-native-only-browser-proof/receipt.json';need(sha(prior)=='19018054c14aeb70ab203d6e3b0f4da57c578961c1aaaa8798ab9fefe9044a08' and not get(prior)['actual_native_capture'],'actual R108 no screenshot HOLD retained')
 prior111=W/'vc-r111-native-only-browser-proof/receipt.json'
 need(sha(prior111)=='6f54724d0fe95391fe02d9c28802c859c227474a3b9846dafd4284b41a8c5740' and not get(prior111)['actual_native_capture'] and not get(prior111)['native_opening_pass'],'prior actual R111 1280 freshness HOLD retained')
 oldsrc=W/'vc-r124-four-cinematic-ore-forge-private-source'
 need(sha(oldsrc/'source-receipt.json')=='6b22aa782a56e72b4929cdcda458d38170905e66b8bc4244e7ea0fe1d7fbbda1' and sha(oldsrc/'actual-import-receipt.json')=='0698bdb3fb4093e758e7fd97cb40fe239a4878ede4210a398e9c923f5808698b','exact R124 base source/import')
 b=get(oldsrc/'actual-source-files.json');ns=sub(r,'source');pre_source=sub(pre,'source')
 delta={k:{'before':b.get(k),'after':v} for k,v in pre_source.items() if b.get(k)!=v}
 need(set(b)==set(ns) and delta==a['changed_source'] and len(delta)==9,'exact nine source-forward ground/ore metadata changes')
 need(ns['frontier_r122_native_ore_detail.gd']=='ae241f66f64a929548243dc00436614cfcf14d920ecdd23b3985e237f8e5bcdf' and ns['frontier_realm_resource_inspection.gd']=='8bf116a7968cb58ba84a51bbe7371c0cc2529a725d1c9399bccd5392ceb9a041' and ns['frontier_r82_native_environment.gd']=='b983ace5066956edae59e8e5a77ebc0ff49ce24f4720d1121073f7d7ac1ba968' and ns['frontier_v19_timber_gate_forecourt_ground.gdshader']=='0c0bad0630f282aa9590ddc8fe1b913f5d198da714cee7e10fcfc6769e2f06c9' and ns['frontier_r53_spacing_artist_bridge.gd']=='2c8bf1ce2e0235a9cf9968e46ff8cc1421bb5bf51487f75dc20b7fa7cbed88a4' and ns['frontier_r122_cinematic_direct_title.gd']=='7160fb94ea24513139b1dc6a22a8594ebcd49758fbc824cdcb0a3273cbe1938c','exact current ground photo/metadata and original title/passive scope')
 need(sub(r,'import')==get(oldsrc/'actual-import-files.json'),'all exact prior imports unchanged')
 old_receipt=oldsrc/'actual-native-receipt.json';need(sha(old_receipt)=='9cef021ffb414cc2d37840252c9f91197ed7c3e8f449fbc2876edf1373b3581a' and get(old_receipt)['actual']['pass'],'prior actual R124 non-clean native proof retained')
 old_web=W/'vc-r124-native-only-browser-proof/receipt.json';need(sha(old_web)=='bc1108892c6d9aeaf4201b8cb6bcfcfbf8631393687f3482c1841052c25a6ad5','prior actual R124 boot mismatch HOLD retained')
 save=W/'vc-r118-four-manual-save-private-source/actual-native-receipt.json';need(sha(save)=='b8553613314a29b5fd606fa4cecf7221cc09fcabbe9d5b11d3a81f8690bc4190' and get(save)['actual']['pass'] and not get(save)['actual_web'],'prior actual native manual save/fog restore PASS, not Web')
 prior117=W/'vc-r117-native-only-browser-proof/receipt.json';need(sha(prior117)=='a518696a8c2ea826e9d3766fb8993c8736f98434e0f378e0256d7ac9d52745b9' and not get(prior117)['actual_market_raster'],'exact prior real DOM delivery but stale moving-target selection HOLD')
 prior115=W/'vc-r115-native-only-browser-proof/receipt.json';need(sha(prior115)=='c7840c62e42eff745cda1c1ddf604274a72fa207d32158a76564dc454c867420' and get(prior115)['blocked_phase']=='barracks_worker_selected' and not get(prior115)['actual_market_raster'],'exact historical real transport/selection HOLD without market raster')
 prior113=W/'vc-r113-native-only-browser-proof/receipt.json'
 need(sha(prior113)==PINDATA['prior_r113_browser_receipt_sha256'] and get(prior113)['pass'] and get(prior113)['screenshot']['qualified'],'actual prior R113 real native 960 raster baseline')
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
 need(i==sub(source,'import'),'exact actual R125 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack,inspect_spacing
 p=Pack(path);ex=[pathlib.Path(x).stem for x in fixture_names(source)]+[FIX.stem,'proof_r125_visual_product','proof_r97_current_relief_courtyard','r125_four_ground_check','frontier_r48_timber_worker_spacing_candidate']
 req=['frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r95_native_lead_roof.gd','frontier_r102_private_civic_precinct.gd','frontier_r78_native_detailed_keep.gd','frontier_r106_native_cobblestone.gd','frontier_r114_authored_market.gd','frontier_r116_market_hd.gd','frontier_r122_native_ore_detail.gd','frontier_r122_cinematic_direct_title.gd','frontier_r121_paid_forge_art.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r118_four_manual_slot.gd','frontier_r118_four_verified_mount.gd','frontier_r118_four_view_checkpoint.gd','frontier_r118_spacing_manual_pause.gd','frontier_r118_spacing_records_title.gd','frontier_r115_paid_market_witness.gd','frontier_market.gd','frontier_r66_command_art_hud.gd','frontier_r93_pine_photo_detail.gd','frontier_flora.gd','frontier_recovery_pine_grove.gd','frontier_v14_civic_forest_dense_shell.gd','frontier_v15_civic_crossroads_forest_dense_shell.gd','frontier_v9_r043_woodland_shell.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','frontier_r83_startup_transition_bridge.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r90_native_compact_aim.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
 proof=inspect_spacing(path,SCENE,req,ex)
 raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/','art/native-r95-lead/','art/native-r96-forest/','art/native-r102-civic/','art/native-r106-cobblestone/','art/native-r110-thatch/','art/native-r114-market/','art/native-r115-worker-clothing/','art/native-r116-market/','art/native-r121-forge/','art/native-r122-ore/')) and k.endswith(('.bin','.json','.md'))}
 need('art/native-r95-lead/SOURCE-CREDITS.md' in raw and 'art/native-r95-lead/SOURCE-RECEIPT.json' in raw and 'art/native-r106-cobblestone/SOURCE-CREDITS.md' in raw and 'art/native-r106-cobblestone/SOURCE-RECEIPT.json' in raw and 'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json' in raw and 'art/native-r110-thatch/SOURCE-CREDITS.md' in raw and 'art/native-r110-thatch/SOURCE-RECEIPT.json' in raw and 'art/native-r114-market/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-RECEIPT.json' in raw and 'art/native-r116-market/SOURCE-CREDITS.md' in raw and 'art/native-r116-market/semantic-split-receipt.json' in raw and 'art/native-r116-market/R115-DONOR-SOURCE-RECEIPT.json' in raw and 'art/native-r121-forge/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-RECEIPT.json' in raw,'actual source notices and new official foliage attribution')
 need(sum(k.endswith('.bin') for k in raw)==57 and all(bsha(p.read(k))==v for k,v in raw.items()),'actual fifty-seven exact raw native HD maps and credits')
 packed={k:bsha(p.read(k)) for k in p.entries if k.startswith('.godot/imported/')}
 need(packed and all(source.get(k)==v for k,v in packed.items()),'actual imported resource byte closure')
 remaps={}
 for k in sorted(source):
  if not k.endswith('.import') or not k.startswith(('ui/portraits/r93/','ui/portraits/r104/','art/native-r96-forest/','art/native-r102-civic/','art/native-r114-market/','art/native-r116-market/','art/native-r121-forge/','art/native-r76-title/valley-title-artwork.webp','art/native-r76-title/royal-emblem.png','art/landscape/photo-ore-cluster')):continue
  raw_src=(project/k).read_bytes();need(bsha(raw_src)==source[k] and raw_src.count(b'[deps]')==1,'exact source import metadata '+k)
  expected=raw_src.split(b'[deps]',1)[0].rstrip(b'\n')+b'\n\x00'
  targets=re.findall(rb'path(?:\.[a-z]+)?="res://(\.godot/imported/[^"]+)"',expected)
  need(targets and all(t.decode() in packed for t in targets) and k in p.entries and p.read(k)==expected,'actual runtime import remap and imported resources '+k)
  remaps[k]={'remap_sha256':bsha(expected),'packed_imports':{t.decode():packed[t.decode()] for t in targets}}
 need(sum(k.startswith('ui/portraits/r93/') for k in remaps)==2 and sum(k.startswith('ui/portraits/r104/') for k in remaps)==5 and sum(k.startswith('art/native-r96-forest/') for k in remaps)==15 and sum(k.startswith('art/native-r102-civic/') for k in remaps)==47 and sum(k.startswith('art/native-r114-market/') for k in remaps)==8 and sum(k.startswith('art/native-r116-market/') for k in remaps)==8 and sum(k.startswith('art/native-r121-forge/') for k in remaps)==40 and sum(k.startswith('art/landscape/photo-ore-cluster') for k in remaps)==4 and source['art/landscape/photo-ore-cluster.glb']=='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74' and all(k in remaps for k in ['art/native-r76-title/valley-title-artwork.webp.import','art/native-r76-title/royal-emblem.png.import']),'exact prior and new current art runtime remaps')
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
 out=out.absolute();need(out.is_relative_to(W) and out.name.startswith('vc-r125-') and out.is_dir() and not (out/'export-receipt.json').exists(),'exact existing independent R125 output, no overwrite')
 r=audit_source();p=out/'project';log=out/'export.log'
 text=log.read_text()
 need((out/'export.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean already executed export process')
 need((out/'output'/(STEM+'.pck')).is_file(),'existing actual pack only, no rerun')
 post=validate_post(p,r);need(audit_source()==r,'R125 and R102 frozen')
 pack=out/'output'/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(out/'output'/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r125-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in (out/'output').iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','actual_import_receipt_sha256':IMPORT_SHA,'exact_native_crop_contact_pass_sha256':'4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb','exact_prior_r102_capture_hold_sha256':'d880f3d5d424e283a67ff4e7ce36a61a2436498d0d90f6c6a0526d85c2590fa0','exact_prior_r100_browser_raster_receipt_sha256':'8cdf0a524b229670fba369c5ceb0b5d1488180bba558acc43d835aedadfacffd','exact_prior_r100_visual_quality_hold_sha256':'f8ebb7a6e3ef5daf3c7906b47e42a49c24167ad9a8639e8bf8da4bf6b2d6c689','native_only_private':True,'public':False,'browser':False}
 write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r125-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
 need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'],'actual clean export process receipt')
 need({x.name:row(x) for x in (out/'output').iterdir() if x.is_file()}==q['files'],'actual exact export files')
 pack=out/'output'/(STEM+'.pck');need(sha(pack)==q['pack_sha256'] and pack_audit(pack,p,r)==q['audit'],'exact pack byte audit')
 return q
NATIVE_RECEIPT='6e7eb3b0ce3bc50985c950e82d0f481005b132b84ac363d3adc2bff070f1102d'
def verify_prior_native_art(proof,psha):
 need(psha==NATIVE_RECEIPT and proof.resolve()==W/'vc-r116-four-market-hd-forest-coverage-private-source' and sha(proof/'market-actual-native-receipt.json')==psha,'exact prior actual paid semantic market proof')
 prior={'market':psha,'forest':'51025c21efbb0158f8017633fd149be20720ab585d4a1a944ffcdaae55f4bfb7','worker':PINDATA['prior_r116_worker_receipt_sha256']}
 for key,h in prior.items():
  f=proof/(key+'-actual-native-receipt.json');need(sha(f)==h,'exact prior '+key+' native receipt');v=get(f)
  need(v['actual_check_exit']==0 and v['actual_native_exit']==0 and v['actual_project_bytes_unchanged'] and v['source_receipt_sha256']=='a00f65594f57486682c39e2b795114b18a8a6728d1f58e45ada2c95828b7e35b' and v['import_receipt_sha256']=='1e3c691903ab9a5e458608cb79295c77028fad38442d9ed6f1d1543f200d7244' and v['raw_native_log_sha256']==sha(proof/(key+'-actual-native.log')) and v['actual']['pass'] and not v['actual']['failures'] and not v['actual_raster'] and not v['public'],'actual clean prior '+key+' native proof')
 a=get(proof/'market-actual-native-receipt.json')['actual'];m=a['actual_semantic_hd_before_reset']
 need(a['market_payment']['accepted'] and a['market_payment']['delta']==[0,90,25] and len(a['market_payment']['cells'])==21 and a['actual_semantic_reset'] and m['actual_structural_wood_2k_bound'] and m['actual_fabric_2k_weave_detail_bound'] and m['hd_quality_ready'] is False and len(m['actual_markets'])==1,'actual prior paid market exact source binding, retained cloth pattern quality hold')
 return {'prior_r116_native_paid_market_semantic_pass':True,'prior_r116_native_forest_coverage_pass':True,'prior_r116_native_worker_clothing_pass':True,'current_r125_actual_native_paid_ui_witness':False,'prior_native_receipt_sha256':prior,'full_current_market_browser_pass':False,'native_observation_engine':'Godot4.6.3.stable.official.7d41c59c4','target_engine':'Godot 4.6.3.stable.official.7d41c59c4','native_receipt_sha256':psha,'quality_admitted':False,'actual_native_raster':False,'actual_ordinary_paid_market_browser_required':True,'current_capture_backing_target':[960,540]}
def verify_native_art(proof,psha):
 need(proof.resolve()==S.resolve() and psha==PINDATA.get('actual_r125_native_art_receipt_sha256'),'exact current actual separate ground native diagnostic pin')
 gf=proof/'actual-ground-native-receipt.json';of=proof/'actual-native-hold-receipt.json'
 need(sha(gf)==psha and sha(of)==PINDATA['actual_r125_ore_partial_receipt_sha256'],'exact separate native ground and ore receipts')
 gv=get(gf);ov=get(of);g=gv['actual'];a=ov['actual']
 for v in [gv,ov]:
  need(v['actual_check_exit']==0 and v['actual_project_bytes_unchanged'] and v['source_receipt_sha256']==SRC_SHA and v['import_receipt_sha256']==IMPORT_SHA and not v['actual_raster'] and not v['public'],'exact actual local current proof source/import, no raster/public')
 need(gv['actual_native_exit']==0 and g['pass'] and not g['failures'] and g['actual_mount_returned'] and gv['prior_ore_meta_hold_receipt_sha256']==sha(of),'actual distinct ground mount diagnostic PASS')
 need(ov['actual_native_exit']==1 and not a['pass'] and a['failures']==['exact actual current photo-forward ground, original authority masks'] and ov['actual_ore_binding_and_query_pass'] and not ov['actual_ground_witness_pass'] and ov['actual_missing_meta_errors']==0 and a['opening_only'],'actual short ore fixture partial PASS; missing original lifecycle sole HOLD')
 for v,prefix,marker in [(ov,'','R125_NATIVE_OPENING_ORE_GROUND_PROOF '),(gv,'ground-','R126_NATIVE_GROUND_DIAGNOSTIC ')]:
  raw=proof/('actual-native.log' if not prefix else 'actual-ground-native.log');check=proof/('check-external.log' if not prefix else 'ground-check.log')
  exitf=proof/('actual-native.exit' if not prefix else 'actual-ground-native.exit');ce=proof/('check-external.exit' if not prefix else 'ground-check.exit')
  need(sha(raw)==v['raw_native_log_sha256'] and sha(check)==v['check_log_sha256'] and exitf.read_text().strip()==str(v['actual_native_exit']) and ce.read_text().strip()=='0','exact actual separate check/runtime/logs')
  txt=raw.read_text();markers=[line[len(marker):] for line in txt.splitlines() if line.startswith(marker)]
  need(len(markers)==1 and json.loads(markers[0])==v['actual'] and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',txt[:txt.index(marker)]) and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',check.read_text()),'actual clean separate native method before exact proof marker')
 f=g['after'];before=g['before'];gr=f['ground_receipt']
 need(not before['strict_r89_gate'] and not before['land_valid'] and f['ground_valid'] and f['strict_r89_gate'] and f['land_valid'] and all(f['identities'].values()) and gr['native_ground_actual_bound'] and gr['ground_source_pixels']==[2048,2048] and gr['ground_source_sha256']==['8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113','e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'] and f['shader_sha']=='0c0bad0630f282aa9590ddc8fe1b913f5d198da714cee7e10fcfc6769e2f06c9' and f['normal_bound'] and f['normal_pixels']==[2048,2048] and f['normal_sha']==['df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'] and f['photo_profile']=='vc-r125-original-photo-forward/1','actual separate source-forward original2K ground/normal authoritative object identities')
 ore=a['actual_opening_ore'];rows=ore['actual_current_ore_rows']
 need(ore['schema']=='vc-r122-native-ore-detail/1' and ore['shared_map_count']==3 and not ore['error'] and not ore['actual_raster_verified'] and not ore['public_quality_admitted'] and len(rows)==1 and a['actual_ore_reset'],'actual current opening ore material binding and reset despite separate composite HOLD')
 row=rows[0];w=row['actual_crop_witness']
 need(row['id']==a['ore_initial']['id'] and row['kind']==2 and row['owner']==0 and row['left']>0 and row['same_actual_mesh'] and row['actual_triangles']==2040 and row['original_query_pose_retained'] and row['original_fallback_retained'] and len(row['actual_native_current_mask'])==9 and row['source_glb_sha256']=='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74' and [row['actual_diffuse_pixels'],row['actual_normal_pixels'],row['actual_arm_pixels']]==[2048,1024,1024] and w['projection_space']=='native_logical_viewport_not_raster' and w['actual_projected_visual_in_viewport'] and a['ore_initial']['original_meta_absent'] and a['ore_actual_after_query']==a['ore_initial']['actual_original_query_samples'],'actual original ore missing-meta baseline and same query, exact 9-cell mesh and 2K/1K maps')
 prior=verify_prior_native_art(W/'vc-r116-four-market-hd-forest-coverage-private-source',NATIVE_RECEIPT)
 return {**prior,'actual_r125_native_ground_diagnostic_pass':True,'actual_r125_native_ore_material_query_pass':True,'actual_r125_combined_native_proof_pass':False,'actual_current_ground_receipt_sha256':psha,'actual_current_ore_partial_hold_receipt_sha256':sha(of),'actual_native_pre_result_errors':0,'actual_native_raster':False,'quality_admitted':False,'current_r125_actual_web_ground_ore_unverified':True}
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
 manifest={'schema':'vc-r125-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'native_art_proof_sha256':psha,'native_observation_pair':v,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(ex/'output'/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r125-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r125-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_native_art_proof_sha256':psha,'native_observation_pair':v,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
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
